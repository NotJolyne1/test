import OSLog

enum AppLog {
    static let subsystem = "LyricLane"
    static let app = Logger(subsystem: subsystem, category: "app")

    /// This launch's log, for the in-app diagnostics screen.
    static func export() async throws -> String {
        let store = try OSLogStore(scope: .currentProcessIdentifier)
        return try store.getEntries(matching: NSPredicate(format: "subsystem == %@", subsystem))
            .compactMap { $0 as? OSLogEntryLog }
            .suffix(500)
            .map { "\($0.date.formatted(date: .omitted, time: .standard)) [\($0.category)] \($0.composedMessage)" }
            .joined(separator: "\n")
    }
}
