import ActivityKit
import Foundation

/// Keeps one Live Activity in step with playback. iOS shows it on the Lock Screen, in the Dynamic
/// Island and, from iOS 26, on the CarPlay Dashboard.
@MainActor
final class LiveActivityManager {
    typealias State = NowPlayingAttributes.ContentState

    private var activity: Activity<NowPlayingAttributes>?
    private var lastState: State?
    private var wasDismissed = false
    private var watcher: Task<Void, Never>?

    init() {
        // Adopt an activity left by a previous launch rather than showing two.
        let existing = Activity<NowPlayingAttributes>.activities
        if let first = existing.first { adopt(first) }
        for extra in existing.dropFirst() { Task { await extra.end(nil, dismissalPolicy: .immediate) } }
    }

    var isAllowed: Bool { ActivityAuthorizationInfo().areActivitiesEnabled }

    /// Forget that the user swiped the activity away, because they asked for it again.
    func allowRestart() { wasDismissed = false }

    func show(_ state: State) async {
        // Times shift a little with each measurement. Skip updates nobody could see.
        if activity != nil, let lastState, lastState.looksLike(state) { return }
        // Marks the content stale once the song should be over, in case the app was suspended.
        let stale = state.pausedProgress == nil ? state.endsAt.addingTimeInterval(5) : nil
        let content = ActivityKit.ActivityContent(state: state, staleDate: stale)
        if let activity {
            await activity.update(content)
            lastState = state
        } else if !wasDismissed, isAllowed {
            do {
                adopt(try Activity.request(attributes: NowPlayingAttributes(), content: content))
                lastState = state
            } catch {
                // Expected in the background, where only an intent may start an activity.
                AppLog.app.info("Live Activity not started: \(error.localizedDescription, privacy: .public)")
            }
        }
    }

    func end() async {
        guard let activity else { return }
        watcher?.cancel()
        self.activity = nil
        lastState = nil
        await activity.end(nil, dismissalPolicy: .immediate)
    }

    private func adopt(_ activity: Activity<NowPlayingAttributes>) {
        self.activity = activity
        watcher?.cancel()
        watcher = Task { [weak self] in
            for await state in activity.activityStateUpdates where state == .ended || state == .dismissed {
                // iOS ends activities after eight hours. A new one starts on the next update.
                self?.activity = nil
                self?.lastState = nil
                self?.wasDismissed = state == .dismissed
                return
            }
        }
    }
}

extension NowPlayingAttributes.ContentState {
    func looksLike(_ other: Self) -> Bool {
        title == other.title && artist == other.artist
            && showsLyricsInCar == other.showsLyricsInCar
            && currentLine == other.currentLine && nextLine == other.nextLine
            && (pausedProgress == nil) == (other.pausedProgress == nil)
            && abs((pausedProgress ?? 0) - (other.pausedProgress ?? 0)) < 0.005
            && (pausedProgress != nil || abs(startedAt.timeIntervalSince(other.startedAt)) < 1)
    }
}
