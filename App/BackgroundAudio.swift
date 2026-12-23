import AVFAudio

/// Keeps the app running while Spotify plays, by looping silence that mixes with other audio.
///
/// This uses the documented `audio` background mode for something App Review would reject. It is
/// acceptable only because the app is privately installed. Turn it off with "Keep Following When
/// Locked" and iOS suspends the app about 30 seconds after it leaves the screen.
@MainActor
final class BackgroundAudio {
    private var player: AVAudioPlayer?
    private var observers: [NSObjectProtocol] = []
    private(set) var isWanted = false

    var isRunning: Bool { player?.isPlaying == true }

    func setWanted(_ wanted: Bool) {
        isWanted = wanted
        if !wanted {
            guard player != nil else { return }
            player?.stop()
            player = nil
            // Mixable audio never paused anyone, so there is nobody to notify.
            try? AVAudioSession.sharedInstance().setActive(false)
            AppLog.app.info("Background audio stopped")
        } else if !isRunning {
            start()
        }
    }

    private func start() {
        observeSystem()
        do {
            let audio = AVAudioSession.sharedInstance()
            // Without mixWithOthers this would stop Spotify.
            try audio.setCategory(.playback, options: .mixWithOthers)
            try audio.setActive(true)
            let player = try self.player ?? AVAudioPlayer(data: Self.silence)
            player.numberOfLoops = -1
            self.player = player
            guard player.play() else { throw CocoaError(.featureUnsupported) }
            AppLog.app.info("Background audio started")
        } catch {
            // The next poll tries again for as long as the app is still running.
            AppLog.app.error("Background audio unavailable: \(error.localizedDescription, privacy: .public)")
        }
    }

    private func observeSystem() {
        guard observers.isEmpty else { return }
        let center = NotificationCenter.default
        // Phone calls and Siri stop the loop.
        observers.append(center.addObserver(
            forName: AVAudioSession.interruptionNotification, object: nil, queue: .main) { [weak self] note in
                let type = note.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt
                guard type == AVAudioSession.InterruptionType.ended.rawValue else { return }
                MainActor.assumeIsolated { self?.restart(rebuilding: false) }
            })
        observers.append(center.addObserver(
            forName: AVAudioSession.mediaServicesWereResetNotification, object: nil, queue: .main) { [weak self] _ in
                MainActor.assumeIsolated { self?.restart(rebuilding: true) }
            })
    }

    private func restart(rebuilding: Bool) {
        if rebuilding { player = nil }
        if isWanted, !isRunning { start() }
    }

    /// Ten seconds of 8 kHz, 16-bit mono silence as a WAV file.
    static let silence: Data = {
        let rate: UInt32 = 8_000, bytes = rate * 2 * 10
        var data = Data()
        func append<T: FixedWidthInteger>(_ value: T) {
            withUnsafeBytes(of: value.littleEndian) { data.append(contentsOf: $0) }
        }
        data.append(contentsOf: "RIFF".utf8); append(36 + bytes)
        data.append(contentsOf: "WAVEfmt ".utf8); append(UInt32(16))
        append(UInt16(1)); append(UInt16(1)) // PCM, one channel.
        append(rate); append(rate * 2); append(UInt16(2)); append(UInt16(16))
        data.append(contentsOf: "data".utf8); append(bytes)
        data.append(Data(count: Int(bytes)))
        return data
    }()
}
