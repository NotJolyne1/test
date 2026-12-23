import Foundation

/// Decides whether a provider's record is the same recording Spotify is playing.
public enum TrackMatcher {
    public struct Candidate: Sendable {
        public var title: String
        public var artist: String
        public var album: String
        public var duration: TimeInterval?

        public init(title: String, artist: String, album: String, duration: TimeInterval?) {
            self.title = title
            self.artist = artist
            self.album = album
            self.duration = duration
        }
    }

    /// Beyond this difference the timestamps probably belong to another edit.
    public static let syncedDurationTolerance: TimeInterval = 3

    /// 0...1, or nil when the candidate is a different song or a different version.
    public static func score(_ candidate: Candidate, for track: Track) -> Double? {
        let wanted = ParsedTitle(track.title, album: track.album)
        let found = ParsedTitle(candidate.title, album: candidate.album)

        guard wanted.versions == found.versions else { return nil }
        if wanted.versions.contains("remix") {
            // Two remixes of one song differ only by the remixer's name.
            guard similarity(wanted.versionDetail, found.versionDetail) >= 0.6 else { return nil }
        }
        let title = similarity(wanted.base, found.base)
        guard title >= 0.75 else { return nil }
        let artist = artistScore(track.artists, candidate.artist)
        guard artist >= 0.6 else { return nil }

        var duration = 0.5
        if let length = candidate.duration, length > 0, track.duration > 0 {
            let difference = abs(length - track.duration)
            guard difference <= 15 else { return nil }
            duration = max(0, 1 - difference / 15)
        }
        let album = similarity(normalize(track.album), normalize(candidate.album))
        return title * 0.4 + artist * 0.25 + duration * 0.25 + album * 0.1
    }

    public static func timingIsTrustworthy(_ length: TimeInterval?, for track: Track) -> Bool {
        guard let length, length > 0, track.duration > 0 else { return false }
        return abs(length - track.duration) <= syncedDurationTolerance
    }

    /// Title without featured artists and remaster labels, for broader searches.
    public static func searchTitle(_ title: String) -> String {
        var result = title
        for qualifier in ParsedTitle.qualifiers(in: title) where ParsedTitle.isIgnorable(qualifier.text) {
            result = result.replacingOccurrences(of: qualifier.raw, with: "")
        }
        result = result.trimmingCharacters(in: .whitespaces)
        return result.isEmpty ? title : result
    }

    static func normalize(_ text: String) -> String {
        let folded = text.folding(options: [.diacriticInsensitive, .caseInsensitive, .widthInsensitive],
                                  locale: Locale(identifier: "en_US_POSIX"))
            .lowercased()
            .replacingOccurrences(of: "&", with: " and ")
        var output = ""
        for character in folded where character != "'" && character != "’" {
            output.append(character.isLetter || character.isNumber ? character : " ")
        }
        let collapsed = output.split(separator: " ").joined(separator: " ")
        // Titles such as "???" would otherwise all normalize to the same empty string.
        return collapsed.isEmpty ? folded.trimmingCharacters(in: .whitespaces) : collapsed
    }

    /// Dice coefficient over character pairs.
    static func similarity(_ a: String, _ b: String) -> Double {
        if a == b { return 1 }
        let x = Array(a), y = Array(b)
        guard x.count > 1, y.count > 1 else { return 0 }
        var pairs: [String: Int] = [:]
        for i in 0..<(x.count - 1) { pairs[String(x[i...(i + 1)]), default: 0] += 1 }
        var shared = 0
        for i in 0..<(y.count - 1) {
            let pair = String(y[i...(i + 1)])
            if let left = pairs[pair], left > 0 {
                shared += 1
                pairs[pair] = left - 1
            }
        }
        return 2 * Double(shared) / Double(x.count + y.count - 2)
    }

    private static func artistScore(_ artists: [String], _ candidate: String) -> Double {
        let found = normalize(candidate)
        let padded = " \(found) "
        return artists.enumerated().map { index, artist -> Double in
            let name = normalize(artist)
            // Credits are often joined into one string; the main artist counts most.
            let score = padded.contains(" \(name) ") ? 1 : similarity(name, found)
            return index == 0 ? score : score * 0.8
        }.max() ?? 0
    }
}

struct ParsedTitle {
    var base: String
    var versions: Set<String>
    var versionDetail: String

    private static let versionWords: [(tag: String, words: [String])] = [
        ("live", ["live", "unplugged"]),
        ("remix", ["remix", "mix", "rework", "bootleg", "vip"]),
        ("acoustic", ["acoustic"]),
        ("instrumental", ["instrumental"]),
        ("karaoke", ["karaoke"]),
        ("demo", ["demo"]),
        ("spedup", ["sped up", "speed up", "nightcore"]),
        ("slowed", ["slowed"]),
        ("rerecorded", ["taylors version", "re recorded", "rerecorded"]),
        ("cover", ["cover"]),
    ]
    /// Labels for the ordinary recording, though they contain the word "mix".
    private static let ordinaryMixes = ["original mix", "stereo mix", "mono mix", "album mix"]
    private static let ignorable = ["feat", "ft", "featuring", "with", "remaster", "remastered",
                                    "explicit", "clean", "deluxe", "bonus track", "mono", "stereo",
                                    "original mix", "album version", "single version", "from"]

    init(_ title: String, album: String) {
        var remaining = title
        var versions: Set<String> = []
        var detail: [String] = []
        for qualifier in Self.qualifiers(in: title) {
            let tags = Self.versions(in: qualifier.text)
            if !tags.isEmpty {
                versions.formUnion(tags)
                detail.append(TrackMatcher.normalize(qualifier.text))
                remaining = remaining.replacingOccurrences(of: qualifier.raw, with: " ")
            } else if Self.isIgnorable(qualifier.text) {
                remaining = remaining.replacingOccurrences(of: qualifier.raw, with: " ")
            }
        }
        let albumName = " \(TrackMatcher.normalize(album)) "
        if [" live at ", " live in ", " live from ", " unplugged "].contains(where: albumName.contains)
            || Self.qualifiers(in: album).contains(where: { Self.versions(in: $0.text).contains("live") }) {
            versions.insert("live")
        }
        let base = TrackMatcher.normalize(remaining)
        self.base = base.isEmpty ? TrackMatcher.normalize(title) : base
        self.versions = versions
        versionDetail = detail.joined(separator: " ")
    }

    /// Text in brackets and after " - ". Plain title words never count, so "Live Forever" is not live.
    static func qualifiers(in title: String) -> [(raw: String, text: String)] {
        var found: [(raw: String, text: String)] = []
        var depth = 0
        var current = ""
        var outside = ""
        for character in title {
            if "([".contains(character) { depth += 1 }
            if depth > 0 { current.append(character) } else { outside.append(character) }
            if ")]".contains(character), depth > 0 {
                depth -= 1
                if depth == 0 {
                    found.append((current, String(current.dropFirst().dropLast())))
                    current = ""
                }
            }
        }
        for part in outside.components(separatedBy: " - ").dropFirst() {
            let text = part.trimmingCharacters(in: .whitespaces)
            if !text.isEmpty { found.append((" - \(text)", text)) }
        }
        return found
    }

    static func isIgnorable(_ qualifier: String) -> Bool {
        guard versions(in: qualifier).isEmpty else { return false }
        let padded = " \(TrackMatcher.normalize(qualifier)) "
        return ignorable.contains { word in
            ["with", "from", "feat", "ft", "featuring"].contains(word)
                ? padded.hasPrefix(" \(word) ") : padded.contains(" \(word) ")
        }
    }

    private static func versions(in qualifier: String) -> Set<String> {
        let text = TrackMatcher.normalize(qualifier)
        guard !ordinaryMixes.contains(where: text.contains) else { return [] }
        let padded = " \(text) "
        return Set(versionWords.filter { $0.words.contains { padded.contains(" \($0) ") } }.map(\.tag))
    }
}
