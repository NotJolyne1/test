import Foundation

/// Finds the best lyrics for a track across providers, with caching.
public actor LyricsManager {
    private let cache: CacheManager
    private var providers: [any LyricsProvider]
    private var prefersWordTiming: Bool
    /// Holds results that may not be written to disk.
    private var memory: [(key: String, lyrics: Lyrics)] = []
    private var inFlight: [String: Task<Lyrics?, Error>] = [:]
    /// Rises on reconfiguration so older lookups cannot write stale results.
    private var generation = 0

    public init(cache: CacheManager, providers: [any LyricsProvider] = [], prefersWordTiming: Bool = true) {
        self.cache = cache
        self.providers = providers
        self.prefersWordTiming = prefersWordTiming
    }

    public func configure(providers: [any LyricsProvider], prefersWordTiming: Bool) {
        self.providers = providers
        self.prefersWordTiming = prefersWordTiming
        forgetInMemory()
    }

    /// Nil means every provider answered and none has lyrics.
    public func lyrics(for track: Track, ignoringCache: Bool = false) async throws -> Lyrics? {
        // Provider choice is part of the key: a miss from one set says nothing about another.
        let key = track.key + "#" + providers.map(\.id).joined(separator: ",") + (prefersWordTiming ? "#w" : "")
        if ignoringCache {
            inFlight.removeValue(forKey: key)?.cancel()
            memory.removeAll { $0.key == key }
            await cache.remove(key)
        } else {
            if let hit = memory.first(where: { $0.key == key }) { return hit.lyrics }
            if let running = inFlight[key] { return try await running.value }
            if let entry = await cache.entry(for: key) { return entry.lyrics }
            // The cache read suspended, so another caller may have started meanwhile.
            if let running = inFlight[key] { return try await running.value }
        }

        let started = generation
        let sources = providers, wantsWords = prefersWordTiming
        let task = Task { try await Self.search(track, providers: sources, prefersWordTiming: wantsWords) }
            as Task<Lyrics?, Error>
        inFlight[key] = task
        defer { if inFlight[key] == task { inFlight[key] = nil } }
        let result = try await task.value

        guard started == generation else { return result }
        if let result, sources.first(where: { $0.id == result.providerID })?.allowsPersistentCache != true {
            memory.append((key, result))
            if memory.count > 30 { memory.removeFirst() }
        } else {
            await cache.store(result, for: key)
        }
        return result
    }

    public func clearCache() async throws {
        forgetInMemory()
        try await cache.clear()
    }

    private func forgetInMemory() {
        generation += 1
        memory = []
        inFlight.values.forEach { $0.cancel() }
        inFlight = [:]
    }

    private static func search(_ track: Track, providers: [any LyricsProvider],
                               prefersWordTiming: Bool) async throws -> Lyrics? {
        var best: Lyrics?
        var failure: Error?
        for provider in providers {
            do {
                guard let found = try await provider.lyrics(for: track) else { continue }
                if best.map({ $0.quality < found.quality }) ?? true { best = found }
                if found.quality >= (prefersWordTiming ? .word : .line) { break }
            } catch {
                try Task.checkCancellation()
                CoreLog.error("\(provider.id) failed: \(error.localizedDescription)")
                failure = failure ?? error
            }
        }
        // Timed lyrics are worth keeping despite another provider's failure. Otherwise
        // report the failure, so a weaker answer is not cached as final.
        if let best, best.quality >= .instrumental || failure == nil { return best }
        if let failure { throw failure }
        return nil
    }
}
