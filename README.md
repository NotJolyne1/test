# LyricLane

An iPhone app that detects what Spotify is playing, finds synced lyrics and follows the song without any input. In the car, the current lyric line, song and progress appear on the CarPlay Dashboard as a Live Activity.

**This build is for private use on your own phone.** It shows lyrics in CarPlay and plays silence to stay awake, which Apple would reject in a published app. [docs/PLATFORM-LIMITS.md](docs/PLATFORM-LIMITS.md) has the details.

## Before you use it

- **Lyrics in the car are for passengers.** Reading while driving is dangerous. **Settings > Lyrics on CarPlay** turns them off.
- **Private use does not change Spotify's rules.** Its [compliance page](https://developer.spotify.com/compliance-tips) lists syncing its recordings with lyrics as something that breaks its policy, so it could disable your Client ID.
- **It appears on the Dashboard, not as a full-screen CarPlay app.** There is no LyricLane icon in the car.

## What you need

- An iPhone on iOS 26 or later for CarPlay. The app itself runs on iOS 18.
- A Mac with Xcode 26 or later. Without one, see [Install without a Mac](#install-without-a-mac).
- An Apple ID. With a free one the app stops opening after 7 days and must be installed again. A paid developer account ($99 a year) extends that to a year.
- Spotify Premium on the account that owns the Spotify developer app.

## 1. Create a Spotify app

1. Open the [Spotify dashboard](https://developer.spotify.com/dashboard) and choose **Create app**.
2. Add this redirect URI exactly: `lyriclane://spotify-callback`
3. Select **Web API**, then save.
4. If someone else will sign in, add their Spotify email under **User Management**. Development Mode allows five users.
5. Copy the **Client ID**. The app never needs the client secret.

## 2. Build and install

1. Open `LyricLane.xcodeproj`.
2. For both the **LyricLane** and **LyricLaneWidgets** targets, open **Signing & Capabilities** and choose your team.
3. Change the bundle identifiers to your own. The widget's must start with the app's, for example `com.you.lyrics` and `com.you.lyrics.widgets`.
4. Connect the iPhone, select it and press Run. Turn on Developer Mode on the phone if asked.
5. In the app, paste your Client ID and tap **Connect Spotify**.

No entitlements are needed, so there is no entitlements file.

### Install without a Mac

This uses [Sideloadly](https://sideloadly.io), a third-party tool that signs the app with your Apple ID. Consider using a separate Apple ID for it. This route has not been tested with this app.

1. On GitHub, open this repository's **Actions** tab, then the newest run whose **package** job passed. Sign in, download **LyricLane-unsigned** under **Artifacts** and unzip it to get `LyricLane-unsigned.ipa`.
2. Install iTunes and iCloud from Apple's website, not the Microsoft Store versions. Then install Sideloadly.
3. Connect the iPhone by USB and tap **Trust** on it.
4. Drag the `.ipa` into Sideloadly, enter your Apple ID and press **Start**. **Do not use the option to remove app extensions or PlugIns.** The CarPlay card is an extension.
5. On the iPhone, turn on **Settings > Privacy & Security > Developer Mode** and restart. Then trust your Apple ID under **Settings > General > VPN & Device Management**.
6. Open LyricLane, paste your Client ID and tap **Connect Spotify**.

**Automatic renewal.** A free Apple ID's signature lasts 7 days. Sideloadly's background helper can renew it before then, so you don't have to reinstall:

1. While the iPhone is on USB, turn on Wi-Fi sync for it in iTunes.
2. Turn on automatic refresh in Sideloadly and let it start with Windows.
3. Have the PC on and the iPhone on the same Wi-Fi at some point every few days.

If a renewal is missed, the app stops opening until you repeat steps 3 and 4. Your settings stay if you use the same Apple ID and do not delete the app first.

## 3. Lyrics sources

| Source | Setup | Timing |
|---|---|---|
| [LRCLIB](https://lrclib.net) | None, on by default | Usually by line |
| [Musixmatch](https://developer.musixmatch.com) | Paste your own API key in Settings | By line or word, if your plan includes it |

LRCLIB lyrics are contributed by its community, and it does not state that songwriters licensed them. Musixmatch is the licensed option. Its lyrics are kept in memory only, never saved to disk. Check your Musixmatch agreement for display and tracking duties before relying on it.

To add a source, conform to `LyricsProvider` and list it in `SettingsManager.makeProviders`.

## 4. Set up the car

1. In **Shortcuts > Automation**, create one for **CarPlay > Connects**, set to **Run Immediately**.
2. Add LyricLane's **Sync Now Playing** action.

When CarPlay connects, the current song should go onto the Dashboard and keep following with the phone locked. iOS may refuse to start background audio this way. If the card stops after about 30 seconds, open LyricLane once at the start of the drive while music plays, then lock the phone.

It stops ten minutes after the music does. Swiping the app away in the app switcher also stops it.

## 5. Test CarPlay

**Simulator:** run the app, then choose **I/O > External Displays > CarPlay**. Spotify is not available there, so sign in and play on another device. The app follows your whole account.

**In the car:**

1. Connect CarPlay and open its Dashboard, the split-screen view.
2. Play a song in Spotify, open LyricLane, then lock the phone. The card shows the current line, song and progress.
3. Skip, pause and seek. The card should follow within about 4 seconds.
4. Let a song end with the phone locked. The next song's lyrics should start on their own.
5. If the card says "Song may have changed", iOS suspended the app. Open it once to continue.

If lyrics run early or late, adjust **Settings > Offset**. **Settings > Diagnostics** shows the log.

## Automated tests

- `swift test --package-path LyricsCore` covers parsing, matching, sync, sign-in, retry and caching. It runs on macOS and Linux.
- Pressing Command-U in Xcode also drives the whole app on a simulator with scripted Spotify and lyrics responses.
- GitHub Actions runs both on every push.

## Code map

| Part | Files |
|---|---|
| Spotify | `SpotifyAuthorization`, `SpotifyManager` (core), `SpotifyAuthentication` (sign-in page) |
| Playback tracking | `PlaybackMonitor` |
| Lyrics | `LyricsProvider`, `LRCLIBProvider`, `MusixmatchProvider`, `LyricsManager`, `TrackMatcher`, `LRCParser`, `CacheManager` |
| Sync | `LyricsSynchronizer` |
| Coordination | `NowPlayingSession` |
| CarPlay | `CarPlayManager` (connection status), `LiveActivityManager`, `Widget/` |
| Background | `BackgroundAudio`, `BackgroundManager`, `Shared/SyncIntent` |

`LyricsCore/` has no Apple UI code. `App/`, `Shared/` and `Widget/` are the iOS layer.
