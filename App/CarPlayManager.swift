import AVFAudio
import Observation

/// Reports whether audio is routed to CarPlay. This works for any app without an entitlement and
/// never activates an audio session, which would interrupt Spotify.
///
/// The app has no CarPlay scene on purpose: see docs/PLATFORM-LIMITS.md. What appears in the car
/// is the Live Activity, which iOS places on the CarPlay Dashboard.
@MainActor @Observable
final class CarPlayManager {
    private(set) var isConnected = false
    @ObservationIgnored private var observation: Task<Void, Never>?

    func start() {
        update()
        guard observation == nil else { return }
        observation = Task { [weak self] in
            for await _ in NotificationCenter.default
                .notifications(named: AVAudioSession.routeChangeNotification).map({ _ in () }) {
                self?.update()
            }
        }
    }

    func update() {
        let connected = AVAudioSession.sharedInstance().currentRoute.outputs
            .contains { $0.portType == .carAudio }
        if connected != isConnected {
            isConnected = connected
            AppLog.app.info("CarPlay \(connected ? "connected" : "disconnected", privacy: .public)")
        }
    }
}
