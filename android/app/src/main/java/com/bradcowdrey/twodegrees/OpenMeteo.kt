package com.bradcowdrey.twodegrees

import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.time.LocalDate
import java.time.LocalDateTime
import java.util.Locale

/** Open-Meteo: free, open source, no key. https://open-meteo.com */
object OpenMeteo {
    /** Swapped in unit tests. Returns the response body, or throws IOException. */
    @Volatile var fetch: (String) -> String = ::httpGet

    fun forecast(city: City): Forecast {
        val url = "https://api.open-meteo.com/v1/forecast" +
            "?latitude=${"%.4f".format(Locale.US, city.latitude)}&longitude=${"%.4f".format(Locale.US, city.longitude)}" +
            "&timezone=auto&forecast_days=11" +
            "&current=temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m,wind_direction_10m,is_day," +
            "pressure_msl,cloud_cover,wind_gusts_10m,visibility,precipitation" +
            "&hourly=temperature_2m,weather_code,precipitation_probability,is_day,precipitation,wind_speed_10m,wind_gusts_10m,cloud_cover_low,cloud_cover_mid,cloud_cover_high,visibility,wind_direction_10m" +
            "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,sunrise,sunset,uv_index_max," +
            "precipitation_sum,rain_sum,snowfall_sum,wind_speed_10m_max,wind_gusts_10m_max,wind_direction_10m_dominant" +
            "&minutely_15=precipitation&forecast_minutely_15=8"
        return decodeForecast(fetch(url))
    }

    /** Coordinates as Open-Meteo's other services take them. */
    internal fun coordinates(city: City) =
        "latitude=${"%.4f".format(Locale.US, city.latitude)}&longitude=${"%.4f".format(Locale.US, city.longitude)}"

    /** Open-Meteo's geocoder; with the internet out, the bundled city list (OfflineCities). */
    fun search(query: String): List<City> = try {
        searchOnline(query)
    } catch (e: IOException) {
        OfflineCities.search(query).ifEmpty { throw e }
    }

    private fun searchOnline(query: String): List<City> {
        val language = Locale.getDefault().language.ifEmpty { "en" }
        val body = fetch("https://geocoding-api.open-meteo.com/v1/search?name=${URLEncoder.encode(query, "UTF-8")}&count=8&language=$language")
        val results = JSONObject(body).optJSONArray("results") ?: return emptyList()
        return (0 until results.length()).map { i ->
            val p = results.getJSONObject(i)
            City(
                name = p.getString("name"),
                region = listOfNotNull(p.optStringOrNull("admin1"), p.optStringOrNull("country")).joinToString(", "),
                latitude = p.getDouble("latitude"),
                longitude = p.getDouble("longitude"),
            )
        }
    }

    /** Open-Meteo's forecast JSON → Forecast. Without a readable "now", every time shown would be wrong: refuse it. */
    fun decodeForecast(body: String, fetchedAt: Long = System.currentTimeMillis()): Forecast {
        val raw = JSONObject(body)
        val current = raw.getJSONObject("current")
        val now = Forecast.Now(
            time = dateTime(current.getString("time")) ?: throw IOException("Unreadable time"),
            temperature = current.getDouble("temperature_2m"),
            feelsLike = current.getDouble("apparent_temperature"),
            humidity = current.getDouble("relative_humidity_2m"),
            wind = current.getDouble("wind_speed_10m"),
            code = current.getInt("weather_code"),
            isDay = current.getInt("is_day") == 1,
            windDirection = current.optDoubleOrNull("wind_direction_10m"),
            pressure = current.optDoubleOrNull("pressure_msl"),
            cloudCover = current.optDoubleOrNull("cloud_cover"),
            gusts = current.optDoubleOrNull("wind_gusts_10m"),
            visibility = current.optDoubleOrNull("visibility"),
            precipitation = current.optDoubleOrNull("precipitation"),
        )
        val hourly = raw.getJSONObject("hourly")
        val hourTimes = hourly.getJSONArray("time")
        val hours = (0 until hourTimes.length()).mapNotNull { i ->
            val time = dateTime(hourTimes.getString(i)) ?: return@mapNotNull null
            val t = hourly.getJSONArray("temperature_2m").doubleOrNull(i) ?: return@mapNotNull null
            Forecast.Hour(
                time = time, temperature = t,
                code = hourly.getJSONArray("weather_code").intOrNull(i) ?: 3,
                rainChance = hourly.getJSONArray("precipitation_probability").intOrNull(i) ?: 0,
                isDay = (hourly.getJSONArray("is_day").intOrNull(i) ?: 1) == 1,
                precipitation = hourly.optJSONArray("precipitation")?.doubleOrNull(i),
                wind = hourly.optJSONArray("wind_speed_10m")?.doubleOrNull(i),
                gusts = hourly.optJSONArray("wind_gusts_10m")?.doubleOrNull(i),
                pressure = hourly.optJSONArray("pressure_msl")?.doubleOrNull(i),
                visibility = hourly.optJSONArray("visibility")?.doubleOrNull(i),
                cloudLow = hourly.optJSONArray("cloud_cover_low")?.doubleOrNull(i),
                cloudMid = hourly.optJSONArray("cloud_cover_mid")?.doubleOrNull(i),
                cloudHigh = hourly.optJSONArray("cloud_cover_high")?.doubleOrNull(i),
                windDirection = hourly.optJSONArray("wind_direction_10m")?.doubleOrNull(i),
            )
        }
        // The next two hours in 15-minute steps; a step with no value is left out.
        val steps = raw.optJSONObject("minutely_15")?.let { m ->
            val times = m.optJSONArray("time") ?: return@let emptyList()
            val mm = m.optJSONArray("precipitation") ?: return@let emptyList()
            (0 until times.length()).mapNotNull { i ->
                val time = times.stringOrNull(i)?.let(::dateTime) ?: return@mapNotNull null
                Forecast.Step(time, mm.doubleOrNull(i) ?: return@mapNotNull null)
            }
        } ?: emptyList()
        val daily = raw.getJSONObject("daily")
        val dayTimes = daily.getJSONArray("time")
        val days = (0 until dayTimes.length()).mapNotNull { i ->
            val date = runCatching { LocalDate.parse(dayTimes.getString(i)) }.getOrNull() ?: return@mapNotNull null
            val hi = daily.getJSONArray("temperature_2m_max").doubleOrNull(i) ?: return@mapNotNull null
            val lo = daily.getJSONArray("temperature_2m_min").doubleOrNull(i) ?: return@mapNotNull null
            Forecast.Day(
                date = date, code = daily.getJSONArray("weather_code").intOrNull(i) ?: 3, high = hi, low = lo,
                rainChance = daily.getJSONArray("precipitation_probability_max").intOrNull(i) ?: 0,
                sunrise = daily.optJSONArray("sunrise")?.stringOrNull(i)?.let(::dateTime),
                sunset = daily.optJSONArray("sunset")?.stringOrNull(i)?.let(::dateTime),
                uvIndex = daily.optJSONArray("uv_index_max")?.doubleOrNull(i),
                precipitationSum = daily.optJSONArray("precipitation_sum")?.doubleOrNull(i),
                rainSum = daily.optJSONArray("rain_sum")?.doubleOrNull(i),
                snowfallSum = daily.optJSONArray("snowfall_sum")?.doubleOrNull(i),
                windMax = daily.optJSONArray("wind_speed_10m_max")?.doubleOrNull(i),
                gustMax = daily.optJSONArray("wind_gusts_10m_max")?.doubleOrNull(i),
                windDirection = daily.optJSONArray("wind_direction_10m_dominant")?.doubleOrNull(i),
            )
        }
        return Forecast(now, hours, days, raw.optString("timezone", "GMT"), fetchedAt, steps)
    }

    /** "2026-10-17T14:00", the city's own wall-clock. */
    fun dateTime(text: String): LocalDateTime? = runCatching { LocalDateTime.parse(text) }.getOrNull()

    private fun httpGet(url: String): String = request(url, mapOf("User-Agent" to "TwoDegrees"))

    /** A GET with these headers: the body of a 200, else IOException. */
    internal fun request(url: String, headers: Map<String, String>): String {
        val connection = URL(url).openConnection() as HttpURLConnection
        connection.connectTimeout = 15_000
        connection.readTimeout = 30_000
        headers.forEach { (k, v) -> connection.setRequestProperty(k, v) }
        try {
            if (connection.responseCode != 200) throw IOException("HTTP ${connection.responseCode}")
            return connection.inputStream.bufferedReader().use { it.readText() }
        } finally {
            connection.disconnect()
        }
    }
}

// JSON helpers

internal fun JSONObject.optStringOrNull(key: String): String? =
    if (has(key) && !isNull(key)) getString(key).takeIf { it.isNotEmpty() } else null

internal fun JSONObject.optDoubleOrNull(key: String): Double? = if (has(key) && !isNull(key)) getDouble(key) else null

internal fun JSONArray.doubleOrNull(i: Int): Double? = if (i < length() && !isNull(i)) getDouble(i) else null
internal fun JSONArray.intOrNull(i: Int): Int? = if (i < length() && !isNull(i)) getInt(i) else null
internal fun JSONArray.stringOrNull(i: Int): String? = if (i < length() && !isNull(i)) getString(i) else null

/** Saved cities and forecasts, as JSON, for the app's preferences and the widgets. */
object Codec {
    fun city(c: City): JSONObject = JSONObject()
        .put("name", c.name).put("region", c.region).put("latitude", c.latitude).put("longitude", c.longitude)
        .put("isCurrent", c.isCurrent)

    fun city(o: JSONObject): City =
        City(o.getString("name"), o.optString("region"), o.getDouble("latitude"), o.getDouble("longitude"), o.optBoolean("isCurrent", false))

    fun cities(list: List<City>): String = JSONArray(list.map(::city)).toString()

    fun cities(text: String?): List<City>? = text?.let {
        runCatching { JSONArray(it).let { a -> (0 until a.length()).map { i -> city(a.getJSONObject(i)) } } }.getOrNull()
    }

    /**
     * A number as saved. Open-Meteo sends -0.0 for readings that round to zero; Android's org.json writes it as
     * "-0", which reads back as the integer 0, so it is kept as the text "-0.0" (getDouble reads text too).
     */
    internal fun num(value: Double): Any = if (value == 0.0 && 1 / value < 0) "-0.0" else value

    private fun JSONObject.putNum(key: String, value: Double): JSONObject = put(key, num(value))

    /** Optional numbers are left out when missing, so older saved forecasts (without them) read the same way.
     *  (Not named putOpt: JSONObject has a member of that name, which would be called instead.) */
    private fun JSONObject.putOptNum(key: String, value: Double?): JSONObject = if (value != null) putNum(key, value) else this

    fun forecast(f: Forecast): JSONObject = JSONObject()
        .put("now", JSONObject()
            .put("time", f.now.time.toString()).putNum("temperature", f.now.temperature).putNum("feelsLike", f.now.feelsLike)
            .putNum("humidity", f.now.humidity).putNum("wind", f.now.wind).put("code", f.now.code).put("isDay", f.now.isDay)
            .put("windDirection", f.now.windDirection?.let(::num) ?: JSONObject.NULL)
            .putOptNum("pressure", f.now.pressure).putOptNum("cloudCover", f.now.cloudCover).putOptNum("gusts", f.now.gusts)
            .putOptNum("visibility", f.now.visibility).putOptNum("precipitation", f.now.precipitation))
        .put("hours", JSONArray(f.hours.map {
            JSONObject().put("time", it.time.toString()).putNum("temperature", it.temperature).put("code", it.code)
                .put("rainChance", it.rainChance).put("isDay", it.isDay)
                .putOptNum("precipitation", it.precipitation).putOptNum("wind", it.wind).putOptNum("gusts", it.gusts)
                .putOptNum("pressure", it.pressure).putOptNum("visibility", it.visibility)
                .putOptNum("cloudLow", it.cloudLow).putOptNum("cloudMid", it.cloudMid).putOptNum("cloudHigh", it.cloudHigh).putOptNum("windDirection", it.windDirection)
        }))
        .put("days", JSONArray(f.days.map {
            JSONObject().put("date", it.date.toString()).put("code", it.code).putNum("high", it.high).putNum("low", it.low)
                .put("rainChance", it.rainChance).put("sunrise", it.sunrise?.toString() ?: JSONObject.NULL)
                .put("sunset", it.sunset?.toString() ?: JSONObject.NULL).put("uvIndex", it.uvIndex?.let(::num) ?: JSONObject.NULL)
                .putOptNum("precipitationSum", it.precipitationSum).putOptNum("rainSum", it.rainSum).putOptNum("snowfallSum", it.snowfallSum)
                .putOptNum("windMax", it.windMax).putOptNum("gustMax", it.gustMax).putOptNum("windDirection", it.windDirection)
        }))
        .put("steps", JSONArray(f.steps.map { JSONObject().put("time", it.time.toString()).putNum("precipitation", it.precipitation) }))
        .put("timeZone", f.timeZone).put("fetchedAt", f.fetchedAt)

    fun forecast(o: JSONObject): Forecast? = runCatching {
        val n = o.getJSONObject("now")
        val hours = o.getJSONArray("hours")
        val days = o.getJSONArray("days")
        val steps = o.optJSONArray("steps")
        Forecast(
            now = Forecast.Now(
                LocalDateTime.parse(n.getString("time")), n.getDouble("temperature"), n.getDouble("feelsLike"),
                n.getDouble("humidity"), n.getDouble("wind"), n.getInt("code"), n.getBoolean("isDay"), n.optDoubleOrNull("windDirection"),
                pressure = n.optDoubleOrNull("pressure"), cloudCover = n.optDoubleOrNull("cloudCover"), gusts = n.optDoubleOrNull("gusts"),
                visibility = n.optDoubleOrNull("visibility"), precipitation = n.optDoubleOrNull("precipitation"),
            ),
            hours = (0 until hours.length()).map { i ->
                val h = hours.getJSONObject(i)
                Forecast.Hour(
                    LocalDateTime.parse(h.getString("time")), h.getDouble("temperature"), h.getInt("code"), h.getInt("rainChance"), h.getBoolean("isDay"),
                    precipitation = h.optDoubleOrNull("precipitation"), wind = h.optDoubleOrNull("wind"), gusts = h.optDoubleOrNull("gusts"),
                    pressure = h.optDoubleOrNull("pressure"), visibility = h.optDoubleOrNull("visibility"),
                    cloudLow = h.optDoubleOrNull("cloudLow"), cloudMid = h.optDoubleOrNull("cloudMid"), cloudHigh = h.optDoubleOrNull("cloudHigh"),
                    windDirection = h.optDoubleOrNull("windDirection"),
                )
            },
            days = (0 until days.length()).map { i ->
                val d = days.getJSONObject(i)
                Forecast.Day(
                    LocalDate.parse(d.getString("date")), d.getInt("code"), d.getDouble("high"), d.getDouble("low"), d.getInt("rainChance"),
                    d.optStringOrNull("sunrise")?.let(LocalDateTime::parse), d.optStringOrNull("sunset")?.let(LocalDateTime::parse),
                    d.optDoubleOrNull("uvIndex"),
                    precipitationSum = d.optDoubleOrNull("precipitationSum"), rainSum = d.optDoubleOrNull("rainSum"),
                    snowfallSum = d.optDoubleOrNull("snowfallSum"), windMax = d.optDoubleOrNull("windMax"),
                    gustMax = d.optDoubleOrNull("gustMax"), windDirection = d.optDoubleOrNull("windDirection"),
                )
            },
            timeZone = o.optString("timeZone", "GMT"),
            fetchedAt = o.getLong("fetchedAt"),
            steps = steps?.let { a ->
                (0 until a.length()).map { i -> a.getJSONObject(i).let { Forecast.Step(LocalDateTime.parse(it.getString("time")), it.getDouble("precipitation")) } }
            } ?: emptyList(),
        )
    }.getOrNull()

    fun forecasts(map: Map<String, Forecast>): String = JSONObject().apply { map.forEach { (k, v) -> put(k, forecast(v)) } }.toString()

    fun forecasts(text: String?): Map<String, Forecast> = text?.let {
        runCatching {
            val o = JSONObject(it)
            o.keys().asSequence().mapNotNull { k -> forecast(o.getJSONObject(k))?.let { f -> k to f } }.toMap()
        }.getOrNull()
    } ?: emptyMap()
}
