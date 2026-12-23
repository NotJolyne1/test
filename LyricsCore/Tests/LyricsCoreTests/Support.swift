import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif
@testable import LyricsCore

/// Answers from a script and records what was asked.
final class StubHTTP: HTTPClient, @unchecked Sendable {
    typealias Handler = @Sendable (URLRequest, Int) throws -> HTTPResponse
    private let lock = NSLock()
    private var log: [URLRequest] = []
    private let handler: Handler
    private let delay: Duration

    init(delay: Duration = .zero, _ handler: @escaping Handler) {
        self.handler = handler
        self.delay = delay
    }

    var requests: [URLRequest] { lock.withLock { log } }

    func send(_ request: URLRequest) async throws -> HTTPResponse {
        let index = lock.withLock { log.append(request); return log.count - 1 }
        if delay > .zero { try await Task.sleep(for: delay) }
        return try handler(request, index)
    }
}

final class MemoryStorage: TokenStorage, @unchecked Sendable {
    private let lock = NSLock()
    private var tokens: SpotifyTokens?
    init(_ tokens: SpotifyTokens? = nil) { self.tokens = tokens }
    func load() -> SpotifyTokens? { lock.withLock { tokens } }
    func save(_ tokens: SpotifyTokens) { lock.withLock { self.tokens = tokens } }
    func delete() { lock.withLock { tokens = nil } }
}

extension HTTPResponse {
    static func json(_ text: String, status: Int = 200, headers: [String: String] = [:]) -> HTTPResponse {
        HTTPResponse(status: status, data: Data(text.utf8), headers: headers)
    }
}

func makeTrack(_ title: String = "Song", artists: [String] = ["Artist"], album: String = "Album",
               duration: TimeInterval = 200, id: String? = "id1") -> Track {
    Track(id: id, title: title, artists: artists, album: album, duration: duration)
}

func temporaryDirectory() -> URL {
    FileManager.default.temporaryDirectory.appendingPathComponent("lyrics-\(UUID().uuidString)")
}
