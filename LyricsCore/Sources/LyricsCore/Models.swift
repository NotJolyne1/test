import Foundation

public struct Track: Codable, Hashable, Sendable {
    /// Nil for local files, which have no Spotify catalogue ID.
    public var id: String?
    public var title: String
    public var artists: [String]
    public var album: String
    public var duration: TimeInterval
    public var isExplicit: Bool
    public var url: URL?

    public init(id: String?, title: String, artists: [String], album: String,
                duration: TimeInterval, isExplicit: Bool = false, url: URL? = nil) {
        self.id = id
        self.title = title
        self.artists = artists
        self.album = album
        self.duration = duration
        self.isExplicit = isExplicit
        self.url = url
    }

    public var artistLine: String { artists.joined(separator: ", ") }

    /// Stable identity used for change detection and caching.
    public var key: String {
        id ?? "local:\(artistLine)|\(title)|\(album)|\(Int(duration.rounded()))"
    }
}

public enum PlaybackContent: Equatable, Sendable {
    case track(Track)
    case episode(title: String)
    case advertisement
    case unknown

    public var track: Track? {
        if case .track(let track) = self { return track }
        return nil
    }
}

/// One observation of Spotify's player. Times are on the monotonic clock.
public struct PlaybackSnapshot: Equatable, Sendable {
    public var content: PlaybackContent
    public var isPlaying: Bool
    public var position: TimeInterval
    public var measuredAt: TimeInterval
    /// Worst-case error in `position`, half the network round trip.
    public var uncertainty: TimeInterval
    public var deviceName: String?

    public init(content: PlaybackContent, isPlaying: Bool, position: TimeInterval,
                measuredAt: TimeInterval, uncertainty: TimeInterval, deviceName: String? = nil) {
        self.content = content
        self.isPlaying = isPlaying
        self.position = position
        self.measuredAt = measuredAt
        self.uncertainty = uncertainty
        self.deviceName = deviceName
    }
}

public struct LyricWord: Codable, Equatable, Sendable {
    public var start: TimeInterval
    /// Includes any trailing whitespace, so joining words rebuilds the line.
    public var text: String

    public init(start: TimeInterval, text: String) {
        self.start = start
        self.text = text
    }
}

public struct LyricLine: Codable, Equatable, Sendable {
    public var start: TimeInterval
    /// Empty text marks an instrumental gap.
    public var text: String
    /// Empty when only line-level timing exists.
    public var words: [LyricWord]

    public init(start: TimeInterval, text: String, words: [LyricWord] = []) {
        self.start = start
        self.text = text
        self.words = words
    }
}

public struct Lyrics: Codable, Equatable, Sendable {
    public enum Body: Codable, Equatable, Sendable {
        case synced([LyricLine])
        case plain(String)
        case instrumental
    }

    public var body: Body
    public var providerID: String
    /// Attribution that must be shown with the lyrics.
    public var copyright: String?

    public init(body: Body, providerID: String, copyright: String? = nil) {
        self.body = body
        self.providerID = providerID
        self.copyright = copyright
    }

    public var lines: [LyricLine] {
        if case .synced(let lines) = body { return lines }
        return []
    }

    public var quality: LyricsQuality {
        switch body {
        case .synced(let lines): lines.contains { !$0.words.isEmpty } ? .word : .line
        case .instrumental: .instrumental
        case .plain: .plain
        }
    }
}

public enum LyricsQuality: Int, Comparable, Sendable {
    case plain, instrumental, line, word
    public static func < (a: Self, b: Self) -> Bool { a.rawValue < b.rawValue }
}

/// Monotonic seconds that keep counting while the device sleeps and ignore wall-clock changes.
public enum MonotonicTime {
    private static let origin = ContinuousClock.now

    public static func now() -> TimeInterval {
        let parts = (ContinuousClock.now - origin).components
        return TimeInterval(parts.seconds) + TimeInterval(parts.attoseconds) / 1e18
    }
}
