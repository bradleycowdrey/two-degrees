package com.bradcowdrey.twodegrees

import org.junit.Assert.assertEquals
import org.junit.Before
import org.junit.Test
import java.time.LocalDate
import java.time.LocalDateTime
import java.util.Locale
import kotlin.math.PI
import kotlin.math.sin

/**
 * Highlights and the Rain and Wind views (design/weather-features.md, sections 15 and 16), on a made-up
 * forecast: ten days from a Friday, mild, with the knobs each rule looks at. The same cases as the iPhone
 * and Mac's HighlightsTests.
 */
class HighlightsTest {
    private val start = LocalDate.of(2025, 12, 19)   // a Friday

    @Before fun english() {
        Locale.setDefault(Locale.US)
        Forecast.uses24Hour = false
    }

    private fun forecast(nowHour: Int = 9, offset: Double = 0.0, rainDay: Int? = null, coldDay: Int? = null, gustDay: Int? = null, uv: Double = 2.0): Forecast {
        val hours = mutableListOf<Forecast.Hour>()
        val days = mutableListOf<Forecast.Day>()
        for (i in 0 until 10) {
            val date = start.plusDays(i.toLong())
            val mid = 8 + offset + if (i == coldDay) -9.0 else 0.0
            val temps = mutableListOf<Double>()
            for (h in 0 until 24) {
                val wet = i == rainDay && h in 13..16
                val t = mid + 5 * sin((h - 9).toDouble() / 24 * 2 * PI)
                temps += t
                hours += Forecast.Hour(date.atTime(h, 0), t, if (wet) 63 else 2, if (wet) 80 else 5, h in 7 until 17,
                    precipitation = if (wet) 1.2 else 0.0, wind = 10.0 + h % 5, gusts = if (i == gustDay) 70.0 else 22.0, windDirection = 200.0)
            }
            days += Forecast.Day(date, if (i == rainDay) 63 else 2, temps.max(), temps.min(), if (i == rainDay) 80 else 5, null, null,
                if (i == 0) uv else 2.0, precipitationSum = if (i == rainDay) 4.8 else 0.0, snowfallSum = 0.0,
                windMax = 14.0, gustMax = if (i == gustDay) 70.0 else 22.0, windDirection = 200.0)
        }
        val now = Forecast.Now(start.atTime(nowHour, 0), 9 + offset, 8.0, 60.0, 12.0, 2, true, 200.0)
        return Forecast(now, hours, days, "GMT", 0L)
    }

    private val fahrenheit = Units(TempUnit.FAHRENHEIT)

    private fun titles(f: Forecast, normals: Normals? = null) = Highlights.items(f, normals, fahrenheit).map { it.title }

    @Test fun nothingToSayMeansNoCard() {
        assertEquals(emptyList<String>(), titles(forecast(offset = 4.0)))
    }

    @Test fun rainAfterADrySpellIsNamedByDayAndPart() {
        val items = Highlights.items(forecast(rainDay = 3), null, fahrenheit)
        assertEquals(listOf("Rain likely Monday afternoon"), items.map { it.title })
        assertEquals("80% chance · about 0.19 in that day", items.first().reason)
        assertEquals("opens Monday", start.plusDays(3), items.first().day)
    }

    @Test fun rainInTheNextTwelveHoursIsLeftToTheHourlyLine() {
        assertEquals(emptyList<String>(), titles(forecast(rainDay = 0)))
    }

    @Test fun frostTonightFromTheHoursAhead() {
        assertEquals(listOf("Freezing tonight"), titles(forecast(offset = -7.0)))
    }

    @Test fun aBigSwingGustsAndUvSoonestFirstAndAtMostThree() {
        assertEquals(listOf("Very high UV today", "Strong gusts Sunday", "Much colder Monday"),
            titles(forecast(rainDay = 3, coldDay = 3, gustDay = 2, uv = 9.0)))
    }

    @Test fun farFromNormal() {
        val entries = MutableList<Normals.Entry?>(366) { null }
        entries[Normals.position(start)] = Normals.Entry(4.0, -2.0, null, null, null, null)
        assertEquals(listOf("Unusually warm today"), titles(forecast(offset = 4.0), Normals(0L, entries)))
    }

    @Test fun partsOfTheDay() {
        fun at(s: String) = LocalDateTime.parse(s)
        assertEquals("this afternoon", Highlights.partOfDay(at("2025-12-19T14:00"), start))
        assertEquals("tonight", Highlights.partOfDay(at("2025-12-19T20:00"), start))
        assertEquals("tomorrow morning", Highlights.partOfDay(at("2025-12-20T09:00"), start))
        assertEquals("Monday night", Highlights.partOfDay(at("2025-12-22T02:00"), start))
    }

    @Test fun rainAndWindLines() {
        // Times may carry a narrow no-break space before AM and PM.
        fun plain(s: String) = s.replace('\u202F', ' ')
        assertEquals("No rain expected in the next 24 hours.", ForecastView.rainLine(forecast(), fahrenheit))
        assertEquals("Rain most likely around 1 PM (80%). Total 4.8 mm.",
            plain(ForecastView.rainLine(forecast(rainDay = 0), Units(TempUnit.FAHRENHEIT, rainChoice = RainUnit.MM))))
        assertEquals("Wind 10 to 14 km/h.", ForecastView.windLine(forecast(), Units(TempUnit.CELSIUS)))
        assertEquals("Wind 10 to 14 km/h, gusts to 70 km/h around 9 AM.",
            plain(ForecastView.windLine(forecast(gustDay = 0), Units(TempUnit.CELSIUS, windChoice = WindUnit.KMH))))
        assertEquals("0.19", ForecastView.rainNumber(4.8, RainUnit.IN))
        assertEquals("4.8", ForecastView.rainNumber(4.8, RainUnit.MM))
        assertEquals("0", ForecastView.rainNumber(0.0, RainUnit.MM))
    }
}
