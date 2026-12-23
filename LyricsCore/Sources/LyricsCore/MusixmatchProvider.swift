import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif

/// Musixmatch's official API, using the user's own key. Word and line timing depend on their plan.
public struct MusixmatchProvider: LyricsProvider {
    public static let providerID = "Musixmatch"
    public let id = MusixmatchProvider.providerID
    public let allowsPersistentCache = false

    private let http: HTTPClient
    private let apiKey: String
    private let base = "https://api.musixmatch.com/ws/1.1"

    public init(http: HTTPClient, apiKey: String) {
        self.http = http
        self.apiKey = apiKey
    }

    private struct Envelope<Body: Decodable>: Decodable {
        struct Message: Decodable {
            struct Header: Decodable { var status_code: Int }
            var header: Header
            /// Errors send an empty array here instead of an object.
            var body: Body?

            enum CodingKeys: CodingKey { case header, body }
            init(from decoder: Decoder) throws {
                let container = try decoder.container(keyedBy: CodingKeys.self)
                header = try container.decode(Header.self, forKey: .header)
                body = header.status_code == 200 ? try container.decode(Body.self, forKey: .body) : nil
            }
        }
        var message: Message
    }

    private struct MatchBody: Decodable {
        struct Match: Decodable {
            var commontrack_id: Int
            var track_name: String?
            var artist_name: String?
            var album_name: String?
            var track_length: Double?
            var instrumental: Int?
            var has_richsync: Int?
            var has_subtitles: Int?
        }
        var track: Match
    }

    private struct RichsyncBody: Decodable {
        struct Richsync: Decodable {
            var richsync_body: String
            var richsync_length: Double?
            var lyrics_copyright: String?
        }
        var richsync: Richsync
    }

    private struct SubtitleBody: Decodable {
        struct Subtitle: Decodable {
            var subtitle_body: String
            var subtitle_length: Double?
            var lyrics_copyright: String?
        }
        var subtitle: Subtitle
    }

    public func lyrics(for track: Track) async throws -> Lyrics? {
        guard let match: MatchBody = try await call("matcher.track.get", [
            ("q_track", track.title), ("q_artist", track.artists.first ?? ""), ("q_album", track.album),
        ]) else { return nil }
        let found = match.track
        let candidate = TrackMatcher.Candidate(
            title: found.track_name ?? "", artist: found.artist_name ?? "",
            album: found.album_name ?? "", duration: found.track_length)
        guard TrackMatcher.score(candidate, for: track) != nil else { return nil }
        if found.instrumental == 1 { return Lyrics(body: .instrumental, providerID: id) }

        let song = [("commontrack_id", String(found.commontrack_id))]
        if found.has_richsync == 1 {
            do {
                if let result: RichsyncBody = try await call("track.richsync.get", song),
                   TrackMatcher.timingIsTrustworthy(
                       result.richsync.richsync_length ?? found.track_length, for: track) {
                    let lines = try Self.parseRichsync(result.richsync.richsync_body)
                    if !lines.isEmpty {
                        return Lyrics(body: .synced(lines), providerID: id,
                                      copyright: result.richsync.lyrics_copyright)
                    }
                }
            } catch let error as LyricsProviderError {
                // Word timing is a higher tier. Line timing may still be allowed.
                CoreLog.info("Musixmatch word timing unavailable: \(error.localizedDescription)")
            }
        }
        if found.has_subtitles == 1,
           let result: SubtitleBody = try await call("track.subtitle.get", song + [("subtitle_format", "lrc")]),
           TrackMatcher.timingIsTrustworthy(
               result.subtitle.subtitle_length ?? found.track_length, for: track) {
            let lines = LRCParser.parse(result.subtitle.subtitle_body)
            if !lines.isEmpty {
                return Lyrics(body: .synced(lines), providerID: id,
                              copyright: result.subtitle.lyrics_copyright)
            }
        }
        return nil
    }

    private struct RichLine: Decodable {
        struct Piece: Decodable {
            var c: String
            var o: Double
        }
        var ts: Double
        var l: [Piece]
        var x: String?
    }

    /// `ts` is the line start; each piece `c` begins `o` seconds later. Spaces are separate pieces.
    static func parseRichsync(_ json: String) throws -> [LyricLine] {
        guard let lines = try? JSONDecoder().decode([RichLine].self, from: Data(json.utf8)) else {
            throw LyricsProviderError.malformedResponse(provider: providerID)
        }
        return lines.map { line in
            var words: [LyricWord] = []
            for piece in line.l {
                if piece.c.allSatisfy(\.isWhitespace) {
                    if !words.isEmpty { words[words.count - 1].text += piece.c }
                } else {
                    words.append(LyricWord(start: line.ts + piece.o, text: piece.c))
                }
            }
            let joined = words.map(\.text).joined().trimmingCharacters(in: .whitespaces)
            return LyricLine(start: line.ts, text: joined.isEmpty ? line.x ?? "" : joined, words: words)
        }.sorted { $0.start < $1.start }
    }

    private func call<Body: Decodable>(_ method: String, _ query: [(String, String)]) async throws -> Body? {
        let request = URLRequest(url: .build("\(base)/\(method)", query + [("apikey", apiKey)]))
        let response = try await http.send(request)
        guard let envelope = try? JSONDecoder().decode(Envelope<Body>.self, from: response.data) else {
            if response.status != 200 {
                throw LyricsProviderError.server(provider: id, status: response.status)
            }
            throw LyricsProviderError.malformedResponse(provider: id)
        }
        // Musixmatch reports failures inside the envelope, usually with HTTP 200.
        switch envelope.message.header.status_code {
        case 200: return envelope.message.body
        case 404: return nil
        case 401: throw LyricsProviderError.rejectedCredentials(provider: id)
        case 402, 403, 429: throw LyricsProviderError.planLimit(provider: id)
        case let status: throw LyricsProviderError.server(provider: id, status: status)
        }
    }
}
