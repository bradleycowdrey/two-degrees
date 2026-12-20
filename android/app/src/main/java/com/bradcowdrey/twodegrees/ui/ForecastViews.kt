package com.bradcowdrey.twodegrees.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ShowChart
import androidx.compose.material.icons.filled.AcUnit
import androidx.compose.material.icons.filled.Air
import androidx.compose.material.icons.filled.AutoAwesome
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material.icons.filled.Thermostat
import androidx.compose.material.icons.filled.Umbrella
import androidx.compose.material.icons.filled.WaterDrop
import androidx.compose.material.icons.filled.WbSunny
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.bradcowdrey.twodegrees.Forecast
import com.bradcowdrey.twodegrees.ForecastView
import com.bradcowdrey.twodegrees.Highlights
import kotlin.math.cos
import kotlin.math.sin

/** Which view the hourly card and the 10-day list show. Shared by every city's page, and not saved: the app opens on temperatures. */
object ForecastViewState {
    var view by mutableStateOf(ForecastView.TEMPERATURE)
}

private val ForecastView.icon: ImageVector
    get() = when (this) {
        ForecastView.TEMPERATURE -> Icons.Filled.Thermostat
        ForecastView.RAIN -> Icons.Filled.WaterDrop
        ForecastView.WIND -> Icons.Filled.Air
    }

/** Temperature | Rain | Wind: a small capsule of three icons in the hourly card's title row. */
@Composable
fun ForecastViewSwitch() {
    val ui = LocalMetrics.current
    Row(
        Modifier.clip(CircleShape).background(Color.White.copy(alpha = 0.14f)).padding(ui.dp(2f)),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        ForecastView.entries.forEach { view ->
            val on = ForecastViewState.view == view
            Box(
                Modifier
                    .then(if (on) Modifier.shadow(1.5.dp, CircleShape) else Modifier)
                    .clip(CircleShape)
                    .background(if (on) Color.White else Color.Transparent)
                    .selectable(selected = on, role = Role.Tab) { ForecastViewState.view = view }
                    .semantics { contentDescription = view.label }
                    .padding(horizontal = ui.dp(9f), vertical = ui.dp(4f)),
                contentAlignment = Alignment.Center,
            ) {
                Icon(view.icon, null, tint = if (on) Color(0xFF15181E) else Color.White.copy(alpha = 0.7f), modifier = Modifier.size(ui.dp(15f)))
            }
        }
    }
}

/** An arrow the way the wind blows (where it comes from + 180°), in the wind tile's mint. A dot without a direction. */
@Composable
fun WindArrow(from: Double?, size: Dp, modifier: Modifier = Modifier) {
    val accent = Color(TileAccent.WIND)
    Canvas(modifier.size(size).clearAndSetSemantics {}) {
        val c = center
        if (from == null) {
            drawCircle(accent.copy(alpha = 0.6f), 2.dp.toPx(), c)
            return@Canvas
        }
        val a = Math.toRadians(from + 180)
        val dx = sin(a).toFloat()
        val dy = -cos(a).toFloat()
        val len = this.size.minDimension / 2 * 0.9f
        val tip = Offset(c.x + dx * len, c.y + dy * len)
        val tail = Offset(c.x - dx * len, c.y - dy * len)
        val head = len * 0.75f
        val stroke = 1.8.dp.toPx()
        drawLine(accent, tail, Offset(tip.x - dx * head * 0.5f, tip.y - dy * head * 0.5f), stroke, StrokeCap.Round)
        // The head: a filled triangle at the tip.
        val px = -dy
        val py = dx
        val back = Offset(tip.x - dx * head, tip.y - dy * head)
        val half = head * 0.55f
        drawPath(Path().apply {
            moveTo(tip.x, tip.y)
            lineTo(back.x + px * half, back.y + py * half)
            lineTo(back.x - px * half, back.y - py * half)
            close()
        }, accent)
    }
}

private val Highlights.Kind.icon: ImageVector
    get() = when (this) {
        Highlights.Kind.RAIN -> Icons.Filled.Umbrella
        Highlights.Kind.SNOW, Highlights.Kind.FROST -> Icons.Filled.AcUnit
        Highlights.Kind.WARMER, Highlights.Kind.COLDER -> Icons.Filled.Thermostat
        Highlights.Kind.GUSTS -> Icons.Filled.Air
        Highlights.Kind.UV, Highlights.Kind.EXTREME_UV -> Icons.Filled.WbSunny
        Highlights.Kind.WARM, Highlights.Kind.COLD -> Icons.AutoMirrored.Filled.ShowChart
    }

private val Highlights.Kind.accent: Long
    get() = when (this) {
        Highlights.Kind.RAIN -> 0xFF8DB4E2
        Highlights.Kind.SNOW -> 0xFFF4F7FB
        Highlights.Kind.WARMER -> 0xFFF28B62
        Highlights.Kind.COLDER, Highlights.Kind.COLD -> 0xFF8CC0F5
        Highlights.Kind.FROST -> 0xFFB4D2F0
        Highlights.Kind.GUSTS -> 0xFF9EDCC2
        Highlights.Kind.UV -> 0xFFE5604A
        Highlights.Kind.EXTREME_UV -> 0xFFB57BD0
        Highlights.Kind.WARM -> 0xFFF2A65A
    }

/** What's worth knowing in the next five days, a line each; each opens its day. Not shown at all when there's nothing to say. */
@Composable
fun HighlightsCard(items: List<Highlights.Item>, onDay: (Int) -> Unit, forecast: Forecast) {
    val ui = LocalMetrics.current
    Card("Highlights", Icons.Filled.AutoAwesome) {
        Column {
            items.forEachIndexed { index, item ->
                if (index > 0) HorizontalDivider(color = Color.White.copy(alpha = 0.2f))
                val day = forecast.days.take(10).indexOfFirst { it.date == item.day }
                Row(
                    Modifier.fillMaxWidth().heightIn(min = ui.dp(48f))
                        .clickable(enabled = day >= 0, onClickLabel = "Show the day") { onDay(day) }
                        .semantics(mergeDescendants = true) { contentDescription = "${item.title}. ${item.reason}." }
                        .padding(vertical = ui.dp(6f)),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(ui.dp(12f)),
                ) {
                    // A tinted round glyph, as on the web, iPhone and Mac.
                    Box(Modifier.size(ui.dp(30f)).clip(CircleShape).background(Color(item.kind.accent).copy(alpha = 0.18f)), contentAlignment = Alignment.Center) {
                        Icon(item.kind.icon, null, tint = Color(item.kind.accent), modifier = Modifier.size(ui.dp(16f)))
                    }
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(1.dp)) {
                        Text(item.title, style = ui.text(16f, FontWeight.SemiBold))
                        Text(item.reason, style = ui.text(13f), modifier = Modifier.alpha(0.7f))
                    }
                    Icon(Icons.Filled.ChevronRight, null, tint = Color.White.copy(alpha = 0.45f), modifier = Modifier.size(ui.dp(18f)))
                }
            }
        }
    }
}

