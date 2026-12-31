<p align="center"><img src="docs/icon.png" width="128" alt="Two Above icon"></p>

<h1 align="center">Two Above™</h1>
<p align="center"><b>The weather in °F and °C at once.</b><br>
A free, open-source weather app for Mac, iPhone, iPad and Android, with widgets on each, and on the web.<br>
Made by <a href="https://bradcowdrey.com">Bradley Cowdrey · bradcowdrey.com</a></p>

<p align="center">
  <a href="https://apps.apple.com/app/id6826694344?platform=mac"><b>Mac App Store</b></a> ·
  <a href="https://github.com/bradleycowdrey/two-degrees/releases/latest/download/TwoDegrees.dmg">Mac DMG</a> ·
  <a href="https://github.com/bradleycowdrey/two-degrees/releases/latest/download/TwoDegrees.apk"><b>Android APK</b></a> ·
  Google Play (closed test, coming soon) ·
  <a href="https://apps.apple.com/app/id6826694344"><b>iPhone and iPad (App Store)</b></a> ·
  <a href="https://bradcowdrey.com/two-above">Try it in your browser</a> ·
  <a href="#widgets">Widgets</a> ·
  <a href="CHANGELOG.md">What's new</a> ·
  <a href="https://github.com/bradleycowdrey/two-degrees/issues">Report an issue</a>
</p>

<p align="center">
  <img src="docs/screenshot-mac.png" width="380" alt="Two Above on the Mac: the menu bar panel with Share, Add and Edit cities, °F | °C, Refresh and More in its header, the city chips, New York at 41°F with 5°C beside it on a clear sky, a Highlights card, and the next 24 hours.">
  <a href="https://bradcowdrey.com/two-above"><img src="docs/screenshot-app.png" width="300" alt="Two Above in the browser: New York with the temperature in °F and °C side by side on the city's sky, the next 2 and 24 hours, a 10-day forecast and twelve detail tiles. Click to try it in your browser."></a><br>
  <sub>Left: the Mac app's menu bar panel. Right: the web app; click it to try it live at <a href="https://bradcowdrey.com/two-above">bradcowdrey.com/two-above</a> (also on <a href="https://bradleycowdrey.github.io/two-degrees/">GitHub Pages</a>).</sub>
</p>

---

Two Above shows every temperature twice, °F and °C side by side, so nobody has to do the math.
Pick which unit is large; the other always sits right next to it.

## What's new

- **2.4.6**: the icon is now the family's C with two clouds at sunset.
- **2.4.5**: the icon now carries the family's C, behind the two peaks above the clouds.
- **2.4.4**: a new icon, two peaks above the clouds, on every platform and inside the apps.
- **2.4.3**: on the Mac, Finder, Spotlight, the Dock and the installer window say Two Above too.
- **2.4.2**: the Two Above™ name carries its trademark sign beside the logo.
- **2.4.1**: the rain map opens from bradcowdrey.com, ready for the GitHub rename.
- **2.4.0**: Two Degrees is now Two Above. Highlights, a short card with what's worth knowing in the next five days, and one switch on the hourly
  card for Temperature, Rain or Wind across the hours and the 10 days. Two columns on wide windows (web).
- **2.3.8**: the updated Terms of Use and Privacy (December 1, 2026), asked once more.
- **2.3.7**: new App Store pictures, and Android forecasts that read back exactly as saved on freezing days.
- **2.3.6**: a new icon, widgets' "Now" matching the app, Today's icon showing the sky now, readings that never wrap away
  from their unit. The Android APK is now signed with the Google Play upload key: a copy installed before
  26 November 2026 must be uninstalled first, as Android won't update over a different key.
- **2.3.5**: Two Above for Mac is on the Mac App Store, and the iPhone app links to it.
- **2.3.4**: Android widgets like the iPhone's, and iPhone and iPad through TestFlight.
- **2.3.3**: the app's name back in the Mac header, beside the icon.
- **2.3.2**: Add and Edit cities from the Mac header, beside Share and °F | °C.
- **2.3.1**: a smaller Mac panel. The 10-day forecast and the detail tiles fold away behind one line each.
- **2.3.0**: the Mac and web apps in the iPhone's design: each city on its own sky, frosted cards, twelve
  detail tiles with graphics, and a 10-day forecast. Mac widgets and the Dock tile sit on the sky too, and
  tapping a widget opens its city.
- **2.2.0**: a new icon, a wind compass, the sun's path, cloud at each height, and visibility in both systems.
- **2.1.0**: a forecast of how colourful the next sunrise and sunset will be.

The app updates itself: a banner offers each new version. Every change is in the [changelog](CHANGELOG.md), and every
version is on [Releases](https://github.com/bradleycowdrey/two-degrees/releases).

## Features

- **Both units, always**: the current temperature, feels-like, today's range, every hour and every day, in °F and °C.
- **Lives in the Dock**: the Dock icon shows the live reading (`57°` over `14°C`) and the sky. Right-click it for every saved city.
- **And the menu bar**: `☁ 57° · 14°`, with the full panel one click away. Larger unit only, or icon only, if you prefer.
- **A compact panel**: the reading and the next 24 hours up front; the 10-day forecast and the twelve detail tiles fold away behind one line each, and the window sizes itself to what's open.
- **Widgets**: small, medium and large desktop / Notification Center widgets. Each picks its own city (search any place) and which unit is large. Right-click the desktop → **Edit Widgets** → search **Two Above**.
- **Borrowed from Meridian**: drag the menu bar panel to tear it off into a window, window position (left, centre, right), keep on top, five sizes (⌘+ / ⌘−) and SF Pro or Inter.
- **Next 24 hours**: a scrolling strip with the sky and temperature for each hour, and rain chance when it's 20% or more.
- **Next 2 hours**: rain by the quarter hour when it's on the way, plus severe weather alerts (US) and a live rain map.
- **10-day forecast**: lows and highs in both units, on range bars drawn to one shared scale, with a dot for right now. Click a day for its details.
- **One plain sentence**: "Rain likely around 3 PM (60%)" or "Warming to 68°F / 20°C by 2 PM".
- **Twelve detail tiles**: feels like, humidity, wind with a compass, rain, sunrise and sunset with a colour forecast, UV, air quality, today against normal, visibility, precipitation, cloud at each height, and the moon.
- **Up to 20 cities**: search any place on Earth; switch with one click; Add | Edit sits in the header, just like Meridian's.
- **Share**: the same Share button as Meridian and Cowdrey.MD.
- **The details**: open at login, `F` / `C` keys to swap units, VoiceOver reads both units.
- **Automatic updates** from GitHub Releases, SHA-256 verified, one click to install.
- No account, no API key, no tracking. Weather data from [Open-Meteo](https://open-meteo.com) (CC BY 4.0), refreshed every 15 minutes. City search works offline too, from a built-in list of every place with 15,000+ people ([GeoNames](https://www.geonames.org), CC BY 4.0).

Native SwiftUI, universal binary (Apple silicon + Intel), macOS 14 Sonoma or later.

## Web app

[bradcowdrey.com/two-above](https://bradcowdrey.com/two-above) is the product page with the real app embedded in it.
Both come from this repo through GitHub Pages (`main` → `/docs`), so a push here updates the site:

- [`docs/index.html`](docs/index.html): the product page, copied from [`web/site.html`](web/site.html).
- [`docs/app.html`](docs/app.html): the app on its own (bradcowdrey.com/two-above/app), built from
  [`web/app.html`](web/app.html). Live Open-Meteo data, saved cities, and a share link that carries your cities
  (`?c=Denver~39.739~-104.990|London~51.507~-0.128`). Where it can't reach Open-Meteo (offline, or a sandboxed
  preview), it says so and shows a labelled sample forecast.

Edit the files in `web/`, then run `scripts/build-web.sh` to rebuild `docs/`. `node scripts/readme-shots.js` redraws the two
pictures in this README from the web app.

## Widgets

Small, medium and large widgets for your desktop and Notification Center, each with its own city and its own choice
of which unit is large: New York in °F next to London in °C, if you like. Each sits on its city's sky, and a click opens
that city in the app. The medium one adds the next five hours; the large one the next six hours and six days.

<p align="center">
  <a href="https://bradcowdrey.com/two-above#widgets"><img src="docs/screenshot-widgets.png" width="760" alt="The large, medium and small Two Above widgets on a desktop: New York in °F and London with °C large."></a><br>
  <sub>The widgets. See them live at <a href="https://bradcowdrey.com/two-above#widgets">bradcowdrey.com/two-above</a>.</sub>
</p>

**Add one:** open Two Above once, then right-click the desktop (or open Notification Center), choose **Edit Widgets**,
search for **Two Above**, and drag in a size. To change a widget's city or unit, right-click it and choose
**Edit "Two Above"**.

## Install on a Mac

Get Two Above from the [Mac App Store](https://apps.apple.com/app/id6826694344?platform=mac). It installs and updates like any other app.

Or download it directly:

1. Download [TwoDegrees.dmg](https://github.com/bradleycowdrey/two-degrees/releases/latest/download/TwoDegrees.dmg) (all versions are on [Releases](https://github.com/bradleycowdrey/two-degrees/releases)).
2. Open the DMG and drag **Two Above** to **Applications**.
3. Open it. It's signed with a Developer ID and notarized by Apple, so it opens with a double-click, and it updates itself.
   The first time, it asks you to agree to the [Terms of Use and Privacy](https://bradcowdrey.com/legal).
4. Add your cities with the **+** button.

The two are the same app; use one or the other. The App Store version keeps its own settings, so add your cities again if you switch.

## iPhone and iPad

Two Above is free on the [App Store](https://apps.apple.com/app/id6826694344) for iPhone and iPad, with Home Screen and
Lock Screen widgets. It needs iOS or iPadOS 17 or later.

Its App Store screenshots follow the Cowdrey family standard ([`design/app-store/README.md` in
cowdrey-one](https://github.com/bradleycowdrey/cowdrey-one/blob/main/design/app-store/README.md)); how they're made is in
[`appstore/listing.md`](appstore/listing.md#screenshots).

## Build from source

Requires Xcode 16+ on macOS 14+, and [XcodeGen](https://github.com/yonaskolb/XcodeGen) for the app with its widget (`brew install xcodegen`).

```sh
git clone https://github.com/bradleycowdrey/two-degrees.git
cd two-degrees
swift run                         # run the app in development (no widget)
scripts/build-app.sh 0.2.0        # dist/TwoDegrees.app (universal, with widget)
scripts/make-dmg.sh 0.2.0         # dist/TwoDegrees-0.2.0.dmg
```

### Android

The Android app (`android/`, Kotlin and Jetpack Compose, with Home Screen widgets) needs JDK 17 and the Android SDK:

```sh
cd android
./gradlew assembleDebug testDebugUnitTest   # app/build/outputs/apk/debug/app-debug.apk
```

It shares the offline city list (`Resources/Cities.tsv`) with the Mac and iPhone apps. Each build on `main` attaches
`TwoDegrees.apk` to the current release. With the `ANDROID_KEYSTORE_B64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`
and `ANDROID_KEY_PASSWORD` secrets set, release builds are signed with that key (the same key is needed for updates to
install over each other, and for Google Play); without them, they're signed with a throwaway debug key. The key is
pinned in `android/signing-sha256.txt` (the Google Play upload key since 2.3.6): on `main`, an APK signed with any other
key is not attached to the release.
Release builds (a push to `main` that changes `VERSION`) and builds run by hand on `main` also go to Google Play's
closed test; the store listing is in [`docs/play`](docs/play/README.md).

## Testing

- `swift test`: unit tests, including the updater against a stubbed network (API refused → fallback, update offered, up to date, missing or tampered checksum).
- `node tests/web.test.js [screenshots-dir]`: drives every control of the web app (`docs/app.html`) at phone, tablet and desktop widths and all five sizes (Playwright).
- `TwoDegrees --selftest <dir>`: the Mac app tests itself with live data (every size and state, cities, window positions, a real update download and checksum, Dock tile and widget renders) and writes `report.txt` and screenshots.

- `scripts/android-selftest.sh`: the Android app in the emulator with live data (forecasts, units, city search online and offline, adding and removing a city, the widgets' data path), with screenshots; results on the `ci-shots-android` branch.

CI runs the unit and web tests on every pull request, and all three on every push to `main`; the self-test's report and screenshots are published to the `ci-shots` branch.

## Releasing

Bump the number in `VERSION` and push to `main`. GitHub Actions builds a universal app, packages a DMG and publishes it as release `v<VERSION>`, plus a stable `TwoDegrees.dmg` that the download links always point to.

## Inspired by

[Meteorologist](https://sourceforge.net/projects/heat-meteo/) (multiple locations in the menu bar), WeatherDock (a SwiftUI popover),
[DatWeatherDoe](https://github.com/inderdhir/DatWeatherDoe) (simple, dark-mode friendly) and [wego](https://github.com/schachmat/wego) (weather that gets out of the way).

## Terms and privacy

Using Two Above means agreeing to the [Terms of Use and Privacy](TERMS.md) (also at [bradcowdrey.com/legal](https://bradcowdrey.com/legal)), which cover every app, AI skill, book and page Bradley Cowdrey publishes. In short: it's free and provided as is, you use it at your own risk, and your cities stay on your Mac. The app asks you to agree the first time it opens, and ⋯ → **Terms & Privacy** opens them any time.

## License

MIT. See [LICENSE](LICENSE). Inter is under the SIL Open Font License.
