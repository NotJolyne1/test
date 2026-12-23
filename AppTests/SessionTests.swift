import ActivityKit
import AVFAudio
import LyricsCore
import SwiftUI
import XCTest
@testable import LyricLane

/// Drives the real session, UI and Live Activity against scripted Spotify and LRCLIB responses.
@MainActor
final class SessionTests: XCTestCase {
    private var http: ScriptedHTTP!
    private var session: NowPlayingSession!
    private var cache: CacheManager!

    override func setUp() async throws {
        http = ScriptedHTTP()
        let defaults = UserDefaults(suiteName: "tests-\(UUID().uuidString)")!
        let settings = SettingsManager(defaults: defaults, keychain: KeychainStore(service: "LyricLaneTests"))
        cache = CacheManager(directory: URL.temporaryDirectory.appending(path: UUID().uuidString))
        let tokens = SpotifyTokenManager(http: http, storage: FixedTokens())
        session = NowPlayingSession(
            settings: settings, carPlay: CarPlayManager(), tokens: tokens,
            spotify: SpotifyManager(http: http, tokens: tokens), lyrics: LyricsManager(cache: cache),
            lyricsHTTP: http, liveActivity: LiveActivityManager(), background: BackgroundManager())
    }

    override func tearDown() async throws {
        await session.disconnect()
    }

    func testFollowsPlaybackWithoutInput() async throws {
        http.play("First Song", id: "1", at: 9.0)
        let started = Date()
        await session.enterForeground()
        try await wait("first lyrics") { self.session.synchronizer.lines.count == 60 }
        // Lines start every 2 s, so line 4 starts at 8 s.
        try await wait("active line") { (self.session.cursor.line ?? 0) >= 4 }
        try await wait("next line") { (self.session.cursor.line ?? 0) >= 5 }
        XCTAssertLessThan(Date().timeIntervalSince(started), 4)
        try screenshot("synced")
        if ActivityAuthorizationInfo().areActivitiesEnabled {
            try await wait("Live Activity") { !Activity<NowPlayingAttributes>.activities.isEmpty }
            XCTAssertEqual(Activity<NowPlayingAttributes>.activities.first?.content.state.title, "First Song")
        }

        http.play("Second Song", id: "2", at: 0.5)
        try await wait("track change") { self.session.content?.track?.title == "Second Song" }
        try await wait("second lyrics") { self.session.synchronizer.lines.first?.text == "Second Song line 0" }

        http.play("Second Song", id: "2", at: 60)
        try await wait("seek") { (self.session.cursor.line ?? 0) >= 30 }

        http.pause(at: 70)
        try await wait("pause") { !self.session.isPlaying }
        XCTAssertEqual(session.cursor.line, 35)

        http.fail()
        try await wait("outage reported") { self.session.playbackProblem != nil }
        XCTAssertEqual(session.content?.track?.title, "Second Song")
        http.play("Second Song", id: "2", at: 80)
        try await wait("recovery") { self.session.playbackProblem == nil && self.session.isPlaying }
    }

    func testBackgroundAudioMixesAndStops() throws {
        let audio = BackgroundAudio()
        audio.setWanted(true)
        XCTAssertTrue(audio.isRunning)
        XCTAssertTrue(AVAudioSession.sharedInstance().categoryOptions.contains(.mixWithOthers))
        audio.setWanted(false)
        XCTAssertFalse(audio.isRunning)
    }

    /// Lays out the CarPlay-sized card itself, since a test cannot see the car's Dashboard.
    func testRendersCarCard() throws {
        var state = NowPlayingAttributes.ContentState(
            title: "First Song", artist: "Artist", startedAt: .now, endsAt: .now + 120,
            currentLine: "A fairly long lyric line that needs to wrap in the car", showsLyricsInCar: true)
        try render(CarCard(state: state, isStale: false).frame(width: 260, height: 120), "car-lyrics")
        state.showsLyricsInCar = false
        try render(CarCard(state: state, isStale: false).frame(width: 260, height: 120), "car-plain")
    }

    func testKeychainRoundTrip() throws {
        let store = KeychainStore(service: "LyricLaneTests-\(UUID().uuidString)")
        XCTAssertNil(try store.data("a"))
        try store.set(Data("1".utf8), "a")
        try store.set(Data("2".utf8), "a")
        XCTAssertEqual(try store.data("a"), Data("2".utf8))
        try store.delete("a")
        XCTAssertNil(try store.data("a"))
    }

    func testSettingsPersist() {
        let name = "tests-\(UUID().uuidString)"
        let keychain = KeychainStore(service: name)
        let first = SettingsManager(defaults: UserDefaults(suiteName: name)!, keychain: keychain)
        first.lyricOffset = 1.5
        first.highlight = .pink
        let second = SettingsManager(defaults: UserDefaults(suiteName: name)!, keychain: keychain)
        XCTAssertEqual(second.lyricOffset, 1.5)
        XCTAssertEqual(second.highlight, .pink)
        XCTAssertTrue(second.usesLRCLIB)
    }

    func testRendersConnectAndSettings() throws {
        try screenshot("connect")
        try render(SettingsView(cache: cache), "settings")
    }

    private func wait(_ what: String, timeout: TimeInterval = 15, until condition: () -> Bool) async throws {
        let deadline = Date(timeIntervalSinceNow: timeout)
        while !condition() {
            guard Date() < deadline else { return XCTFail("Timed out waiting for \(what)") }
            try await Task.sleep(for: .milliseconds(50))
        }
    }

    private func screenshot(_ name: String) throws { try render(RootView(cache: cache), name) }

    private func render(_ view: some View, _ name: String) throws {
        let root = view.environment(session).environment(session.settings).environment(session.carPlay)
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes.first as? UIWindowScene)
        let window = UIWindow(windowScene: scene)
        window.rootViewController = UIHostingController(rootView: root)
        window.makeKeyAndVisible()
        RunLoop.main.run(until: Date(timeIntervalSinceNow: 1))
        let image = UIGraphicsImageRenderer(bounds: window.bounds).image { _ in
            window.drawHierarchy(in: window.bounds, afterScreenUpdates: true)
        }
        window.isHidden = true
        let attachment = XCTAttachment(image: image)
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }
}

private struct FixedTokens: TokenStorage {
    func load() -> SpotifyTokens? {
        SpotifyTokens(accessToken: "t", refreshToken: "r", expiresAt: .distantFuture, clientID: "c")
    }
    func save(_ tokens: SpotifyTokens) {}
    func delete() {}
}

private final class ScriptedHTTP: HTTPClient, @unchecked Sendable {
    private struct Playback {
        var title = "", id = "", position = 0.0, isPlaying = false
        var since = MonotonicTime.now()
    }
    private let lock = NSLock()
    private var playback = Playback()
    private var isDown = false

    func play(_ title: String, id: String, at position: Double) {
        lock.withLock {
            playback = Playback(title: title, id: id, position: position, isPlaying: true)
            isDown = false
        }
    }
    func pause(at position: Double) {
        lock.withLock {
            playback.position = position
            playback.isPlaying = false
        }
    }
    func fail() { lock.withLock { isDown = true } }

    func send(_ request: URLRequest) async throws -> HTTPResponse {
        let (state, down) = lock.withLock { (playback, isDown) }
        if down { throw URLError(.notConnectedToInternet) }
        let url = request.url!
        let object: [String: Any]
        if url.host() == "lrclib.net" {
            let query = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems ?? []
            let title = query.first { $0.name == "track_name" }?.value ?? ""
            object = [
                "trackName": title, "artistName": "Artist", "albumName": "Album", "duration": 120,
                "syncedLyrics": (0..<60).map {
                    String(format: "[%02d:%02d.00] ", $0 * 2 / 60, $0 * 2 % 60) + "\(title) line \($0)"
                }.joined(separator: "\n"),
            ]
        } else {
            let elapsed = state.isPlaying ? MonotonicTime.now() - state.since : 0
            object = [
                "device": ["name": "Test iPhone"], "is_playing": state.isPlaying,
                "progress_ms": (state.position + elapsed) * 1000, "currently_playing_type": "track",
                "item": ["id": state.id, "name": state.title, "type": "track", "duration_ms": 120_000,
                         "artists": [["name": "Artist"]], "album": ["name": "Album"]] as [String: Any],
            ]
        }
        return HTTPResponse(status: 200, data: try JSONSerialization.data(withJSONObject: object))
    }
}
