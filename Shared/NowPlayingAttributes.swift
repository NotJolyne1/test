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
        var currentLine: String?
        var nextLine: String?
        /// Lets the `.small` layout, which CarPlay uses, show the current line. Apple's CarPlay guide
        /// forbids lyrics there, so turn this off before distributing the app.
        var showsLyricsInCar = false
    }
}
