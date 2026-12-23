import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif

public enum PlaybackCommand: Sendable {
    case play, pause, next, previous
}

/// Spotify Web API player calls.
public struct SpotifyManager: Sendable {
    private let http: HTTPClient
    private let tokens: SpotifyTokenManager
    private let now: @Sendable () -> TimeInterval
    private let base = "https://api.spotify.com/v1/me/player"

    /// `http` must not retry on its own: a hidden retry would corrupt the latency measurement.
    public init(http: HTTPClient, tokens: SpotifyTokenManager,
                now: @escaping @Sendable () -> TimeInterval = { MonotonicTime.now() }) {
        self.http = http
        self.tokens = tokens
        self.now = now
    }

    /// Nil when nothing is playing anywhere on the account.
    public func playback() async throws -> PlaybackSnapshot? {
        let request = URLRequest(url: .build(base, [("additional_types", "track,episode")]))
        let (response, sent, received) = try await send(request)
        if response.status == 204 || response.data.isEmpty { return nil }
        return try Self.decode(response.data, sent: sent, received: received)
    }

    public func perform(_ command: PlaybackCommand) async throws {
        let (method, path) = switch command {
        case .play: ("PUT", "play")
        case .pause: ("PUT", "pause")
        case .next: ("POST", "next")
        case .previous: ("POST", "previous")
        }
        var request = URLRequest(url: URL(string: "\(base)/\(path)")!)
        request.httpMethod = method
        request.httpBody = Data() // Spotify requires Content-Length, even when it is zero.
        _ = try await send(request)
    }

    private func send(_ original: URLRequest) async throws
        -> (response: HTTPResponse, sent: TimeInterval, received: TimeInterval) {
        var token = try await tokens.accessToken()
        var isRetry = false
        while true {
            var request = original
            request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
            let sent = now()
            let response = try await http.send(request)
            let received = now()
            switch response.status {
            case 200..<300:
                return (response, sent, received)
            case 401 where !isRetry:
                token = try await tokens.accessToken(rejecting: token)
                isRetry = true
            case 401:
                throw SpotifyError.authorizationExpired
            case 429:
                throw SpotifyError.rateLimited(retryAfter: response.retryAfter ?? 30)
            case 403, 404:
                throw Self.refusal(response)
            default:
                throw SpotifyError.server(status: response.status)
            }
        }
    }

    private static func refusal(_ response: HTTPResponse) -> SpotifyError {
        struct Body: Decodable {
            struct Detail: Decodable {
                var message: String?
                var reason: String?
            }
            var error: Detail
        }
        let detail = (try? JSONDecoder().decode(Body.self, from: response.data))?.error
        switch detail?.reason {
        case "PREMIUM_REQUIRED": return .premiumRequired
        case "NO_ACTIVE_DEVICE": return .noActiveDevice
        default: return .forbidden(detail?.message ?? "HTTP \(response.status)")
        }
    }

    private struct Player: Decodable {
        struct Device: Decodable { var name: String? }
        struct Item: Decodable {
            struct Named: Decodable { var name: String? }
            var id: String?
            var name: String?
            var type: String?
            var duration_ms: Double?
            var explicit: Bool?
            var artists: [Named]?
            var album: Named?
            var external_urls: [String: String]?
        }
        var device: Device?
        var is_playing: Bool
        var progress_ms: Double?
        var currently_playing_type: String?
        var item: Item?
    }

    static func decode(_ data: Data, sent: TimeInterval, received: TimeInterval) throws -> PlaybackSnapshot {
        guard let player = try? JSONDecoder().decode(Player.self, from: data) else {
            throw SpotifyError.malformedResponse
        }
        let content: PlaybackContent
        if player.currently_playing_type == "ad" {
            content = .advertisement
        } else if let item = player.item, let name = item.name {
            if item.type == "episode" {
                content = .episode(title: name)
            } else {
                content = .track(Track(
                    id: item.id, title: name, artists: item.artists?.compactMap(\.name) ?? [],
                    album: item.album?.name ?? "", duration: (item.duration_ms ?? 0) / 1000,
                    isExplicit: item.explicit ?? false,
                    url: item.external_urls?["spotify"].flatMap(URL.init(string:))))
            }
        } else {
            content = .unknown
        }
        // `timestamp` marks the last player state change, not when progress was read, so it
        // cannot date the reading. The middle of the round trip is the best estimate.
        return PlaybackSnapshot(
            content: content, isPlaying: player.is_playing, position: (player.progress_ms ?? 0) / 1000,
            measuredAt: (sent + received) / 2, uncertainty: max(0, received - sent) / 2,
            deviceName: player.device?.name)
    }
}
