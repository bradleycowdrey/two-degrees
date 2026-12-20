package com.bradcowdrey.twodegrees

import java.time.LocalDate
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter
import java.util.Locale
import kotlin.math.abs
import kotlin.math.roundToInt

/** What the hourly card and the 10-day list show: temperatures (as always), chance of rain, or wind. */
enum class ForecastView(val label: String) {
    TEMPERATURE("Temperature"), RAIN("Rain"), WIND("Wind");

    companion object {
        /** An amount without its unit, for the columns ("0.12", "3.4"): the unit is named once above them. */
        fun rainNumber(mm: Double, unit: RainUnit): String {
            if (mm < 0.005) return "0"
            if (unit == RainUnit.IN) { val inches = mm / 25.4; return if (inches < 0.01) "<0.01" else fixed(inches, 2) }
            return if (mm < 10) fixed(mm, 1) else "${mm.roundHalfUp()}"
        }

        /** The line above the hours in the Rain view. */
        fun rainLine(forecast: Forecast, units: Units): String {
            val hours = forecast.upcomingHours
            val peak = hours.filter { it.rainChance >= 30 }.maxByOrNull { it.rainChance }
                ?: return if (NextHours.shows(forecast)) "Some rain in the next two hours, then little chance." else "No rain expected in the next 24 hours."
            val what = if (Condition.isSnow(peak.code)) "Snow" else if (Condition.isStorm(peak.code)) "Storms" else "Rain"
            val total = hours.mapNotNull { it.precipitation }.sum()
            return "$what most likely around ${Forecast.hour(peak.time)} (${peak.rainChance}%)." + if (total >= 0.1) " Total ${units.rain.text(total)}." else ""
        }

        /** The line above the hours in the Wind view: the range, and the gusts when they stand out. */
        fun windLine(forecast: Forecast, units: Units): String {
            val hours = forecast.upcomingHours.filter { it.wind != null }
            val low = hours.mapNotNull { it.wind }.minOrNull() ?: return ""
            val high = hours.mapNotNull { it.wind }.max()
            val w = units.wind
            fun n(kmh: Double) = w.value(kmh).roundHalfUp()
            val range = if (n(low) == n(high)) "${n(high)} ${w.symbol}" else "${n(low)} to ${n(high)} ${w.symbol}"
            val gust = hours.filter { it.gusts != null }.maxByOrNull { it.gusts!! }
            val g = gust?.gusts
            if (gust != null && g != null && g - high >= 10) return "Wind $range, gusts to ${n(g)} ${w.symbol} around ${Forecast.hour(gust.time)}."
            return "Wind $range."
        }
    }
}

/**
 * The few things worth knowing in the next five days, a line each (design/weather-features.md, section 15),
 * as on the web, iPhone and Mac. At most three, soonest first; none, and the card isn't shown. Rain in the
 * next 12 hours is left to the hourly card's line, so nothing is said twice.
 */
object Highlights {
    enum class Kind { RAIN, SNOW, WARMER, COLDER, FROST, GUSTS, UV, EXTREME_UV, WARM, COLD }

    data class Item(val title: String, val reason: String, val kind: Kind, val day: LocalDate, val at: LocalDateTime, val rank: Int)

    fun items(forecast: Forecast, normals: Normals?, units: Units): List<Item> {
        val unit = units.temperature
        val now = forecast.now
        val days = forecast.days.take(10).mapIndexed { i, d -> if (i == 0) d.including(now.temperature) else d }
        val today = days.firstOrNull() ?: return emptyList()
        fun span(c: Double) = "${unit.spaced(c)} · ${unit.other.spaced(c)}"
        fun degrees(dc: Double) = abs(if (unit == TempUnit.FAHRENHEIT) dc * 9 / 5 else dc).roundToInt()
        fun name(i: Int) = when (i) { 0 -> "today"; 1 -> "tomorrow"; else -> weekdayName(days[i].date) }
        fun at(i: Int, hour: Long) = days[i].date.atStartOfDay().plusHours(hour)
        fun dayIndex(t: LocalDateTime) = days.indexOfFirst { it.date == t.toLocalDate() }.takeIf { it >= 0 }
        val out = mutableListOf<Item>()

        // Rain or snow on the way, after a dry spell of at least 12 hours.
        val hourStart = now.time.withMinute(0).withSecond(0).withNano(0)
        val ahead = forecast.hours.filter { it.time > hourStart }.take(120)
        val soonWet = ahead.take(12).any { it.rainChance >= 50 } || now.code >= 51
        if (!soonWet) {
            ahead.drop(12).firstOrNull { it.rainChance >= 50 }?.let { wet ->
                dayIndex(wet.time)?.let { i ->
                    val snow = Condition.isSnow(wet.code)
                    val word = if (snow) "Snow" else if (Condition.isStorm(wet.code)) "Storms" else "Rain"
                    var reason = "${wet.rainChance}% chance"
                    val mm = days[i].precipitationSum
                    if (!snow && mm != null && mm >= 0.1) reason += " · about ${units.rain.text(mm)} that day"
                    out += Item("$word likely ${partOfDay(wet.time, today.date)}", reason, if (snow) Kind.SNOW else Kind.RAIN, days[i].date, wet.time, 1)
                }
            }
        }
        // A big swing in the high from one day to the next: 6 °C (about 11 °F) or more.
        (1 until minOf(days.size, 6)).firstOrNull { abs(days[it].high - days[it - 1].high) >= 6 }?.let { i ->
            val dc = days[i].high - days[i - 1].high
            out += Item("${if (dc > 0) "Much warmer" else "Much colder"} ${name(i)}",
                "High ${span(days[i].high)}, ${degrees(dc)}° ${if (dc > 0) "above" else "below"} the day before",
                if (dc > 0) Kind.WARMER else Kind.COLDER, days[i].date, at(i, 12), 2)
        }
        // Frost: the first hour at or below freezing in the next 60, when it isn't freezing now, with the
        // lowest reading of the 12 hours from then.
        if (now.temperature > 1) {
            val k = ahead.take(60).indexOfFirst { it.temperature <= 0 }
            if (k >= 0) dayIndex(ahead[k].time)?.let { i ->
                val low = ahead.subList(k, minOf(k + 12, ahead.size)).minOf { it.temperature }
                out += Item("Freezing ${partOfDay(ahead[k].time, today.date)}", "Low ${span(low)}", Kind.FROST, days[i].date, ahead[k].time, 3)
            }
        }
        // Strong gusts: 55 km/h (about 35 mph) or more.
        days.take(5).indexOfFirst { (it.gustMax ?: 0.0) >= 55 }.takeIf { it >= 0 }?.let { i ->
            val (main, other) = units.wind(days[i].gustMax!!)
            out += Item("Strong gusts ${name(i)}", "Gusts to $main${other?.let { " · $it" } ?: ""}", Kind.GUSTS, days[i].date, at(i, 12), 4)
        }
        // Very high UV today, while the sun is still up.
        val uv = today.uvIndex
        if (uv != null && uv >= 8 && now.isDay && now.time.hour < 15) {
            out += Item("${Meteo.uvLevel(uv)} UV today", "UV ${uv.roundHalfUp()} around midday. Use sun protection.",
                if (uv < 11) Kind.UV else Kind.EXTREME_UV, today.date, at(0, 12), 5)
        }
        // Today far from normal for the date: 5 °C (9 °F) or more.
        val normal = normals?.of(today.date)?.normalHigh
        if (normal != null && abs(today.high - normal) >= 5) {
            val dc = today.high - normal
            out += Item("Unusually ${if (dc > 0) "warm" else "cold"} today", "High ${degrees(dc)}° ${if (dc > 0) "above" else "below"} normal for the date",
                if (dc > 0) Kind.WARM else Kind.COLD, today.date, at(0, 12), 6)
        }
        return out.sortedWith(compareBy<Item>({ it.at }, { it.rank })).take(3)
    }

    /** "this afternoon", "tonight", "tomorrow morning", "Monday afternoon". */
    fun partOfDay(time: LocalDateTime, today: LocalDate): String {
        val hour = time.hour
        val part = if (hour < 5) "overnight" else if (hour < 12) "morning" else if (hour < 17) "afternoon" else "evening"
        if (time.toLocalDate() == today) return if (part == "evening" || part == "overnight") "tonight" else "this $part"
        val day = if (time.toLocalDate() == today.plusDays(1)) "tomorrow" else weekdayName(time.toLocalDate())
        return "$day ${if (part == "overnight") "night" else part}"
    }

    private fun weekdayName(date: LocalDate): String = date.format(DateTimeFormatter.ofPattern("EEEE", Locale.getDefault()))
}
