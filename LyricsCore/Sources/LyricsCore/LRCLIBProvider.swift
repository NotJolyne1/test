import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif

/// https://lrclib.net: free, community-contributed, no key.
public struct LRCLIBProvider: LyricsProvider {
    public static let providerID = "LRCLIB"
    public let id = LRCLIBProvider.providerID
    public let allowsPersistentCache = true

    private let http: HTTPClient
    private let userAgent: String
    private let base = "https://lrclib.net/api"

    public init(http: HTTPClient, userAgent: String) {
        self.http = http
        self.userAgent = userAgent
    }

    struct Record: Decodable {
        var trackName: String?
        var artistName: String?
        var albumName: String?
        var duration: Double?
        var instrumental: Bool?
        var plainLyrics: String?
        var syncedLyrics: String?
    }

    public func lyrics(for track: Track) async throws -> Lyrics? {
        let artist = track.artists.first ?? ""
        var records: [Record] = []

        // The exact lookup is cheapest. Search only when it has no timed lyrics.
        if let exact: Record = try await get("get", [
            ("track_name", track.title), ("artist_name", artist),
            ("album_name", track.album), ("duration", String(Int(track.duration.rounded()))),
        ]) {
            records.append(exact)
        }
        if let lyrics = best(records, for: track), lyrics.quality != .plain { return lyrics }

        let found: [Record]? = try await get("search", [
            ("track_name", TrackMatcher.searchTitle(track.title)), ("artist_name", artist),
        ])
        records += found ?? []
        return best(records, for: track)
    }

    func best(_ records: [Record], for track: Track) -> Lyrics? {
        records.compactMap { record -> (Lyrics, Double)? in
            let candidate = TrackMatcher.Candidate(
                title: record.trackName ?? "", artist: record.artistName ?? "",
                album: record.albumName ?? "", duration: record.duration)
            guard let score = TrackMatcher.score(candidate, for: track),
                  let body = body(record, for: track) else { return nil }
            return (Lyrics(body: body, providerID: id), score)
        }
        .max { ($0.0.quality, $0.1) < ($1.0.quality, $1.1) }?.0
    }

    private func body(_ record: Record, for track: Track) -> Lyrics.Body? {
        if let synced = record.syncedLyrics,
           TrackMatcher.timingIsTrustworthy(record.duration, for: track) {
            let lines = LRCParser.parse(synced)
            if lines.contains(where: { !$0.text.isEmpty }) { return .synced(lines) }
        }
        if let plain = record.plainLyrics?.trimmingCharacters(in: .whitespacesAndNewlines), !plain.isEmpty {
            return .plain(plain)
        }
        return record.instrumental == true ? .instrumental : nil
    }

    private func get<T: Decodable>(_ path: String, _ query: [(String, String)]) async throws -> T? {
        var request = URLRequest(url: .build("\(base)/\(path)", query))
        request.setValue(userAgent, forHTTPHeaderField: "User-Agent")
        let response = try await http.send(request)
        switch response.status {
        case 200: break
        case 404: return nil
        case 429: throw LyricsProviderError.planLimit(provider: id)
        default: throw LyricsProviderError.server(provider: id, status: response.status)
        }
        do {
            return try JSONDecoder().decode(T.self, from: response.data)
        } catch {
            throw LyricsProviderError.malformedResponse(provider: id)
        }
    }
}
