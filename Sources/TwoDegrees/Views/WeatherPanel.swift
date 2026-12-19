import SwiftUI
import AppKit

/// The whole app in one panel, on the city's sky: the header's controls and the cities, then the same city
/// page as the iPhone (the reading, the next 24 hours, 10 days, the detail tiles) and the footer.
/// Used by both the menu bar popover and the Dock app's window.
struct WeatherPanel: View {
    @EnvironmentObject private var store: WeatherStore
    var compact = false

    var body: some View {
        let ui = Metrics(scale: store.uiSize.scale, family: store.appFont)
        WeatherPanelContent(compact: compact)
            .frame(width: ui.panelWidth + 2 * ui.xl)
            .environment(\.metrics, ui)
    }
}

private struct WeatherPanelContent: View {
    @EnvironmentObject private var store: WeatherStore
    #if !MAC_APP_STORE
    @EnvironmentObject private var updater: Updater
    #endif
    @Environment(\.metrics) private var ui
    @Environment(\.openWindow) private var openWindow
    let compact: Bool
    @State private var adding = false
    @State private var editing = false
    /// The day shown in detail (click a row of the 10-day forecast).
    @State private var day: Date?
    /// The part of the page the self-test has scrolled to ("top", "days", "tiles"), to photograph all of it.
    @State private var shown = "top"
    /// The 10-day forecast and the detail tiles are folded away until asked for, so the panel opens
    /// small: the reading and the next 24 hours, as a menu bar panel should be.
    @State private var daysOpen = false
    @State private var tilesOpen = false
    @State private var contentHeight: CGFloat = 0
    /// Height of the window's hidden title bar. The panel draws under it (so the sky and the header
    /// reach the very top), and SwiftUI still adds it to the window height, so it's subtracted
    /// at the bottom to keep the window exactly the size of the panel.
    @State private var titleBarInset: CGFloat = 0
    @State private var host = HostWindow()

    /// Tallest the scrolling page may be: enough for the whole page with both sections folded, and never
    /// more than the screen has room for at any size. The rest scrolls.
    private var maxBodyHeight: CGFloat {
        let screen = NSScreen.main?.visibleFrame.height ?? 800
        let chrome = ui.pt(compact ? 21 : 34) + ui.pt(32)   // the header
        return max(ui.pt(320), min(ui.pt(900), screen - chrome - ui.pt(compact ? 32 : 64)))
    }

    /// The sky behind the panel: the active city's, or a plain overcast one until its forecast arrives.
    private var sky: (code: Int, isDay: Bool) { store.activeForecast?.sky ?? (code: 3, isDay: true) }

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            // The header acts as the window's title bar: drag anywhere that isn't a button to move
            // the window.
            header
                .padding(.horizontal, ui.pt(16))
                // The window's traffic lights sit in the band above the header.
                .padding(.top, compact ? ui.pt(21) : ui.pt(34))
                // Window: drag to move. Menu bar panel (which macOS pins under its icon): drag to
                // tear it off into a movable window at the same spot.
                .background(WindowDragHandle(onTearOff: compact ? { tearOff() } : nil))
                .help(compact ? "Drag to detach into a window" : "")

            ScrollViewReader { reader in
                ScrollView(.vertical) {
                    VStack(alignment: .leading, spacing: ui.pt(10)) {
                        // Only takes space when there's something to say. The App Store build has no updater.
                        #if !MAC_APP_STORE
                        if updater.latest != nil || updater.notice != nil || updater.userChecking {
                            UpdateBanner()
                        }
                        #endif
                        CityChips(adding: $adding, editing: $editing)
                        if adding {
                            CitySearchField(adding: $adding)
                                .padding(ui.pt(14))
                                .background { Frost(radius: ui.pt(16)) }
                                .transition(.move(edge: .top).combined(with: .opacity))
                        }
                        // From here down, the iPhone's city page.
                        CityHeader(city: store.active, forecast: store.activeForecast, detail: CityChips.about(store.active, store.activeForecast))
                            .padding(.top, ui.pt(18))
                            .padding(.bottom, ui.pt(22))
                            // Where the reading ends on the page, for the self-test's layout check.
                            .onGeometryChange(for: CGFloat.self) { proxy in proxy.frame(in: .named("page")).maxY } action: { bottom in
                                if SelfTest.isActive && !compact { SelfTest.readingMeasured(bottom: bottom) }
                            }
                        if let forecast = store.activeForecast {
                            AlertCards(city: store.active)
                            HighlightsCard(forecast: forecast, city: store.active)
                            NextHoursCard(forecast: forecast)
                            HourlyCard(forecast: forecast)
                            daysSection(forecast).id("days")
                            RainMapCard(arrow: "arrow.up.right") { RainMap.open(store.active, unit: store.unit) }
                                .help("Open the rain map for \(store.active.name) in your browser")
                            tilesSection(forecast).id("tiles")
                        } else {
                            Card(title: "Forecast", icon: "clock") {
                                HStack(spacing: ui.m) {
                                    if store.isOffline {
                                        Image(systemName: "wifi.exclamationmark")
                                        Text("Couldn’t reach Open-Meteo. Check your connection, then press Refresh.")
                                    } else {
                                        ProgressView().controlSize(.small)
                                        Text("Loading the forecast for \(store.active.name)…")
                                    }
                                }
                                .font(ui.font(15))
                                .frame(maxWidth: .infinity, alignment: .leading)
                            }
                        }
                        AppFooter(lead: "Weather for \(store.active.name)", fetched: store.activeForecast?.fetchedAt, offline: store.isOffline)
                    }
                    .padding(.horizontal, ui.pt(16))
                    .padding(.top, ui.pt(10))
                    .padding(.bottom, ui.l)
                    .coordinateSpace(name: "page")
                    .id("top")
                    .background(
                        GeometryReader { proxy in
                            Color.clear.preference(key: ContentHeightKey.self, value: proxy.size.height)
                        }
                    )
                }
                .scrollBounceBehavior(.basedOnSize)
                // The page fades out under the header as it scrolls, instead of ending at a hard line.
                .mask {
                    VStack(spacing: 0) {
                        LinearGradient(colors: [.clear, .black], startPoint: .top, endPoint: .bottom).frame(height: ui.pt(10))
                        Color.black
                    }
                }
                .frame(height: contentHeight > 0 ? min(contentHeight, maxBodyHeight) : nil)
                .onPreferenceChange(ContentHeightKey.self) { height in
                    contentHeight = height
                    if SelfTest.isActive && !compact { SelfTest.panelMeasured(content: height, maxBody: maxBodyHeight, width: ui.panelWidth + 2 * ui.xl) }
                }
                // Another city starts at the top of its page, with no day left open.
                .onChange(of: store.activeID) { _, _ in
                    day = nil
                    reader.scrollTo("top", anchor: .top)
                }
                // The self-test opens the section it wants to photograph, then scrolls to it once it's laid out.
                .onChange(of: shown) { _, part in
                    daysOpen = part == "days"
                    tilesOpen = part == "tiles"
                    DispatchQueue.main.asyncAfter(deadline: .now() + 0.4) {
                        reader.scrollTo(part, anchor: part == "tiles" ? .bottom : .top)
                    }
                }
            }
        }
        // Watch the panel's own size and fit the hosting window to it.
        .onGeometryChange(for: CGSize.self) { proxy in proxy.size } action: { size in
            fitWindow(to: size)
        }
        .padding(.bottom, -titleBarInset)
        // Use the full window: the sky reaches the very top, under the hidden title bar.
        .ignoresSafeArea()
        .background(
            SkyBackground(code: sky.code, isDay: sky.isDay)
                .animation(.easeInOut(duration: 0.6), value: store.activeID)
                .ignoresSafeArea()
        )
        .background(HostWindowReader(box: { host.isDesktop = !compact; return host }()) { window in
            guard !compact else { return }
            tintWindow()
            let inset = max(0, window.frame.height - window.contentLayoutRect.height)
            if abs(inset - titleBarInset) > 0.5 { titleBarInset = inset }
        })
        .onChange(of: [sky.code, sky.isDay ? 1 : 0]) { _, _ in tintWindow() }
        .environment(\.colorScheme, .dark)
        .animation(.snappy, value: adding)
        .animation(.snappy, value: editing)
        .animation(.snappy, value: daysOpen)
        .animation(.snappy, value: tilesOpen)
        #if !MAC_APP_STORE
        .onAppear { Task { await updater.checkIfDue() } }
        #endif
        .task {
            if !compact && SelfTest.isActive {
                await SelfTest.run(store: store, adding: $adding, editing: $editing, shown: $shown, host: host)
            }
        }
        .focusable()
        .focusEffectDisabled()
        .onKeyPress(characters: CharacterSet(charactersIn: "fFcC"), phases: .down) { press in
            guard !adding, press.modifiers.isEmpty || press.modifiers == .shift else { return .ignored }
            store.unit = press.characters.lowercased() == "f" ? .fahrenheit : .celsius
            return .handled
        }
        .onKeyPress(.escape) {
            guard adding || editing else { return .ignored }
            adding = false
            editing = false
            return .handled
        }
        .onKeyPress(characters: CharacterSet(charactersIn: "+=-"), phases: .down) { press in
            guard press.modifiers.contains(.command) else { return .ignored }
            store.stepSize(press.characters == "-" ? -1 : 1)
            return .handled
        }
    }

    /// The 10-day forecast: one line until it's opened. Open, the card's own title is the line to click.
    @ViewBuilder
    private func daysSection(_ forecast: Forecast) -> some View {
        let title = "\(DailyCard.days(forecast).count)-day forecast"
        if daysOpen {
            DailyCard(forecast: forecast, city: store.active, selected: $day)
                .overlay(alignment: .top) {
                    FoldBar(title: title, icon: "calendar", open: true, bare: true) {
                        day = nil
                        daysOpen = false
                    }
                }
        } else {
            FoldBar(title: title, icon: "calendar", open: false) { daysOpen = true }
        }
    }

    /// The twelve detail tiles, behind one line until they're opened.
    private func tilesSection(_ forecast: Forecast) -> some View {
        VStack(spacing: ui.pt(10)) {
            FoldBar(title: "Details", icon: "square.grid.2x2", open: tilesOpen) { tilesOpen.toggle() }
            if tilesOpen {
                DetailTiles(forecast: forecast, city: store.active)
                    .transition(.opacity)
            }
        }
    }

    /// The window's own colour, behind the panel: the foot of the sky, so nothing else shows through
    /// for the moment it takes the window to resize.
    private func tintWindow() {
        guard !compact, let window = host.window else { return }
        window.backgroundColor = NSColor(Sky.colors(code: sky.code, isDay: sky.isDay).bottom)
    }

    /// The icon and the app's name, then its controls: Share, Add | Edit cities, °F | °C, Refresh and ⋯.
    /// The name always shows; where the header is tight it shrinks a little rather than giving way.
    /// (The menu bar panel's Open as Window lives in the ⋯ menu, and dragging the header tears it off.)
    private var header: some View {
        HStack(spacing: ui.s) {
            AppMark(size: ui.pt(28))
            Text(Brand.appName)
                .font(ui.title)
                .tracking(-0.2)
                .foregroundStyle(.white)
                .lineLimit(1)
                .minimumScaleFactor(0.75)
                .accessibilityAddTraits(.isHeader)
            Spacer(minLength: ui.s)
            HStack(spacing: ui.s) {
                shareButton
                ListControls(adding: $adding, editing: $editing)
                UnitToggle()
                HeaderCircleButton(symbol: "arrow.clockwise", help: "Refresh") {
                    Task { await store.refresh() }
                }
                .disabled(store.loading)
                MoreMenu(compact: compact, closeHost: { host.window?.close() })
            }
            .fixedSize()
            .layoutPriority(1)
        }
    }

    /// Resizes the hosting window to exactly the panel's size, keeping its top edge where it is
    /// and the whole window on screen.
    private func fitWindow(to size: CGSize, attempt: Int = 0) {
        DispatchQueue.main.asyncAfter(deadline: .now() + (attempt == 0 ? 0 : 0.1)) {
            guard size.width > 1, size.height > 1 else { return }
            guard let window = host.window, let content = window.contentView else {
                // The window reference arrives a moment after first layout; try again briefly.
                if attempt < 10 { fitWindow(to: size, attempt: attempt + 1) }
                return
            }
            let chrome = CGSize(width: window.frame.width - content.bounds.width,
                                height: window.frame.height - content.bounds.height)
            var frame = window.frame
            let top = frame.maxY
            frame.size = CGSize(width: size.width + chrome.width, height: size.height + chrome.height)
            frame.origin.y = top - frame.height
            if let visible = (window.screen ?? NSScreen.main)?.visibleFrame {
                frame.origin.x = min(max(frame.origin.x, visible.minX), visible.maxX - frame.width)
                if frame.minY < visible.minY { frame.origin.y = visible.minY }
                if frame.maxY > visible.maxY { frame.origin.y = visible.maxY - frame.height }
            }
            if abs(frame.width - window.frame.width) > 0.5 || abs(frame.height - window.frame.height) > 0.5
                || abs(frame.minX - window.frame.minX) > 0.5 || abs(frame.minY - window.frame.minY) > 0.5 {
                window.setFrame(frame, display: true)
            }
            host.keepOnScreen()
        }
    }

    /// Detaches the menu bar panel into the desktop window, placed where the panel was.
    private func tearOff() {
        if let frame = host.window?.frame {
            WindowPlacement.request(.topLeft(NSPoint(x: frame.minX, y: frame.maxY)))
        }
        openWindow(id: "main")           // placed before it's shown, then fades in
        NSApp.activate(ignoringOtherApps: true)
        host.window?.close()             // the panel goes away in the same beat
    }

    private var shareButton: some View {
        ShareLink(
            item: Brand.repository,
            subject: Text("Two Degrees for Mac"),
            message: Text(Brand.shareMessage)
        ) {
            HeaderCircle(symbol: "square.and.arrow.up")
        }
        .buttonStyle(.plain)
        .help("Share Two Degrees")
        .accessibilityLabel("Share Two Degrees")
    }
}

#if !MAC_APP_STORE
/// Shown only when a newer version is out: one line and one button, frosted like the page's cards.
private struct UpdateBanner: View {
    @EnvironmentObject private var updater: Updater
    @Environment(\.metrics) private var ui

    var body: some View {
        VStack(alignment: .leading, spacing: ui.s) {
            // An available update is always shown, above any other status, until it's installed.
            if let release = updater.latest {
                row {
                    Circle().fill(Palette.pink).frame(width: ui.pt(7), height: ui.pt(7))
                    Text("Two Degrees \(release.version) is available")
                        .font(ui.font(14, .semibold))
                        .foregroundStyle(.white)
                    Text("You have \(updater.currentVersion)")
                        .font(ui.meta)
                        .foregroundStyle(.white.opacity(0.6))
                    Spacer(minLength: ui.s)
                    switch updater.phase {
                    case .downloading:
                        ProgressView().controlSize(.small)
                        message("Downloading…")
                    case .installing:
                        ProgressView().controlSize(.small)
                        message("Installing. Two Degrees will restart…")
                    default:
                        Button("Update") { Task { await updater.install() } }
                            .buttonStyle(PillButtonStyle(prominent: true))
                    }
                }
            }

            if updater.userChecking {
                row {
                    ProgressView().controlSize(.small)
                    message("Checking for updates…")
                }
            } else if let notice = updater.notice {
                // The message gets the full width; an error's actions sit on their own line below.
                VStack(alignment: .leading, spacing: ui.s) {
                    HStack(alignment: .top, spacing: ui.m) {
                        Image(systemName: notice.isError ? "exclamationmark.circle.fill" : "checkmark.circle.fill")
                            .font(ui.font(14, .semibold))
                            .foregroundStyle(notice.isError ? Palette.pink : Color.white)
                            .padding(.top, ui.pt(6))
                        Text(notice.text)
                            .font(ui.meta)
                            .foregroundStyle(.white.opacity(0.85))
                            .fixedSize(horizontal: false, vertical: true)
                            .padding(.top, ui.pt(5))   // level with the dismiss button beside it
                            .frame(maxWidth: .infinity, alignment: .leading)
                        IconButton(symbol: "xmark", help: "Dismiss", small: true) { updater.dismissNotice() }
                    }
                    if notice.isError {
                        HStack(spacing: ui.s) {
                            Spacer()
                            Button("Download from GitHub") { updater.openReleasePage() }
                                .buttonStyle(PillButtonStyle(small: true))
                            Button("Try Again") {
                                Task {
                                    if updater.latest != nil { await updater.install() } else { await updater.check(userInitiated: true) }
                                }
                            }
                            .buttonStyle(PillButtonStyle(prominent: true, small: true))
                        }
                    }
                }
                .padding(.leading, ui.l)
                .padding(.trailing, ui.pt(8))
                .padding(.vertical, ui.pt(10))
                .background { Frost(radius: ui.pt(18)) }
                .transition(.move(edge: .top).combined(with: .opacity))
            }
        }
        .animation(.snappy, value: updater.notice)
        .animation(.snappy, value: updater.userChecking)
        .animation(.snappy, value: updater.latest)
    }

    private func message(_ text: String) -> some View {
        Text(text)
            .font(ui.meta)
            .foregroundStyle(.white.opacity(0.85))
            .lineLimit(2)
            .fixedSize(horizontal: false, vertical: true)
    }

    private func row<Content: View>(@ViewBuilder _ content: () -> Content) -> some View {
        HStack(spacing: ui.m) { content() }
            .frame(maxWidth: .infinity, minHeight: ui.pt(34), alignment: .leading)
            .padding(.leading, ui.l)
            .padding(.trailing, ui.pt(6))
            .padding(.vertical, ui.pt(6))
            .background { Frost(radius: ui.pt(22)) }
            .transition(.move(edge: .top).combined(with: .opacity))
    }
}
#endif

/// One line that folds a section of the page away or opens it: a card's title with a chevron at the
/// trailing edge, the whole line clickable. `bare` draws only the chevron and the click area, to lay
/// over the title of a card that's already open.
private struct FoldBar: View {
    @Environment(\.metrics) private var ui
    let title: String
    let icon: String
    let open: Bool
    var bare = false
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            HStack(spacing: ui.pt(8)) {
                Label(title.uppercased(), systemImage: icon)
                    .opacity(bare ? 0 : 1)
                Spacer(minLength: ui.s)
                Image(systemName: "chevron.right")
                    .rotationEffect(.degrees(open ? 90 : 0))
            }
            .font(ui.font(12, .semibold))
            .foregroundStyle(.white.opacity(0.6))
            .padding(ui.pt(14))
            .frame(maxWidth: .infinity, alignment: .leading)
            .background { if !bare { Frost(radius: ui.pt(16)) } }
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .help(open ? "Hide the \(title.lowercased())" : "Show the \(title.lowercased())")
        .accessibilityLabel(title)
        .accessibilityValue(open ? "Open" : "Closed")
        .accessibilityHint(open ? "Folds this section away" : "Opens this section")
    }
}

private struct ContentHeightKey: PreferenceKey {
    static var defaultValue: CGFloat = 0
    static func reduce(value: inout CGFloat, nextValue: () -> CGFloat) { value = max(value, nextValue()) }
}

private struct MoreMenu: View {
    @EnvironmentObject private var store: WeatherStore
    #if !MAC_APP_STORE
    @EnvironmentObject private var updater: Updater
    #endif
    @Environment(\.metrics) private var ui
    @Environment(\.openSettings) private var openSettings
    @Environment(\.openWindow) private var openWindow
    let compact: Bool
    /// Closes the menu bar panel this menu lives in.
    let closeHost: () -> Void

    var body: some View {
        Menu {
            #if !MAC_APP_STORE
            if let release = updater.latest {
                Button("Install Two Degrees \(release.version)…") { Task { await updater.install() } }
                    .disabled(updater.isBusy)
                Divider()
            }
            #endif
            Button("Copy Current Reading") { store.copyReading() }
            Button("Remove \(store.active.name)", role: .destructive) { store.remove(store.active) }
                .disabled(store.cities.count < 2)
            Button("Refresh") { Task { await store.refresh() } }
                .keyboardShortcut("r")
            Divider()
            Picker("Size", selection: $store.uiSize) {
                ForEach(UISize.allCases) { Text($0.label).tag($0) }
            }
            Picker("Font", selection: $store.appFont) {
                ForEach(AppFont.allCases) { Text($0.label).tag($0) }
            }
            Button("Larger") { store.stepSize(1) }
                .keyboardShortcut("+")
                .disabled(store.uiSize.larger == nil)
            Button("Smaller") { store.stepSize(-1) }
                .keyboardShortcut("-")
                .disabled(store.uiSize.smaller == nil)
            Divider()
            Toggle("Show Weather in the Dock", isOn: $store.dockShowsWeather)
            Toggle("Keep Window on Top", isOn: $store.floatOnTop)
            if compact {
                Button("Open as Window") {
                    closeHost()
                    openWindow(id: "main")
                    NSApp.activate(ignoringOtherApps: true)
                }
            }
            Menu("Window Position") {
                ForEach(WindowPlacement.allCases) { placement in
                    Button(placement.label) {
                        WindowPlacement.request(.edge(placement))
                        openWindow(id: "main")   // opens it, or brings the open one forward
                        NSApp.activate(ignoringOtherApps: true)
                        if compact { closeHost() }
                    }
                }
            }
            Divider()
            Button("Settings…") {
                openSettings()
                NSApp.activate(ignoringOtherApps: true)
            }
            Button("Terms & Privacy") { NSWorkspace.shared.open(Brand.legal) }
            #if !MAC_APP_STORE
            Button("Check for Updates…") { Task { await updater.check(userInitiated: true) } }
                .disabled(updater.isBusy || !updater.canSelfUpdate)
            #endif
            Divider()
            Button("Quit Two Degrees") { NSApp.terminate(nil) }
        } label: {
            Image(systemName: "ellipsis")
                .font(ui.font(13, .semibold))
                .foregroundStyle(SkyControl.text())
                .frame(width: ui.pt(32), height: ui.pt(32))
                .background(Circle().fill(SkyControl.fill))
                .overlay(alignment: .topTrailing) {
                    #if !MAC_APP_STORE
                    if updater.latest != nil {
                        Circle().fill(Palette.pink).frame(width: ui.pt(8), height: ui.pt(8))
                    }
                    #endif
                }
                .contentShape(Circle())
        }
        .menuStyle(.button)
        .buttonStyle(.plain)
        .menuIndicator(.hidden)
        .fixedSize()
        .help("More")
    }
}
