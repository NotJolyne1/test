import Foundation

/// Parses LRC, including repeated line stamps, `[offset:]`, and enhanced `<mm:ss.xx>` word stamps.
public enum LRCParser {
    public static func parse(_ source: String) -> [LyricLine] {
        var offset: TimeInterval = 0
        var result: [LyricLine] = []

        for raw in source.split(whereSeparator: \.isNewline) {
            var rest = raw.trimmingCharacters(in: .whitespaces)[...]
            var stamps: [TimeInterval] = []
            while rest.first == "[", let close = rest.firstIndex(of: "]") {
                let tag = rest[rest.index(after: rest.startIndex)..<close]
                if let time = time(tag) {
                    stamps.append(time)
                } else if stamps.isEmpty, tag.contains(":") {
                    if tag.lowercased().hasPrefix("offset:"),
                       let ms = Double(tag.dropFirst(7).trimmingCharacters(in: .whitespaces)) {
                        offset = ms / 1000
                    }
                } else {
                    break // Bracketed lyric text such as "[Chorus]".
                }
                rest = rest[rest.index(after: close)...]
            }
            guard let first = stamps.first else { continue }
            let (text, words) = wordTimings(String(rest))
            for stamp in stamps {
                // Word stamps are absolute, so repeats of the line shift them.
                let shifted = words.map { LyricWord(start: $0.start + stamp - first, text: $0.text) }
                result.append(LyricLine(start: stamp, text: text, words: shifted))
            }
        }

        // A positive LRC offset makes lyrics appear sooner.
        return result.enumerated()
            .sorted { ($0.element.start, $0.offset) < ($1.element.start, $1.offset) }
            .map { _, line in
                LyricLine(start: max(0, line.start - offset), text: line.text,
                          words: line.words.map {
                              LyricWord(start: max(0, $0.start - offset), text: $0.text)
                          })
            }
    }

    /// Accepts `m:ss`, `mm:ss.xx`, `mm:ss.xxx`, `mm:ss:xx` and `h:mm:ss.xx`.
    static func time(_ text: some StringProtocol) -> TimeInterval? {
        let parts = String(text).components(separatedBy: ":")
        guard parts.count == 2 || parts.count == 3 else { return nil }
        let digits = Set("0123456789.")
        for part in parts where part.isEmpty || !part.allSatisfy(digits.contains) { return nil }
        guard let first = Double(parts[0]), let second = Double(parts[1]) else { return nil }
        guard parts.count == 3 else { return second < 60 ? first * 60 + second : nil }
        guard let third = Double(parts[2]) else { return nil }
        if parts[2].contains(".") { return first * 3600 + second * 60 + third }
        return first * 60 + second + third / pow(10, Double(parts[2].count))
    }

    private static func wordTimings(_ body: String) -> (String, [LyricWord]) {
        var words: [LyricWord] = []
        var text = ""
        var pending: TimeInterval?
        var buffer = ""

        func flush() {
            text += buffer
            if let start = pending, !buffer.trimmingCharacters(in: .whitespaces).isEmpty {
                words.append(LyricWord(start: start, text: buffer))
            }
            buffer = ""
        }

        var rest = body[...]
        while let character = rest.first {
            if character == "<", let close = rest.firstIndex(of: ">"),
               let stamp = time(rest[rest.index(after: rest.startIndex)..<close]) {
                flush()
                pending = stamp
                rest = rest[rest.index(after: close)...]
                if buffer.isEmpty, text.isEmpty || text.hasSuffix(" ") {
                    rest = rest.drop { $0 == " " }
                }
            } else {
                buffer.append(character)
                rest = rest.dropFirst()
            }
        }
        flush()
        return (text.trimmingCharacters(in: .whitespaces), words)
    }
}
