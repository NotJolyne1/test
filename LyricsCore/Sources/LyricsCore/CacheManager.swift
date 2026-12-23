import Foundation

/// Lyrics on disk, one JSON file per track, trimmed oldest-used first.
public actor CacheManager {
    public struct Entry: Codable, Sendable {
        var key: String
        /// Nil records that providers had nothing, so they are not asked on every play.
        public var lyrics: Lyrics?
        var savedAt: Date
    }

    public struct Usage: Equatable, Sendable {
        public var files: Int
        public var bytes: Int
    }

    private let directory: URL
    private let maximumBytes: Int
    private let missLifetime: TimeInterval
    private let now: @Sendable () -> Date

    public init(directory: URL, maximumBytes: Int = 20_000_000,
                missLifetime: TimeInterval = 3 * 86_400,
                now: @escaping @Sendable () -> Date = { Date() }) {
        self.directory = directory
        self.maximumBytes = maximumBytes
        self.missLifetime = missLifetime
        self.now = now
    }

    public func entry(for key: String) -> Entry? {
        let url = file(for: key)
        guard let data = try? Data(contentsOf: url) else { return nil }
        guard let entry = try? JSONDecoder().decode(Entry.self, from: data), entry.key == key,
              entry.lyrics != nil || now().timeIntervalSince(entry.savedAt) < missLifetime else {
            try? FileManager.default.removeItem(at: url)
            return nil
        }
        try? FileManager.default.setAttributes([.modificationDate: now()], ofItemAtPath: url.path)
        return entry
    }

    public func store(_ lyrics: Lyrics?, for key: String) {
        do {
            try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
            let data = try JSONEncoder().encode(Entry(key: key, lyrics: lyrics, savedAt: now()))
            try data.write(to: file(for: key), options: .atomic)
            trim()
        } catch {
            // Losing a cache write costs one extra request later, nothing more.
            CoreLog.error("Cache write failed: \(error.localizedDescription)")
        }
    }

    public func remove(_ key: String) {
        try? FileManager.default.removeItem(at: file(for: key))
    }

    public func clear() throws {
        guard FileManager.default.fileExists(atPath: directory.path) else { return }
        try FileManager.default.removeItem(at: directory)
    }

    public func usage() -> Usage {
        let all = files()
        return Usage(files: all.count, bytes: all.reduce(0) { $0 + $1.size })
    }

    private func files() -> [(url: URL, size: Int, used: Date)] {
        let names = (try? FileManager.default.contentsOfDirectory(atPath: directory.path)) ?? []
        return names.filter { $0.hasSuffix(".json") }.compactMap { name in
            let url = directory.appendingPathComponent(name)
            guard let info = try? FileManager.default.attributesOfItem(atPath: url.path) else { return nil }
            return (url, (info[.size] as? NSNumber)?.intValue ?? 0,
                    info[.modificationDate] as? Date ?? .distantPast)
        }
    }

    private func trim() {
        let all = files()
        var total = all.reduce(0) { $0 + $1.size }
        guard total > maximumBytes else { return }
        for item in all.sorted(by: { $0.used < $1.used }) where total > maximumBytes {
            try? FileManager.default.removeItem(at: item.url)
            total -= item.size
        }
    }

    /// FNV-1a keeps names filesystem-safe. `Entry.key` guards against collisions.
    private func file(for key: String) -> URL {
        let hash = key.utf8.reduce(UInt64(0xcbf2_9ce4_8422_2325)) { ($0 ^ UInt64($1)) &* 0x100_0000_01b3 }
        return directory.appendingPathComponent(String(hash, radix: 16) + ".json")
    }
}
