import Foundation

/// Extrapolates position between observations.
public struct PlaybackClock: Equatable, Sendable {
    private var anchorPosition: TimeInterval = 0
    private var anchorTime: TimeInterval = 0
    private(set) var uncertainty: TimeInterval = .infinity
    public private(set) var isRunning = false
    public private(set) var duration: TimeInterval = 0

    public init() {}

    public init(_ snapshot: PlaybackSnapshot, duration: TimeInterval) {
        anchorPosition = snapshot.position
        anchorTime = snapshot.measuredAt
        uncertainty = snapshot.uncertainty
        isRunning = snapshot.isPlaying
        self.duration = duration
    }

    public func position(at time: TimeInterval) -> TimeInterval {
        let raw = anchorPosition + (isRunning ? max(0, time - anchorTime) : 0)
        return duration > 0 ? min(max(0, raw), duration) : max(0, raw)
    }

    mutating func hold(at position: TimeInterval, time: TimeInterval) {
        anchorPosition = position
        anchorTime = time
        isRunning = false
        uncertainty = .infinity
    }
}

public enum PlaybackEvent: Equatable, Sendable {
    case contentChanged(PlaybackContent)
    case stopped
    case paused
    case resumed
    case stalled
    case seeked(from: TimeInterval, to: TimeInterval)
}

/// Turns successive player observations into events and a steady clock.
public struct PlaybackMonitor: Sendable {
    /// Larger disagreement than this is a seek or skip, not network jitter.
    static let seekThreshold: TimeInterval = 1.5

    public private(set) var content: PlaybackContent?
    public private(set) var isPlaying = false
    public private(set) var clock = PlaybackClock()
    private var last: PlaybackSnapshot?
    private var repeatedPositions = 0

    public init() {}

    /// `nil` means Spotify reports no active playback.
    public mutating func ingest(_ snapshot: PlaybackSnapshot?) -> [PlaybackEvent] {
        guard let snapshot else {
            guard content != nil else { return [] }
            self = PlaybackMonitor()
            return [.stopped]
        }
        defer { last = snapshot }
        let duration = snapshot.content.track?.duration ?? 0

        guard Self.sameItem(content, snapshot.content) else {
            content = snapshot.content
            isPlaying = snapshot.isPlaying
            clock = PlaybackClock(snapshot, duration: duration)
            repeatedPositions = 0
            return [.contentChanged(snapshot.content)]
        }

        if snapshot.isPlaying != isPlaying {
            isPlaying = snapshot.isPlaying
            clock = PlaybackClock(snapshot, duration: duration)
            repeatedPositions = 0
            return [isPlaying ? .resumed : .paused]
        }

        let predicted = clock.position(at: snapshot.measuredAt)

        if snapshot.isPlaying, let last, isFrozen(snapshot, since: last) {
            // Spotify says "playing" but the position is stuck. One repeat may be a cached
            // response; a second means playback is buffering.
            repeatedPositions += 1
            guard repeatedPositions >= 2, clock.isRunning else { return [] }
            clock.hold(at: snapshot.position, time: snapshot.measuredAt)
            return [.stalled]
        }
        let wasStalled = isPlaying && !clock.isRunning
        repeatedPositions = 0

        let error = snapshot.position - predicted
        if wasStalled {
            clock = PlaybackClock(snapshot, duration: duration)
            return [.resumed]
        }
        if abs(error) > Self.seekThreshold + snapshot.uncertainty {
            clock = PlaybackClock(snapshot, duration: duration)
            return [.seeked(from: predicted, to: snapshot.position)]
        }
        // Accept better measurements and real drift. Ignore anything network delay explains,
        // so lines do not twitch.
        if snapshot.uncertainty < clock.uncertainty || abs(error) > snapshot.uncertainty + 0.1 {
            clock = PlaybackClock(snapshot, duration: duration)
        }
        return []
    }

    private func isFrozen(_ snapshot: PlaybackSnapshot, since last: PlaybackSnapshot) -> Bool {
        guard last.isPlaying, snapshot.measuredAt - last.measuredAt > 1 else { return false }
        // At the very end the position legitimately stops until the next track starts.
        if clock.duration > 0, snapshot.position >= clock.duration - 1 { return false }
        return abs(snapshot.position - last.position) <= snapshot.uncertainty + last.uncertainty + 0.05
            && snapshot.uncertainty < 0.4
    }

    private static func sameItem(_ a: PlaybackContent?, _ b: PlaybackContent) -> Bool {
        if case .track(let x)? = a, case .track(let y) = b { return x.key == y.key }
        return a == b
    }
}

/// How long to wait before asking Spotify again.
public enum PollingPolicy {
    public static func delay(isPlaying: Bool, hasContent: Bool, remaining: TimeInterval?,
                             failures: Int, retryAfter: TimeInterval?,
                             lowPower: Bool) -> TimeInterval {
        if let retryAfter { return max(1, retryAfter) }
        if failures > 0 { return min(30, pow(2, Double(min(failures, 5)))) }
        guard hasContent else { return lowPower ? 20 : 10 }
        guard isPlaying else { return lowPower ? 10 : 5 }
        let regular: TimeInterval = lowPower ? 8 : 4
        // Look again just after the track should end, so the next song's lyrics start on time.
        guard let remaining else { return regular }
        return min(regular, max(1, remaining + 0.4))
    }
}
