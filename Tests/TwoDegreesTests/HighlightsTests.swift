import XCTest
@testable import TwoDegrees

/// Highlights and the Rain and Wind views (design/weather-features.md, sections 15 and 16), on a made-up
/// forecast: ten days from a Friday, mild, with the knobs each rule looks at.
final class HighlightsTests: XCTestCase {
    private let start = OpenMeteo.date("2025-12-19")!   // a Friday

    private func forecast(nowHour: Int = 9, offset: Double = 0, rainDay: Int? = nil, coldDay: Int? = nil, gustDay: Int? = nil, uv: Double = 2) -> Forecast {
        var hours: [Forecast.Hour] = [], days: [Forecast.Day] = []
        for i in 0..<10 {
            let date = start.addingTimeInterval(Double(i) * 86_400)
            let mid = 8 + offset + (i == coldDay ? -9 : 0)
            var temps: [Double] = []
            for h in 0..<24 {
                let wet = i == rainDay && (13...16).contains(h)
                let t = mid + 5 * sin(Double(h - 9) / 24 * 2 * .pi)
                temps.append(t)
                hours.append(Forecast.Hour(time: date.addingTimeInterval(Double(h) * 3600), temperature: t, code: wet ? 63 : 2, rainChance: wet ? 80 : 5,
                                           isDay: (7..<17).contains(h), precipitation: wet ? 1.2 : 0, wind: 10 + Double(h % 5),
                                           gusts: i == gustDay ? 70 : 22, windDirection: 200))
            }
            days.append(Forecast.Day(date: date, code: i == rainDay ? 63 : 2, high: temps.max()!, low: temps.min()!, rainChance: i == rainDay ? 80 : 5,
                                     sunrise: nil, sunset: nil, uvIndex: i == 0 ? uv : 2, precipitation: i == rainDay ? 4.8 : 0, snowfall: 0,
                                     windMax: 14, gustMax: i == gustDay ? 70 : 22, windDirection: 200))
        }
        let now = Forecast.Now(time: start.addingTimeInterval(Double(nowHour) * 3600), temperature: 9 + offset, feelsLike: 8, humidity: 60,
                               wind: 12, code: 2, isDay: true, windDirection: 200)
        return Forecast(now: now, hours: hours, days: days, timeZone: "GMT", fetchedAt: Date())
    }

    private func titles(_ f: Forecast, climate: Climate? = nil) -> [String] {
        Highlights.items(f, climate: climate, unit: .fahrenheit, windUnit: .auto, rainUnit: .auto).map(\.title)
    }

    func testNothingToSayMeansNoCard() {
        XCTAssertEqual(titles(forecast(offset: 4)), [])
    }

    func testRainAfterADrySpellIsNamedByDayAndPart() {
        let items = Highlights.items(forecast(rainDay: 3), climate: nil, unit: .fahrenheit, windUnit: .auto, rainUnit: .auto)
        XCTAssertEqual(items.map(\.title), ["Rain likely Monday afternoon"])
        XCTAssertEqual(items.first?.reason, "80% chance · about 0.19 in that day")
        XCTAssertEqual(items.first?.day, start.addingTimeInterval(3 * 86_400), "opens Monday")
    }

    func testRainInTheNextTwelveHoursIsLeftToTheHourlyLine() {
        XCTAssertEqual(titles(forecast(rainDay: 0)), [])
    }

    func testFrostTonightFromTheHoursAhead() {
        XCTAssertEqual(titles(forecast(offset: -7)), ["Freezing tonight"])
    }

    func testABigSwingGustsAndUVSoonestFirstAndAtMostThree() {
        let all = titles(forecast(rainDay: 3, coldDay: 3, gustDay: 2, uv: 9))
        XCTAssertEqual(all, ["Very high UV today", "Strong gusts Sunday", "Much colder Monday"])
    }

    func testFarFromNormal() {
        let key = Climate.key(start)
        let climate = Climate(days: [key: Climate.Entry(normalHigh: 4, normalLow: -2)], fetchedAt: Date())
        XCTAssertEqual(titles(forecast(offset: 4), climate: climate), ["Unusually warm today"])
    }

    func testPartsOfTheDay() {
        let day = { (s: String) in OpenMeteo.date(s)! }
        XCTAssertEqual(Highlights.partOfDay(day("2025-12-19T14:00"), today: start), "this afternoon")
        XCTAssertEqual(Highlights.partOfDay(day("2025-12-19T20:00"), today: start), "tonight")
        XCTAssertEqual(Highlights.partOfDay(day("2025-12-20T09:00"), today: start), "tomorrow morning")
        XCTAssertEqual(Highlights.partOfDay(day("2025-12-22T02:00"), today: start), "Monday night")
    }

    func testRainAndWindLines() {
        // Times may carry a narrow no-break space before AM and PM.
        let plain = { (s: String) in s.replacingOccurrences(of: "\u{202F}", with: " ") }
        XCTAssertEqual(ForecastView.rainLine(forecast(), rainUnit: .auto, unit: .fahrenheit), "No rain expected in the next 24 hours.")
        XCTAssertEqual(plain(ForecastView.rainLine(forecast(rainDay: 0), rainUnit: .mm, unit: .fahrenheit)), "Rain most likely around 1 PM (80%). Total 4.8 mm.")
        XCTAssertEqual(ForecastView.windLine(forecast(), windUnit: .auto, unit: .celsius), "Wind 10 to 14 km/h.")
        XCTAssertEqual(plain(ForecastView.windLine(forecast(gustDay: 0), windUnit: .kmh, unit: .celsius)), "Wind 10 to 14 km/h, gusts to 70 km/h around 9 AM.")
        XCTAssertEqual(ForecastView.rainNumber(4.8, .inch), "0.19")
        XCTAssertEqual(ForecastView.rainNumber(4.8, .mm), "4.8")
        XCTAssertEqual(ForecastView.rainNumber(0, .mm), "0")
    }
}
