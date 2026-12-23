import AuthenticationServices
import CryptoKit
import LyricsCore
import UIKit

/// Runs Spotify's OAuth page in the system browser sheet.
@MainActor
final class SpotifyAuthentication: NSObject, ASWebAuthenticationPresentationContextProviding {
    static let callbackScheme = "lyriclane"
    static let redirectURI = "lyriclane://spotify-callback"

    private var session: ASWebAuthenticationSession?

    /// Returns false when the user closed the sheet.
    func signIn(clientID: String, tokens: SpotifyTokenManager) async throws -> Bool {
        let request = SpotifyAuthorizationRequest(clientID: clientID, redirectURI: Self.redirectURI) {
            Data(SHA256.hash(data: $0))
        }
        defer { session = nil }
        do {
            let callback = try await openPage(request.url)
            try await tokens.exchange(code: request.code(from: callback), for: request)
            return true
        } catch let error as ASWebAuthenticationSessionError where error.code == .canceledLogin {
            return false
        }
    }

    private func openPage(_ url: URL) async throws -> URL {
        try await withCheckedThrowingContinuation { continuation in
            let session = ASWebAuthenticationSession(
                url: url, callback: .customScheme(Self.callbackScheme)
            ) { @Sendable callback, error in
                if let callback {
                    continuation.resume(returning: callback)
                } else {
                    continuation.resume(throwing: error ?? SpotifyError.malformedResponse)
                }
            }
            session.presentationContextProvider = self
            self.session = session
            // When this returns false the completion handler still reports the error.
            session.start()
        }
    }

    func presentationAnchor(for session: ASWebAuthenticationSession) -> ASPresentationAnchor {
        let scenes = UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
        return scenes.compactMap(\.keyWindow).first ?? ASPresentationAnchor()
    }
}
