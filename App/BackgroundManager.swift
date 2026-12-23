import BackgroundTasks
import UIKit

/// Follows playback after the app leaves the foreground. While `BackgroundAudio` runs, iOS reports
/// unlimited time and the window stays open. Otherwise it lasts about 30 seconds.
@MainActor
final class BackgroundManager {
    static let refreshIdentifier = "com.lyriclane.app.refresh"

    private var taskID = UIBackgroundTaskIdentifier.invalid
    private var countdown: Task<Void, Never>?

    /// Keeps the app running until shortly before iOS would suspend it, then calls `onEnding`.
    func beginWindow(onEnding: @escaping @MainActor () async -> Void) {
        endWindow()
        taskID = UIApplication.shared.beginBackgroundTask(withName: "Follow playback") { [weak self] in
            MainActor.assumeIsolated { self?.endWindow() }
        }
        guard taskID != .invalid else { return }
        countdown = Task { [weak self] in
            // The remaining time is meaningless until the app is really in the background.
            while UIApplication.shared.applicationState != .background
                    || UIApplication.shared.backgroundTimeRemaining > 6 {
                do { try await Task.sleep(for: .seconds(1)) } catch { return }
            }
            await onEnding()
            if !Task.isCancelled { self?.endWindow() }
        }
    }

    func endWindow() {
        countdown?.cancel()
        countdown = nil
        guard taskID != .invalid else { return }
        UIApplication.shared.endBackgroundTask(taskID)
        taskID = .invalid
    }

    func scheduleRefresh() {
        let request = BGAppRefreshTaskRequest(identifier: Self.refreshIdentifier)
        request.earliestBeginDate = Date(timeIntervalSinceNow: 15 * 60)
        do {
            try BGTaskScheduler.shared.submit(request)
        } catch {
            AppLog.app.info("Background refresh unavailable: \(error.localizedDescription, privacy: .public)")
        }
    }
}
