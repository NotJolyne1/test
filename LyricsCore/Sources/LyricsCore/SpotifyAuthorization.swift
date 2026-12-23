import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif

public struct SpotifyTokens: Codable, Equatable, Sendable {
    public var accessToken: String
    public var refreshToken: String
    public var expiresAt: Date
    /// Refresh tokens belong to the client that requested them.
    public var clientID: String

    public init(accessToken: String, refreshToken: String, expiresAt: Date, clientID: String) {
        self.accessToken = accessToken
        self.refreshToken = refreshToken
        self.expiresAt = expiresAt
        self.clientID = clientID
    }
}

public protocol TokenStorage: Sendable {
    func load() throws -> SpotifyTokens?
    func save(_ tokens: SpotifyTokens) throws
    func delete() throws
}

public enum SpotifyError: Error, Equatable, LocalizedError {
    case notConnected
    case authorizationExpired
    case authorizationDenied(String)
    case stateMismatch
    case rateLimited(retryAfter: TimeInterval)
    case premiumRequired
    case noActiveDevice
    case forbidden(String)
    case server(status: Int)
    case malformedResponse

    public var errorDescription: String? {
        switch self {
        case .notConnected: "Connect your Spotify account."
        case .authorizationExpired: "Spotify sign-in expired. Connect again."
        case .authorizationDenied(let reason): "Spotify sign-in failed: \(reason)."
        case .stateMismatch: "The sign-in response did not match this request. Try again."
        case .rateLimited(let wait): "Spotify is limiting requests. Retrying in \(Int(wait.rounded(.up))) s."
        case .premiumRequired: "Spotify Premium is required for playback controls."
        case .noActiveDevice: "No active Spotify device. Start playing in Spotify first."
        case .forbidden(let reason): "Spotify refused the request: \(reason)"
        case .server(let status): "Spotify is unavailable (HTTP \(status))."
        case .malformedResponse: "Spotify sent a response the app could not read."
        }
    }
}

/// Authorization Code with PKCE: no client secret exists anywhere in the app.
public struct SpotifyAuthorizationRequest: Sendable {
    public static let scopes = ["user-read-playback-state", "user-modify-playback-state"]

    public let clientID: String
    public let redirectURI: String
    public let state: String
    public let verifier: String
    private let challenge: String

    /// `sha256` comes from the caller because CryptoKit is Apple-only.
    public init(clientID: String, redirectURI: String, sha256: (Data) -> Data) {
        self.clientID = clientID
        self.redirectURI = redirectURI
        state = Self.random(32)
        verifier = Self.random(64)
        challenge = Self.challenge(for: verifier, sha256: sha256)
    }

    static func challenge(for verifier: String, sha256: (Data) -> Data) -> String {
        sha256(Data(verifier.utf8)).base64EncodedString()
            .replacingOccurrences(of: "+", with: "-")
            .replacingOccurrences(of: "/", with: "_")
            .replacingOccurrences(of: "=", with: "")
    }

    public var url: URL {
        .build("https://accounts.spotify.com/authorize", [
            ("client_id", clientID), ("response_type", "code"), ("redirect_uri", redirectURI),
            ("scope", Self.scopes.joined(separator: " ")), ("state", state),
            ("code_challenge_method", "S256"), ("code_challenge", challenge),
        ])
    }

    public func code(from callback: URL) throws -> String {
        let items = URLComponents(url: callback, resolvingAgainstBaseURL: false)?.queryItems ?? []
        func value(_ name: String) -> String? { items.first { $0.name == name }?.value }
        guard value("state") == state else { throw SpotifyError.stateMismatch }
        if let reason = value("error") { throw SpotifyError.authorizationDenied(reason) }
        guard let code = value("code"), !code.isEmpty else { throw SpotifyError.malformedResponse }
        return code
    }

    private static func random(_ count: Int) -> String {
        let alphabet = Array("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789")
        var generator = SystemRandomNumberGenerator() // Cryptographically secure on Apple platforms.
        return String((0..<count).map { _ in alphabet.randomElement(using: &generator)! })
    }
}

/// Owns the tokens: exchange, refresh, rotation and sign-out.
public actor SpotifyTokenManager {
    private let http: HTTPClient
    private let storage: TokenStorage
    private let now: @Sendable () -> Date
    private var refresh: Task<SpotifyTokens, Error>?

    public init(http: HTTPClient, storage: TokenStorage, now: @escaping @Sendable () -> Date = { Date() }) {
        self.http = http
        self.storage = storage
        self.now = now
    }

    public func isConnected() throws -> Bool { try storage.load() != nil }

    public func disconnect() throws {
        refresh?.cancel()
        refresh = nil
        try storage.delete()
    }

    public func exchange(code: String, for request: SpotifyAuthorizationRequest) async throws {
        let tokens = try await requestTokens([
            ("grant_type", "authorization_code"), ("code", code),
            ("redirect_uri", request.redirectURI), ("client_id", request.clientID),
            ("code_verifier", request.verifier),
        ], clientID: request.clientID, previousRefreshToken: nil)
        try storage.save(tokens)
    }

    /// Pass the token Spotify just rejected to force a refresh.
    public func accessToken(rejecting rejected: String? = nil) async throws -> String {
        guard let tokens = try storage.load() else { throw SpotifyError.notConnected }
        if tokens.accessToken != rejected, tokens.expiresAt.timeIntervalSince(now()) > 60 {
            return tokens.accessToken
        }
        // Share one refresh: rotation can invalidate a refresh token used twice.
        if let refresh { return try await refresh.value.accessToken }
        let task = Task {
            try await requestTokens([
                ("grant_type", "refresh_token"), ("refresh_token", tokens.refreshToken),
                ("client_id", tokens.clientID),
            ], clientID: tokens.clientID, previousRefreshToken: tokens.refreshToken)
        }
        refresh = task
        defer { if refresh == task { refresh = nil } }
        do {
            let renewed = try await task.value
            // Do not restore a session that was disconnected meanwhile.
            guard refresh == task else { throw SpotifyError.notConnected }
            try storage.save(renewed)
            return renewed.accessToken
        } catch SpotifyError.authorizationExpired {
            if refresh == task { try storage.delete() }
            throw SpotifyError.authorizationExpired
        }
    }

    private func requestTokens(_ form: [(String, String)], clientID: String,
                               previousRefreshToken: String?) async throws -> SpotifyTokens {
        struct Success: Decodable {
            var access_token: String
            var refresh_token: String?
            var expires_in: Double
        }
        struct Failure: Decodable {
            var error: String
            var error_description: String?
        }
        var request = URLRequest(url: URL(string: "https://accounts.spotify.com/api/token")!)
        request.httpMethod = "POST"
        request.setValue("application/x-www-form-urlencoded", forHTTPHeaderField: "Content-Type")
        request.httpBody = Data((URL.build("https://form.invalid", form).query(percentEncoded: true) ?? "").utf8)

        let response = try await http.send(request)
        guard response.status == 200 else {
            if response.status == 429 { throw SpotifyError.rateLimited(retryAfter: response.retryAfter ?? 30) }
            guard response.status < 500 else { throw SpotifyError.server(status: response.status) }
            let failure = try? JSONDecoder().decode(Failure.self, from: response.data)
            if failure?.error == "invalid_grant", previousRefreshToken != nil {
                throw SpotifyError.authorizationExpired
            }
            throw SpotifyError.authorizationDenied(
                failure?.error_description ?? failure?.error ?? "HTTP \(response.status)")
        }
        guard let body = try? JSONDecoder().decode(Success.self, from: response.data),
              let refreshToken = body.refresh_token ?? previousRefreshToken else {
            throw SpotifyError.malformedResponse
        }
        return SpotifyTokens(accessToken: body.access_token, refreshToken: refreshToken,
                             expiresAt: now().addingTimeInterval(body.expires_in), clientID: clientID)
    }
}
