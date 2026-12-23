import Foundation
import Testing
@testable import LyricsCore

@Suite struct LRCParserTests {
    @Test func linesAreSortedAndMetadataIgnored() {
        let lines = LRCParser.parse("[ar:Someone]\n[00:12.50]Second\r\n[00:01.5]First\n[00:20.00]\nno stamp")
        #expect(lines.map(\.text) == ["First", "Second", ""])
        #expect(lines.map(\.start) == [1.5, 12.5, 20])
    }

    @Test func repeatedStampsExpand() {
        let lines = LRCParser.parse("[00:10.00][01:10.00]Chorus")
        #expect(lines.map(\.start) == [10, 70])
        #expect(lines.allSatisfy { $0.text == "Chorus" })
    }

    @Test func positiveOffsetShowsLyricsSooner() {
        #expect(LRCParser.parse("[offset:+500]\n[00:10.00]Hi").first?.start == 9.5)
        #expect(LRCParser.parse("[offset:-500]\n[00:10.00]Hi").first?.start == 10.5)
    }

    @Test func wordStampsKeepSpacing() {
        let line = LRCParser.parse("[00:10.00]<00:10.00>Hello <00:10.50>big <00:11.00>world")[0]
        #expect(line.text == "Hello big world")
        #expect(line.words.map(\.start) == [10, 10.5, 11])
        #expect(line.words.map(\.text).joined() == "Hello big world")
        let spaced = LRCParser.parse("[00:10.00] <00:10.00> Hello <00:10.50> world")[0]
        #expect(spaced.text == "Hello world")
    }

    @Test func bracketedTextAndAngleBracketsSurvive() {
        #expect(LRCParser.parse("[00:01.00][Chorus] la").first?.text == "[Chorus] la")
        #expect(LRCParser.parse("[00:01.00]I <3 you").first?.text == "I <3 you")
    }

    @Test func stampFormats() {
        #expect(LRCParser.time("01:02") == 62)
        #expect(LRCParser.time("01:02.345") == 62.345)
        #expect(LRCParser.time("01:02:50") == 62.5)
        #expect(LRCParser.time("1:00:02.5") == 3602.5)
        #expect(LRCParser.time("ar:1") == nil)
        #expect(LRCParser.time("nan:inf") == nil)
        #expect(LRCParser.time("00:75") == nil)
    }
}

@Suite struct TrackMatcherTests {
    private func score(_ track: Track, _ title: String, artist: String = "Artist",
                       album: String = "Album", duration: Double? = 200) -> Double? {
        TrackMatcher.score(.init(title: title, artist: artist, album: album, duration: duration), for: track)
    }

    @Test func remasterAndFeaturedLabelsAreIgnored() {
        #expect(score(makeTrack("Song - 2011 Remaster"), "Song") != nil)
        #expect(score(makeTrack("Song (feat. Guest)"), "Song") != nil)
        #expect(score(makeTrack("Song (Original Mix)"), "Song") != nil)
        #expect(TrackMatcher.searchTitle("Song (feat. X) - 2011 Remaster") == "Song")
        #expect(TrackMatcher.searchTitle("Song - Live") == "Song - Live")
    }

    @Test func versionsMustAgree() {
        #expect(score(makeTrack("Song - Live"), "Song") == nil)
        #expect(score(makeTrack("Song"), "Song (Remix)") == nil)
        #expect(score(makeTrack("Song - Live"), "Song (Live)") != nil)
        #expect(score(makeTrack("Song - Live at Wembley"), "Song", album: "Live at Wembley") != nil)
        #expect(score(makeTrack("Song - Acoustic"), "Song (Live)") == nil)
        #expect(score(makeTrack("Song (Taylor's Version)"), "Song") == nil)
    }

    @Test func remixersMustAgree() {
        let track = makeTrack("Song - Skrillex Remix")
        #expect(score(track, "Song (Skrillex Remix)") != nil)
        #expect(score(track, "Song (Tiesto Remix)") == nil)
    }

    @Test func titleWordsAreNotVersions() {
        #expect(score(makeTrack("Live Forever"), "Live Forever") != nil)
        #expect(score(makeTrack("Ignition (Remix)"), "Ignition") == nil)
    }

    @Test func wrongSongArtistOrLengthIsRejected() {
        #expect(score(makeTrack(), "Another Thing Entirely") == nil)
        #expect(score(makeTrack(), "Song", artist: "Nobody Else") == nil)
        #expect(score(makeTrack(), "Song", duration: 240) == nil)
        #expect(score(makeTrack("???"), "!!!") == nil)
    }

    @Test func accentsAndScripts() {
        #expect(score(makeTrack("Déjà Vu", artists: ["Beyoncé"]), "Deja Vu", artist: "Beyonce") != nil)
        #expect(score(makeTrack("夜に駆ける", artists: ["YOASOBI"]), "夜に駆ける", artist: "YOASOBI") != nil)
    }

    @Test func joinedArtistCredits() {
        #expect(score(makeTrack(artists: ["Drake", "Future"]), "Song", artist: "Drake & Future") != nil)
    }

    @Test func closerLengthScoresHigher() throws {
        #expect(try #require(score(makeTrack(), "Song", duration: 200))
            > #require(score(makeTrack(), "Song", duration: 208)))
    }
}

@Suite struct LyricsSynchronizerTests {
    private let sync = LyricsSynchronizer(lines: [
        LyricLine(start: 5, text: "one two", words: [.init(start: 5, text: "one "), .init(start: 6, text: "two")]),
        LyricLine(start: 10, text: ""),
        LyricLine(start: 20, text: "three"),
    ])

    @Test func cursorFollowsPosition() {
        #expect(sync.cursor(at: 0) == LyricCursor())
        #expect(sync.cursor(at: 5) == LyricCursor(line: 0, word: 0))
        #expect(sync.cursor(at: 7) == LyricCursor(line: 0, word: 1))
        #expect(sync.cursor(at: 500) == LyricCursor(line: 2))
        #expect(sync.cursor(at: 1) == LyricCursor()) // Seeking backwards.
    }

    @Test func transitionsVisitEveryChangeOnce() {
        var position = 0.0
        var visited: [Double] = []
        while let next = sync.nextTransition(after: position) {
            visited.append(next)
            position = next
        }
        #expect(visited == [5, 6, 10, 20])
    }

    @Test func nextLineSkipsGaps() {
        #expect(sync.nextSungLine(after: LyricCursor())?.text == "one two")
        #expect(sync.nextSungLine(after: LyricCursor(line: 0))?.text == "three")
        #expect(sync.nextSungLine(after: LyricCursor(line: 2)) == nil)
    }

    @Test func emptyLyrics() {
        let empty = LyricsSynchronizer(lines: [])
        #expect(empty.cursor(at: 3) == LyricCursor())
        #expect(empty.nextTransition(after: 0) == nil)
        #expect(empty.nextSungLine(after: LyricCursor()) == nil)
    }
}

@Suite struct ProviderTests {
    private static let record = #"{"id":1,"trackName":"Song","artistName":"Artist","albumName":"Album","duration":200,"instrumental":false,"plainLyrics":"Hi","syncedLyrics":"[00:01.00] Hi"}"#

    @Test func lrclibUsesExactMatchFirst() async throws {
        let http = StubHTTP { request, _ in
            request.url!.path.hasSuffix("/get") ? .json(Self.record) : .json("[]")
        }
        let lyrics = try await LRCLIBProvider(http: http, userAgent: "Test/1").lyrics(for: makeTrack("A+B & C"))
        #expect(lyrics == nil) // The server's answer is still verified against the track.
        let url = try #require(http.requests.first?.url?.absoluteString)
        #expect(url.contains("track_name=A%2BB%20%26%20C"))
        #expect(url.contains("duration=200"))
        #expect(http.requests.first?.value(forHTTPHeaderField: "User-Agent") == "Test/1")
    }

    @Test func lrclibFallsBackToSearch() async throws {
        let http = StubHTTP { request, _ in
            request.url!.path.hasSuffix("/get")
                ? .json(#"{"code":404,"name":"TrackNotFound","message":"x"}"#, status: 404)
                : .json("[\(Self.record)]")
        }
        let lyrics = try await LRCLIBProvider(http: http, userAgent: "T").lyrics(for: makeTrack())
        #expect(lyrics?.lines == [LyricLine(start: 1, text: "Hi")])
        #expect(http.requests.count == 2)
    }

    @Test func lrclibDowngradesTimingFromAnotherEdit() async throws {
        let http = StubHTTP { request, _ in
            request.url!.path.hasSuffix("/get") ? .json("{}", status: 404) : .json("[\(Self.record)]")
        }
        let lyrics = try await LRCLIBProvider(http: http, userAgent: "T").lyrics(for: makeTrack(duration: 208))
        #expect(lyrics?.body == .plain("Hi"))
    }

    @Test func lrclibServerErrorIsNotAMiss() async {
        let http = StubHTTP { _, _ in .json("", status: 503) }
        await #expect(throws: LyricsProviderError.server(provider: "LRCLIB", status: 503)) {
            try await LRCLIBProvider(http: http, userAgent: "T").lyrics(for: makeTrack())
        }
    }

    private static func match(rich: Int, subtitles: Int) -> String {
        #"{"message":{"header":{"status_code":200},"body":{"track":{"commontrack_id":7,"track_name":"Song","artist_name":"Artist","album_name":"Album","track_length":200,"instrumental":0,"has_richsync":\#(rich),"has_subtitles":\#(subtitles)}}}}"#
    }

    @Test func musixmatchWordTiming() async throws {
        let http = StubHTTP { request, _ in
            request.url!.path.hasSuffix("matcher.track.get") ? .json(Self.match(rich: 1, subtitles: 1))
                : .json(#"{"message":{"header":{"status_code":200},"body":{"richsync":{"richsync_body":"[{\"ts\":1.5,\"te\":3,\"l\":[{\"c\":\"Hi\",\"o\":0},{\"c\":\" \",\"o\":0.4},{\"c\":\"you\",\"o\":0.5}],\"x\":\"Hi you\"}]","richsync_length":200,"lyrics_copyright":"(c)"}}}}"#)
        }
        let lyrics = try #require(try await MusixmatchProvider(http: http, apiKey: "k").lyrics(for: makeTrack()))
        #expect(lyrics.quality == .word)
        #expect(lyrics.lines[0].text == "Hi you")
        #expect(lyrics.lines[0].words == [.init(start: 1.5, text: "Hi "), .init(start: 2, text: "you")])
        #expect(lyrics.copyright == "(c)")
    }

    @Test func musixmatchFallsBackWhenPlanLacksWordTiming() async throws {
        let http = StubHTTP { request, _ in
            let path = request.url!.path
            if path.hasSuffix("matcher.track.get") { return .json(Self.match(rich: 1, subtitles: 1)) }
            if path.hasSuffix("richsync.get") { return .json(#"{"message":{"header":{"status_code":403},"body":[]}}"#) }
            return .json(#"{"message":{"header":{"status_code":200},"body":{"subtitle":{"subtitle_body":"[00:01.00] Hi","subtitle_length":200}}}}"#)
        }
        let lyrics = try await MusixmatchProvider(http: http, apiKey: "k").lyrics(for: makeTrack())
        #expect(lyrics?.quality == .line)
    }

    @Test func musixmatchBadKey() async {
        let http = StubHTTP { _, _ in .json(#"{"message":{"header":{"status_code":401},"body":[]}}"#) }
        await #expect(throws: LyricsProviderError.rejectedCredentials(provider: "Musixmatch")) {
            try await MusixmatchProvider(http: http, apiKey: "k").lyrics(for: makeTrack())
        }
    }
}

private struct FakeProvider: LyricsProvider {
    var id: String
    var allowsPersistentCache = true
    var counter = Counter()
    var result: @Sendable () throws -> Lyrics?

    func lyrics(for track: Track) async throws -> Lyrics? {
        counter.increment()
        try await Task.sleep(for: .milliseconds(20))
        return try result()
    }
}

private final class Counter: @unchecked Sendable {
    private let lock = NSLock()
    private var count = 0
    var value: Int { lock.withLock { count } }
    func increment() { lock.withLock { count += 1 } }
}

@Suite struct LyricsManagerTests {
    private static func lyrics(_ quality: LyricsQuality, _ id: String) -> Lyrics {
        switch quality {
        case .plain: Lyrics(body: .plain("x"), providerID: id)
        case .instrumental: Lyrics(body: .instrumental, providerID: id)
        case .line: Lyrics(body: .synced([.init(start: 1, text: "x")]), providerID: id)
        case .word: Lyrics(body: .synced([.init(start: 1, text: "x", words: [.init(start: 1, text: "x")])]), providerID: id)
        }
    }

    @Test func prefersWordTimingAcrossProviders() async throws {
        let line = FakeProvider(id: "a") { Self.lyrics(.line, "a") }
        let word = FakeProvider(id: "b") { Self.lyrics(.word, "b") }
        let cache = CacheManager(directory: temporaryDirectory())
        let manager = LyricsManager(cache: cache, providers: [line, word])
        #expect(try await manager.lyrics(for: makeTrack())?.providerID == "b")
        await manager.configure(providers: [line, word], prefersWordTiming: false)
        #expect(try await manager.lyrics(for: makeTrack())?.providerID == "a")
        #expect(word.counter.value == 1)
    }

    @Test func concurrentCallsShareOneLookupAndThenHitTheCache() async throws {
        let provider = FakeProvider(id: "a") { Self.lyrics(.line, "a") }
        let cache = CacheManager(directory: temporaryDirectory())
        let manager = LyricsManager(cache: cache, providers: [provider])
        async let one = manager.lyrics(for: makeTrack())
        async let two = manager.lyrics(for: makeTrack())
        #expect(try await one == two)
        // A new manager proves the result came from disk.
        _ = try await LyricsManager(cache: cache, providers: [provider]).lyrics(for: makeTrack())
        #expect(provider.counter.value == 1)
        _ = try await manager.lyrics(for: makeTrack(), ignoringCache: true)
        #expect(provider.counter.value == 2)
    }

    @Test func missesAreCachedButFailuresAreNot() async throws {
        let cache = CacheManager(directory: temporaryDirectory())
        let miss = FakeProvider(id: "a") { nil }
        let manager = LyricsManager(cache: cache, providers: [miss])
        for _ in 0..<2 { #expect(try await manager.lyrics(for: makeTrack()) == nil) }
        #expect(miss.counter.value == 1)

        let broken = FakeProvider(id: "b") { throw URLError(.timedOut) }
        await manager.configure(providers: [broken], prefersWordTiming: true)
        for _ in 0..<2 {
            await #expect(throws: URLError.self) { try await manager.lyrics(for: makeTrack()) }
        }
        #expect(broken.counter.value == 2)
    }

    @Test func anotherProviderCoversAFailure() async throws {
        let broken = FakeProvider(id: "b") { throw URLError(.timedOut) }
        let good = FakeProvider(id: "a") { Self.lyrics(.line, "a") }
        let manager = LyricsManager(cache: CacheManager(directory: temporaryDirectory()), providers: [broken, good])
        #expect(try await manager.lyrics(for: makeTrack())?.providerID == "a")
    }

    @Test func restrictedLyricsNeverReachDisk() async throws {
        let cache = CacheManager(directory: temporaryDirectory())
        let provider = FakeProvider(id: "m", allowsPersistentCache: false) { Self.lyrics(.word, "m") }
        let manager = LyricsManager(cache: cache, providers: [provider])
        for _ in 0..<2 { _ = try await manager.lyrics(for: makeTrack()) }
        #expect(provider.counter.value == 1)
        #expect(await cache.usage().files == 0)
    }

    @Test func cacheTrimsOldestAndExpiresMisses() async throws {
        let clock = Clock()
        let cache = CacheManager(directory: temporaryDirectory(), maximumBytes: 2_500, missLifetime: 100,
                                 now: { clock.now })
        let big = Lyrics(body: .plain(String(repeating: "x", count: 1000)), providerID: "a")
        for key in ["1", "2", "3"] {
            await cache.store(big, for: key)
            clock.advance(10)
        }
        #expect(await cache.entry(for: "1") == nil)
        #expect(await cache.entry(for: "3")?.lyrics == big)
        await cache.store(nil, for: "miss")
        #expect(await cache.entry(for: "miss") != nil)
        clock.advance(200)
        #expect(await cache.entry(for: "miss") == nil)
        try await cache.clear()
        #expect(await cache.usage() == .init(files: 0, bytes: 0))
    }
}

final class Clock: @unchecked Sendable {
    private let lock = NSLock()
    private var date = Date(timeIntervalSince1970: 1_000_000)
    var now: Date { lock.withLock { date } }
    func advance(_ seconds: TimeInterval) { lock.withLock { date += seconds } }
}
