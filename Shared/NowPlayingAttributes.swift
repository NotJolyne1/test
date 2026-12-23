import ActivityKit
import Foundation

struct NowPlayingAttributes: ActivityAttributes {
    struct ContentState: Codable, Hashable {
        var title: String
        var artist: String
        /// While playing, the system animates progress between these dates without waking the app.
        var startedAt: Date
        var endsAt: Date
        /// Set while paused, 0...1.
        var pausedProgress: Double?
        /// iPhone presentations only. Never read these in the `.small` family, which CarPlay shows:
        /// Apple's CarPlay guide forbids song lyrics on the CarPlay screen.
        var currentLine: String?
        var nextLine: String?
    }
}
