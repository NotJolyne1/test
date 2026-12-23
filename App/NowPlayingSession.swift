import LyricsCore
import Network
import SwiftUI

/// Joins the parts: polls Spotify, loads lyrics, advances the active line, feeds the Live Activity.
@MainActor @Observable
final class NowPlayingSession {
    enum LyricsState: Equatable {
        case idle, loading, unavailable, noProviders
        case loaded(Lyrics)
        case failed(String)
    }

    private(set) var isConnected = false
    private(set) var content: PlaybackContent?
    private(set) var isPlaying = false
    private(set) var clock = PlaybackClock()
    private(set) var deviceName: String?
    private(set) var lyricsState = LyricsState.idle
    private(set) var synchronizer = LyricsSynchronizer(lines: [])
    private(set) var cursor = LyricCursor()
    /// The current problem, cleared by the next successful poll.
    private(set) var playbackProblem: String?
    /// One-off errors shown as an alert.
    var alert: String?

    let settings: SettingsManager
    let carPlay: CarPlayManager

    @ObservationIgnored private let spotify: SpotifyManager
    @ObservationIgnored private let tokens: SpotifyTokenManager
    @ObservationIgnored private let lyrics: LyricsManager
    @ObservationIgnored private let lyricsHTTP: HTTPClient
    @ObservationIgnored private let liveActivity: LiveActivityManager
    @ObservationIgnored private let background: BackgroundManager
    @ObservationIgnored private let audio = BackgroundAudio()
    @ObservationIgnored private var lastPlaying: TimeInterval?
    @ObservationIgnored private let authentication = SpotifyAuthentication()
    @ObservationIgnored private let network = NWPathMonitor()

    @ObservationIgnored private var monitor = PlaybackMonitor()
    @ObservationIgnored private var lastMeasurement = -TimeInterval.infinity
    @ObservationIgnored private var failures = 0
    @ObservationIgnored private var retryAfter: TimeInterval?
    @ObservationIgnored private var idleSince: TimeInterval?
    @ObservationIgnored private var polling: Task<Void, Never>?
    @ObservationIgnored private var ticking: Task<Void, Never>?
    @ObservationIgnored private var loading: Task<Void, Never>?
    @ObservationIgnored private var isForeground = false
    @ObservationIgnored private var isFollowingInBackground = false

    init(settings: SettingsManager, carPlay: CarPlayManager, tokens: SpotifyTokenManager,
         spotify: SpotifyManager, lyrics: LyricsManager, lyricsHTTP: HTTPClient,
         liveActivity: LiveActivityManager, background: BackgroundManager) {
        self.settings = settings
        self.carPlay = carPlay
        self.tokens = tokens
        self.spotify = spotify
        self.lyrics = lyrics
        self.lyricsHTTP = lyricsHTTP
        self.liveActivity = liveActivity
        self.background = background

        network.pathUpdateHandler = { [weak self] path in
            guard path.status == .satisfied else { return }
            Task { @MainActor in self?.networkReturned() }
        }
        network.start(queue: .global(qos: .utility))
    }

    // MARK: Lifecycle

    func enterForeground() async {
        isForeground = true
        isFollowingInBackground = false
        background.endWindow()
        carPlay.start()
        await prepare()
        restartPolling()
        updateIdleTimer()
    }

    func enterBackground() {
        guard isForeground else { return }
        isForeground = false
        updateIdleTimer()
        guard isConnected else { return stop() }
        background.scheduleRefresh()
        followInBackground()
    }

    /// From Shortcuts, or the button on the Live Activity.
    func syncFromIntent() async throws {
        await prepare()
        guard isConnected else { throw SpotifyError.notConnected }
        liveActivity.allowRestart()
        await poll()
        if let playbackProblem { throw SyncFailure(message: playbackProblem) }
        // Must finish before the intent returns: outside an intent iOS refuses a background start.
        await showActivityNow()
        if !isForeground {
            background.scheduleRefresh()
            followInBackground()
        }
    }

    func backgroundRefresh() async {
        background.scheduleRefresh()
        await prepare()
        guard isConnected else { return }
        await poll()
        await showActivityNow()
    }

    private func showActivityNow() async {
        guard settings.showsLiveActivity, let state = activityState() else { return }
        await liveActivity.show(state)
    }

    private func followInBackground() {
        isFollowingInBackground = true
        restartPolling()
        updateActivity()
        background.beginWindow { [weak self] in
            guard let self, !self.isForeground else { return }
            // Once suspended, a lyric line would freeze on screen. Leave only what stays true.
            self.stop()
            self.isFollowingInBackground = false
            self.isSuspending = true
            defer { self.isSuspending = false }
            await self.showActivityNow()
        }
    }

    private func prepare() async {
        do {
            isConnected = try await tokens.isConnected()
        } catch {
            // The keychain is locked until the first unlock after a restart.
            playbackProblem = error.localizedDescription
        }
        if !didConfigure { await applyProviderSettings() }
    }

    @ObservationIgnored private var didConfigure = false

    private func stop() {
        polling?.cancel()
        polling = nil
        ticking?.cancel()
    }

    private func networkReturned() {
        guard failures > 0, polling != nil else { return }
        restartPolling()
    }

    private func updateIdleTimer() {
        UIApplication.shared.isIdleTimerDisabled = isForeground && settings.keepsScreenOn && isPlaying
    }

    // MARK: Account

    func connect() async {
        let clientID = settings.clientID.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !clientID.isEmpty else { return }
        do {
            guard try await authentication.signIn(clientID: clientID, tokens: tokens) else { return }
            isConnected = true
            restartPolling()
        } catch {
            alert = error.localizedDescription
        }
    }

    func disconnect() async {
        stop()
        loading?.cancel()
        do {
            try await tokens.disconnect()
        } catch {
            alert = error.localizedDescription
            return
        }
        signedOut()
    }

    private func signedOut() {
        stop()
        isConnected = false
        lastPlaying = nil
        updateBackgroundAudio()
        monitor = PlaybackMonitor()
        failures = 0
        retryAfter = nil
        playbackProblem = nil
        publishPlayback()
        loadLyrics()
        Task { await liveActivity.end() }
    }

    // MARK: Playback

    func send(_ command: PlaybackCommand) async {
        do {
            try await spotify.perform(command)
            // Spotify needs a moment before its state reflects the command.
            try await Task.sleep(for: .milliseconds(350))
            restartPolling()
        } catch is CancellationError {
        } catch {
            alert = error.localizedDescription
        }
    }

    private func restartPolling() {
        polling?.cancel()
        guard isConnected else { return }
        polling = Task { [weak self] in
            while !Task.isCancelled {
                await self?.poll()
                guard !Task.isCancelled, let delay = self?.pollDelay() else { return }
                do { try await Task.sleep(for: .seconds(delay)) } catch { return }
            }
        }
    }

    private func pollDelay() -> TimeInterval {
        let remaining = content?.track == nil ? nil : clock.duration - clock.position(at: MonotonicTime.now())
        return PollingPolicy.delay(
            isPlaying: isPlaying, hasContent: content != nil, remaining: remaining, failures: failures,
            retryAfter: retryAfter, lowPower: ProcessInfo.processInfo.isLowPowerModeEnabled)
    }

    private func poll() async {
        do {
            let snapshot = try await spotify.playback()
            guard isConnected, !Task.isCancelled else { return }
            failures = 0
            retryAfter = nil
            playbackProblem = nil
            ingest(snapshot)
        } catch {
            guard !Task.isCancelled, !(error is CancellationError),
                  (error as? URLError)?.code != .cancelled else { return }
            switch error as? SpotifyError {
            case .notConnected?, .authorizationExpired?:
                signedOut()
                playbackProblem = SpotifyError.authorizationExpired.localizedDescription
                return
            case .rateLimited(let wait)?:
                retryAfter = wait
            default:
                failures += 1
                retryAfter = nil
            }
            playbackProblem = error.localizedDescription
            AppLog.app.error("Poll failed: \(error.localizedDescription, privacy: .public)")
        }
    }

    private func ingest(_ snapshot: PlaybackSnapshot?) {
        // An overlapping request may finish late. Never go back in time.
        let measuredAt = snapshot?.measuredAt ?? MonotonicTime.now()
        guard measuredAt >= lastMeasurement else { return }
        lastMeasurement = measuredAt

        let previousClock = monitor.clock
        let events = monitor.ingest(snapshot)
        if deviceName != snapshot?.deviceName { deviceName = snapshot?.deviceName }
        for event in events {
            AppLog.app.info("Playback: \(Self.describe(event), privacy: .public)")
        }
        carPlay.update()
        updateBackgroundAudio()

        if monitor.clock != previousClock || !events.isEmpty { publishPlayback() }
        if events.contains(where: { if case .contentChanged = $0 { true } else { $0 == .stopped } }) {
            loadLyrics()
        }
        updateActivity()
    }

    /// Runs from the first playing song until ten minutes after the music stops, so a stop for fuel
    /// does not end the session but a parked car does.
    func updateBackgroundAudio() {
        let now = MonotonicTime.now()
        if monitor.isPlaying { lastPlaying = now }
        let isRecent = lastPlaying.map { now - $0 < 600 } ?? false
        audio.setWanted(isConnected && settings.followsWhenLocked && isRecent)
    }

    private func publishPlayback() {
        if content != monitor.content { content = monitor.content }
        if isPlaying != monitor.isPlaying { isPlaying = monitor.isPlaying }
        clock = monitor.clock
        updateIdleTimer()
        restartTicking()
    }

    private static func describe(_ event: PlaybackEvent) -> String {
        switch event {
        case .contentChanged(.track): "new track"
        case .contentChanged(.episode): "podcast episode"
        case .contentChanged(.advertisement): "advertisement"
        case .contentChanged(.unknown): "unrecognized item"
        case .stopped: "stopped"
        case .paused: "paused"
        case .resumed: "resumed"
        case .stalled: "buffering"
        case .seeked(let from, let to): String(format: "seek %.1f to %.1f", from, to)
        }
    }

    // MARK: Lyrics

    func applyProviderSettings() async {
        didConfigure = true
        await lyrics.configure(providers: settings.makeProviders(http: lyricsHTTP),
                               prefersWordTiming: settings.prefersWordTiming)
        loadLyrics()
    }

    func clearLyricsCache() async {
        do { try await lyrics.clearCache() } catch { alert = error.localizedDescription }
    }

    func reloadLyrics() { loadLyrics(ignoringCache: true) }

    private func loadLyrics(ignoringCache: Bool = false) {
        loading?.cancel()
        setLyrics(.idle)
        guard let track = content?.track else { return }
        guard settings.usesLRCLIB || !settings.musixmatchKey.isEmpty else { return setLyrics(.noProviders) }
        setLyrics(.loading)
        loading = Task { [weak self, lyrics] in
            var delay = 5.0
            while !Task.isCancelled {
                do {
                    let found = try await lyrics.lyrics(for: track, ignoringCache: ignoringCache)
                    guard !Task.isCancelled else { return }
                    self?.setLyrics(found.map(LyricsState.loaded) ?? .unavailable)
                    return
                } catch {
                    guard !Task.isCancelled else { return }
                    self?.setLyrics(.failed(error.localizedDescription))
                }
                // Keep trying for as long as this song plays: coverage often returns mid-song.
                do { try await Task.sleep(for: .seconds(delay)) } catch { return }
                delay = min(delay * 2, 60)
            }
        }
    }

    private func setLyrics(_ state: LyricsState) {
        guard lyricsState != state else { return }
        lyricsState = state
        if case .loaded(let lyrics) = state {
            AppLog.app.info("Lyrics from \(lyrics.providerID, privacy: .public), \(lyrics.lines.count) timed lines")
            synchronizer = LyricsSynchronizer(lines: lyrics.lines)
        } else {
            synchronizer = LyricsSynchronizer(lines: [])
        }
        restartTicking()
    }

    /// Recomputes the active line now, then sleeps until exactly the next change.
    func restartTicking() {
        ticking?.cancel()
        tick()
        guard clock.isRunning, !synchronizer.lines.isEmpty else { return }
        ticking = Task { [weak self] in
            while let wait = self?.timeToNextTransition() {
                do {
                    // The small margin guarantees the clock has passed the transition on waking.
                    try await Task.sleep(for: .seconds(wait + 0.005), tolerance: .milliseconds(15))
                } catch { return }
                self?.tick()
            }
        }
    }

    private var lyricPosition: TimeInterval {
        clock.position(at: MonotonicTime.now()) + settings.lyricOffset
    }

    private func timeToNextTransition() -> TimeInterval? {
        let position = lyricPosition
        guard clock.position(at: MonotonicTime.now()) < clock.duration else { return nil }
        return synchronizer.nextTransition(after: position).map { $0 - position }
    }

    private func tick() {
        let new = synchronizer.cursor(at: lyricPosition)
        guard new != cursor else { return }
        let lineChanged = new.line != cursor.line
        cursor = new
        if lineChanged, showsLinesInActivity { updateActivity() }
    }

    // MARK: Live Activity

    /// With the app open and no car, nobody can see the activity, so line updates would be waste.
    private var showsLinesInActivity: Bool {
        !isSuspending && (isFollowingInBackground || carPlay.isConnected)
    }
    @ObservationIgnored private var isSuspending = false

    func liveActivitySettingChanged() {
        liveActivity.allowRestart()
        updateActivity()
    }

    private func updateActivity() {
        guard settings.showsLiveActivity else {
            Task { await liveActivity.end() }
            return
        }
        guard let state = activityState() else {
            // Spotify often reports nothing during a long pause, so wait before removing it.
            let now = MonotonicTime.now()
            idleSince = idleSince ?? now
            if now - idleSince! > 300 { Task { await liveActivity.end() } }
            return
        }
        idleSince = nil
        Task { await liveActivity.show(state) }
    }

    private func activityState() -> NowPlayingAttributes.ContentState? {
        guard let track = content?.track, track.duration > 0 else { return nil }
        let position = clock.position(at: MonotonicTime.now())
        let start = Date(timeIntervalSinceNow: -position)
        var state = NowPlayingAttributes.ContentState(
            title: track.title, artist: track.artistLine,
            startedAt: start, endsAt: start.addingTimeInterval(track.duration),
            pausedProgress: clock.isRunning ? nil : position / track.duration,
            showsLyricsInCar: settings.showsLyricsInCar)
        if showsLinesInActivity, let line = cursor.line {
            let text = synchronizer.lines[line].text
            state.currentLine = text.isEmpty ? "♪" : text
            state.nextLine = synchronizer.nextSungLine(after: cursor)?.text
        }
        return state
    }
}

struct SyncFailure: LocalizedError {
    let message: String
    var errorDescription: String? { message }
}
