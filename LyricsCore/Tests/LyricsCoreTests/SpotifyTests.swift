import Foundation
import Testing
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif
@testable import LyricsCore

private func snapshot(_ position: TimeInterval, at time: TimeInterval, playing: Bool = true,
                      uncertainty: TimeInterval = 0.1, track: Track = makeTrack()) -> PlaybackSnapshot {
    PlaybackSnapshot(content: .track(track), isPlaying: playing, position: position,
                     measuredAt: time, uncertainty: uncertainty)
}

@Suite struct PlaybackMonitorTests {
    @Test func extrapolatesAndIgnoresJitter() {
        var monitor = PlaybackMonitor()
        _ = monitor.ingest(snapshot(10, at: 0))
        #expect(monitor.ingest(snapshot(14.15, at: 4)) == [])
        #expect(monitor.clock.position(at: 5) == 15) // 0.15 s is within the error bound.
        #expect(monitor.ingest(snapshot(18.6, at: 8)) == [])
        #expect(abs(monitor.clock.position(at: 9) - 19.6) < 1e-9) // 0.6 s is real drift.
    }

    @Test func prefersTheBetterMeasurement() {
        var monitor = PlaybackMonitor()
        _ = monitor.ingest(snapshot(10, at: 0, uncertainty: 0.8))
        _ = monitor.ingest(snapshot(14.3, at: 4, uncertainty: 0.05))
        #expect(abs(monitor.clock.position(at: 4) - 14.3) < 1e-9)
    }

    @Test func pauseResumeSeekAndStop() {
        var monitor = PlaybackMonitor()
        _ = monitor.ingest(snapshot(10, at: 0))
        #expect(monitor.ingest(snapshot(12, at: 4, playing: false)) == [.paused])
        #expect(monitor.clock.position(at: 100) == 12)
        #expect(monitor.ingest(snapshot(12, at: 101)) == [.resumed])
        #expect(monitor.ingest(snapshot(90, at: 105)) == [.seeked(from: 16, to: 90)])
        #expect(monitor.clock.position(at: 106) == 91)
        #expect(monitor.ingest(nil) == [.stopped])
        #expect(monitor.ingest(nil) == [])
    }

    @Test func trackChangesAndRepeatOne() {
        var monitor = PlaybackMonitor()
        #expect(monitor.ingest(snapshot(195, at: 0)) == [.contentChanged(.track(makeTrack()))])
        #expect(monitor.ingest(snapshot(1, at: 6)) == [.seeked(from: 200, to: 1)])
        let next = makeTrack("Next", id: "id2")
        #expect(monitor.ingest(snapshot(0.4, at: 10, track: next)) == [.contentChanged(.track(next))])
        #expect(monitor.clock.position(at: 11) == 1.4)
    }

    @Test func stallHoldsThenRecovers() {
        var monitor = PlaybackMonitor()
        _ = monitor.ingest(snapshot(10, at: 0))
        #expect(monitor.ingest(snapshot(10, at: 4)) == []) // Possibly a cached response.
        #expect(monitor.ingest(snapshot(10, at: 8)) == [.stalled])
        #expect(monitor.clock.position(at: 50) == 10)
        #expect(monitor.ingest(snapshot(10, at: 12)) == [])
        #expect(monitor.ingest(snapshot(13, at: 16)) == [.resumed])
        #expect(monitor.clock.position(at: 17) == 14)
    }

    @Test func clockStaysWithinTheTrack() {
        var monitor = PlaybackMonitor()
        _ = monitor.ingest(snapshot(199, at: 0))
        #expect(monitor.clock.position(at: 60) == 200)
        #expect(monitor.clock.position(at: -5) == 199)
    }

    @Test func pollingAdapts() {
        func delay(_ playing: Bool, content: Bool = true, remaining: Double? = nil, failures: Int = 0,
                   retry: Double? = nil, low: Bool = false) -> Double {
            PollingPolicy.delay(isPlaying: playing, hasContent: content, remaining: remaining,
                                failures: failures, retryAfter: retry, lowPower: low)
        }
        #expect(delay(true, remaining: 100) == 4)
        #expect(abs(delay(true, remaining: 1.6) - 2) < 1e-9)
        #expect(delay(true, remaining: 0) == 1)
        #expect(delay(false) == 5)
        #expect(delay(false, content: false) == 10)
        #expect(delay(true, failures: 1) == 2)
        #expect(delay(true, failures: 50) == 30)
        #expect(delay(true, failures: 1, retry: 90) == 90)
        #expect(delay(true, remaining: 100, low: true) == 8)
    }
}

private let validTokens = SpotifyTokens(accessToken: "old", refreshToken: "r1",
                                        expiresAt: .distantFuture, clientID: "client")
private let refreshed = #"{"access_token":"new","refresh_token":"r2","expires_in":3600}"#

@Suite struct SpotifyTests {
    @Test func pkceMatchesTheRFCExample() {
        // RFC 7636 appendix B: verifier digest and expected challenge.
        let digest = Data([19, 211, 30, 150, 26, 26, 216, 236, 47, 22, 177, 12, 76, 152, 46, 8,
                           118, 168, 120, 173, 109, 241, 68, 86, 110, 225, 137, 74, 203, 112, 249, 195])
        #expect(SpotifyAuthorizationRequest.challenge(for: "any") { _ in digest }
            == "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM")
    }

    @Test func callbackIsValidated() throws {
        let request = SpotifyAuthorizationRequest(clientID: "c", redirectURI: "app://cb") { $0 }
        #expect(try request.code(from: URL(string: "app://cb?code=abc&state=\(request.state)")!) == "abc")
        #expect(throws: SpotifyError.stateMismatch) {
            try request.code(from: URL(string: "app://cb?code=abc&state=evil")!)
        }
        #expect(throws: SpotifyError.authorizationDenied("access_denied")) {
            try request.code(from: URL(string: "app://cb?error=access_denied&state=\(request.state)")!)
        }
        #expect((43...128).contains(request.verifier.count))
        #expect(request.url.absoluteString.contains("redirect_uri=app%3A%2F%2Fcb"))
    }

    @Test func concurrentRefreshesShareOneRequestAndRotate() async throws {
        let storage = MemoryStorage(SpotifyTokens(accessToken: "old", refreshToken: "r1",
                                                  expiresAt: .distantPast, clientID: "client"))
        let http = StubHTTP(delay: .milliseconds(30)) { _, _ in .json(refreshed) }
        let manager = SpotifyTokenManager(http: http, storage: storage)
        async let a = manager.accessToken()
        async let b = manager.accessToken()
        #expect(try await [a, b] == ["new", "new"])
        #expect(http.requests.count == 1)
        #expect(storage.load()?.refreshToken == "r2")
        let body = String(decoding: http.requests[0].httpBody ?? Data(), as: UTF8.self)
        #expect(body == "grant_type=refresh_token&refresh_token=r1&client_id=client")
    }

    @Test func expiredGrantSignsOutButOutageDoesNot() async {
        let stale = SpotifyTokens(accessToken: "old", refreshToken: "r1", expiresAt: .distantPast, clientID: "c")
        let storage = MemoryStorage(stale)
        let outage = SpotifyTokenManager(http: StubHTTP { _, _ in .json("", status: 503) }, storage: storage)
        await #expect(throws: SpotifyError.server(status: 503)) { try await outage.accessToken() }
        #expect(storage.load() == stale)
        let expired = SpotifyTokenManager(
            http: StubHTTP { _, _ in .json(#"{"error":"invalid_grant"}"#, status: 400) }, storage: storage)
        await #expect(throws: SpotifyError.authorizationExpired) { try await expired.accessToken() }
        #expect(storage.load() == nil)
    }

    @Test func disconnectDuringRefreshStaysDisconnected() async throws {
        let storage = MemoryStorage(SpotifyTokens(accessToken: "old", refreshToken: "r1",
                                                  expiresAt: .distantPast, clientID: "c"))
        let manager = SpotifyTokenManager(
            http: StubHTTP(delay: .milliseconds(50)) { _, _ in .json(refreshed) }, storage: storage)
        let pending = Task { try await manager.accessToken() }
        try await Task.sleep(for: .milliseconds(15))
        try await manager.disconnect()
        _ = await pending.result
        #expect(storage.load() == nil)
    }

    private func spotify(_ handler: @escaping StubHTTP.Handler) -> (SpotifyManager, StubHTTP) {
        let http = StubHTTP(handler)
        return (SpotifyManager(http: http, tokens: SpotifyTokenManager(http: http, storage: MemoryStorage(validTokens))), http)
    }

    @Test func decodesATrack() throws {
        let json = #"{"device":{"name":"iPhone"},"progress_ms":61500,"is_playing":true,"currently_playing_type":"track","timestamp":1,"item":{"id":"x","name":"Song","type":"track","duration_ms":200000,"explicit":true,"artists":[{"name":"A"},{"name":"B"}],"album":{"name":"Al"},"external_urls":{"spotify":"https://open.spotify.com/track/x"}}}"#
        let result = try SpotifyManager.decode(Data(json.utf8), sent: 100, received: 100.4)
        #expect(result.content.track?.artistLine == "A, B")
        #expect(result.content.track?.duration == 200)
        #expect(result.position == 61.5)
        #expect(abs(result.measuredAt - 100.2) < 1e-9)
        #expect(abs(result.uncertainty - 0.2) < 1e-9)
        #expect(result.deviceName == "iPhone")
    }

    @Test func decodesAdsEpisodesAndEmptyItems() throws {
        func content(_ json: String) throws -> PlaybackContent {
            try SpotifyManager.decode(Data(json.utf8), sent: 0, received: 0).content
        }
        #expect(try content(#"{"is_playing":true,"currently_playing_type":"ad","item":null}"#) == .advertisement)
        #expect(try content(#"{"is_playing":true,"currently_playing_type":"episode","item":{"id":"e","name":"Ep","type":"episode"}}"#) == .episode(title: "Ep"))
        #expect(try content(#"{"is_playing":false,"item":null}"#) == .unknown)
    }

    @Test func statusCodes() async throws {
        let (idle, _) = spotify { _, _ in HTTPResponse(status: 204) }
        #expect(try await idle.playback() == nil)
        let (limited, _) = spotify { _, _ in HTTPResponse(status: 429, headers: ["retry-after": "7"]) }
        await #expect(throws: SpotifyError.rateLimited(retryAfter: 7)) { try await limited.playback() }
        let (free, _) = spotify { _, _ in .json(#"{"error":{"status":403,"message":"m","reason":"PREMIUM_REQUIRED"}}"#, status: 403) }
        await #expect(throws: SpotifyError.premiumRequired) { try await free.perform(.next) }
    }

    @Test func rejectedTokenIsRefreshedOnce() async throws {
        let (manager, http) = spotify { request, _ in
            if request.url!.host == "accounts.spotify.com" { return .json(refreshed) }
            return HTTPResponse(status: request.value(forHTTPHeaderField: "Authorization") == "Bearer new" ? 204 : 401)
        }
        #expect(try await manager.playback() == nil)
        #expect(http.requests.count == 3)
    }
}

@Suite struct RetryTests {
    private func client(_ stub: StubHTTP) -> RetryingHTTPClient { RetryingHTTPClient(base: stub, sleep: { _ in }) }
    private var get: URLRequest { URLRequest(url: URL(string: "https://example.com")!) }

    @Test func recoversFromTransientFailures() async throws {
        let stub = StubHTTP { _, index in
            if index == 0 { throw URLError(.networkConnectionLost) }
            return HTTPResponse(status: index == 1 ? 503 : 200)
        }
        #expect(try await client(stub).send(get).status == 200)
        #expect(stub.requests.count == 3)
    }

    @Test func givesUpAndRespectsLimits() async throws {
        let down = StubHTTP { _, _ in HTTPResponse(status: 500) }
        #expect(try await client(down).send(get).status == 500)
        #expect(down.requests.count == 3)
        let longWait = StubHTTP { _, _ in HTTPResponse(status: 429, headers: ["retry-after": "600"]) }
        #expect(try await client(longWait).send(get).status == 429)
        #expect(longWait.requests.count == 1)
        var post = get
        post.httpMethod = "POST"
        let posting = StubHTTP { _, _ in HTTPResponse(status: 500) }
        _ = try await client(posting).send(post)
        #expect(posting.requests.count == 1)
    }
}
