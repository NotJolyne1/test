import Foundation

/// Where playback is within the lyrics.
public struct LyricCursor: Equatable, Sendable {
    /// Nil before the first line.
    public var line: Int?
    /// Nil before the line's first word, or without word timing.
    public var word: Int?

    public init(line: Int? = nil, word: Int? = nil) {
        self.line = line
        self.word = word
    }
}

/// Maps a playback position to lyrics and says when the answer next changes, so callers can
/// sleep until then rather than run a frame timer.
public struct LyricsSynchronizer: Sendable {
    public let lines: [LyricLine]
    private let lineStarts: [TimeInterval]
    private let transitions: [TimeInterval]

    /// `lines` must be sorted by start.
    public init(lines: [LyricLine]) {
        self.lines = lines
        lineStarts = lines.map(\.start)
        transitions = (lineStarts + lines.flatMap { $0.words.map(\.start) }).sorted()
    }

    public func cursor(at position: TimeInterval) -> LyricCursor {
        guard let line = Self.lastIndex(in: lineStarts, notAfter: position) else { return LyricCursor() }
        return LyricCursor(line: line,
                           word: Self.lastIndex(in: lines[line].words.map(\.start), notAfter: position))
    }

    public func nextTransition(after position: TimeInterval) -> TimeInterval? {
        let next = Self.lastIndex(in: transitions, notAfter: position).map { $0 + 1 } ?? 0
        return next < transitions.count ? transitions[next] : nil
    }

    /// The next line with words in it, skipping instrumental gaps.
    public func nextSungLine(after cursor: LyricCursor) -> LyricLine? {
        lines[((cursor.line ?? -1) + 1)...].first { !$0.text.isEmpty }
    }

    private static func lastIndex(in times: [TimeInterval], notAfter position: TimeInterval) -> Int? {
        var low = 0, high = times.count
        while low < high {
            let middle = (low + high) / 2
            if times[middle] <= position { low = middle + 1 } else { high = middle }
        }
        return low == 0 ? nil : low - 1
    }
}
