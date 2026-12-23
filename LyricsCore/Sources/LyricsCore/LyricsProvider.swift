import Foundation

/// A lyrics source. Add one by conforming to this and registering it in the app's provider list.
public protocol LyricsProvider: Sendable {
    var id: String { get }
    /// False when the source's terms do not clearly allow storing lyrics on disk.
    var allowsPersistentCache: Bool { get }
    /// Returns nil when the source answered and has nothing for this recording.
    func lyrics(for track: Track) async throws -> Lyrics?
}

public enum LyricsProviderError: Error, Equatable, LocalizedError {
    case rejectedCredentials(provider: String)
    case planLimit(provider: String)
    case server(provider: String, status: Int)
    case malformedResponse(provider: String)

    public var errorDescription: String? {
        switch self {
        case .rejectedCredentials(let name): "\(name) rejected the API key."
        case .planLimit(let name): "\(name) refused the request: usage limit or plan restriction."
        case .server(let name, let status): "\(name) is unavailable (HTTP \(status))."
        case .malformedResponse(let name): "\(name) sent a response the app could not read."
        }
    }
}
