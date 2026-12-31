# Two Above Weather: App Store listing

Everything App Store Connect asks for, ready to paste. Character limits are Apple's.

## App Information

| Field | Value |
|---|---|
| Name (30) | Two Above Weather |
| Subtitle (30) | °F and °C, always side by side |
| Category | Primary: **Weather**. Secondary: Utilities |
| Content rights | Does not contain, show or access third-party content |
| Age rating | Answer **None / No** to every question → **4+** |
| Copyright | 2026 Bradley Cowdrey |

## Version page (1.0)

**Promotional text (170)**
Every temperature in °F and °C at once. Swipe between your cities, see the next 24 hours and 10 days, and keep the weather on your Home Screen and Lock Screen.

**Description (4,000)**
Two Above shows the weather in Fahrenheit and Celsius at the same time, so you never have to convert again. Pick which unit is large; the other is always right beside it.

YOUR CITIES
• Swipe between up to five cities, each on its own sky
• Search any place in the world, reorder, and swipe a city away
• Tap the temperature to swap which unit is large

THE FORECAST
• Right now: temperature in °F and °C, condition, and today's high and low in both units
• The next 24 hours, with rain chances and a one-line summary ("Rain likely around 5 PM")
• A 10-day forecast with each day's range on one shared scale
• Feels like, humidity and dew point, wind and its direction, rain, UV index, and sunrise or sunset

WIDGETS
• Small, medium and large Home Screen widgets
• Lock Screen widgets: a line above the clock, a circle, and a rectangle
• Use your Two Above cities, or give each widget a city of its own

MADE TO BE READ
• Follows your iPhone's text size, with its own size and font options too
• Full VoiceOver support: every reading is spoken in both units

PRIVATE BY DESIGN
No account, no ads, no tracking. Your cities stay on your iPhone; only their locations are sent to Open-Meteo to get the forecast.

Free. Forever. Made by Bradley Cowdrey. Weather data by Open-Meteo.com.

Also on the Mac, with the weather in your menu bar and Dock: bradcowdrey.com/two-degrees

**Keywords (100)**
fahrenheit,celsius,temperature,forecast,widget,lock screen,hourly,10 day,rain,uv,both units,convert

**Support URL**: https://github.com/bradleycowdrey/two-degrees/issues
**Marketing URL**: https://bradcowdrey.com/two-degrees
**Version**: 1.0 (App Store versions are separate from the build's 0.4.x)

## App Privacy

- **Privacy Policy URL**: https://bradcowdrey.com/legal
- **Data collection**: choose **"No, we do not collect data from this app"**.
  Why that's accurate: the app has no account, analytics or ads, and the developer never receives
  anything. City coordinates go straight from the device to Open-Meteo to fetch the forecast and
  aren't linked to the person, so Apple's definition of "collect" doesn't apply.

## App Review Information

- **Sign-in required**: No
- **Contact**: Bradley Cowdrey, with your phone and email
- **Notes**:
  Two Above shows every temperature in Fahrenheit and Celsius at once. No account or permissions
  are needed. Weather comes from the free Open-Meteo API. To try the widgets: long-press the Home
  Screen → Edit → Add Widget → Two Above; long-press the Lock Screen → Customize. To add a city, tap
  the list button (bottom right), then search.

## Pricing and Availability

- Price: **Free**
- Availability: all countries
- **iPhone and iPad Apps on Apple Silicon Macs: leave unticked.** The Mac has its own app; the iPhone
  version on a Mac clashes with it (same bundle ID).

## Screenshots

On the Cowdrey family standard (fonts, sizes and rules in `design/app-store/README.md` in
[bradleycowdrey/cowdrey-one](https://github.com/bradleycowdrey/cowdrey-one/blob/main/design/app-store/README.md)):
the real app in the family's device frames, on the icon's late sunset, with one-line headlines. The colours and the words
are in `scripts/store-theme.mjs`.

1. **App Store screenshots** (Actions) photographs the app in the Simulator (one frozen forecast for every launch) and
   publishes the captures to the `appstore-screenshots` branch, with the finished iPhone and iPad pictures in `framed/`
   (`node scripts/app-store-screens.mjs --raw=DIR` makes the same ones here). The captures are framed as they are.
2. The Mac captures (`store-*.png`) come from **Self-test**, on the `ci-shots` branch.
   `python3 scripts/make-store-screenshots.py RAW --mac MAC --screens DIR --only mac` cuts out the windows, and
   `node scripts/store-frames.mjs --screens DIR` lays them on the template's desktop and MacBook.

`appstore/screenshots/` is what "App Store listing" uploads:
- iPhone 6.9" (1320 × 2868): `iphone-1.png` … `iphone-5.png`
- iPad 13" (2064 × 2752): `ipad-1.png` … `ipad-5.png` (needed because the app also runs on iPad)
- Mac (2880 × 1800): `mac-1.png` … `mac-5.png`, made as every family app's Mac set: the template's MacBook
  (`device: 'macbook'`) showing its shared desktop (`desktop()`: wallpaper, menu bar with the app's reading and the
  clock, Dock on page 5) with the app's real windows and widgets on it at their real size (the 2x captures at half
  their pixels). `scripts/store-frames.mjs` lays the pages out with the word-for-word master copy.
