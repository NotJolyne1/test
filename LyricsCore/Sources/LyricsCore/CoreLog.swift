import Foundation
#if canImport(os)
import os
#endif

/// Never pass URLs with query strings here: Musixmatch puts its key in the query.
enum CoreLog {
    static func info(_ message: String) {
        #if canImport(os)
        Logger(subsystem: "LyricLane", category: "core").info("\(message, privacy: .public)")
        #endif
    }

    static func error(_ message: String) {
        #if canImport(os)
        Logger(subsystem: "LyricLane", category: "core").error("\(message, privacy: .public)")
        #endif
    }
}
