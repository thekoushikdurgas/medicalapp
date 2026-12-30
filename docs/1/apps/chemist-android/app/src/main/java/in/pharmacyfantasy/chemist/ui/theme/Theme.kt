package `in`.pharmacyfantasy.chemist.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

val EmeraldPrimary = Color(0xFF047857)
val EmeraldDarkPrimary = Color(0xFF10B981)
val SlateBackground = Color(0xFFF8FAFC)
val SlateSurface = Color(0xFFFFFFFF)
val SlateInk = Color(0xFF0F172A)
val SlateMuted = Color(0xFF64748B)
val DarkCanvas = Color(0xFF0B1120)
val DarkCard = Color(0xFF1E293B)

private val LightColors = lightColorScheme(
    primary = EmeraldPrimary,
    onPrimary = Color.White,
    background = SlateBackground,
    surface = SlateSurface,
    onBackground = SlateInk,
    onSurface = SlateInk,
)

private val DarkColors = darkColorScheme(
    primary = EmeraldDarkPrimary,
    onPrimary = Color(0xFF022C22),
    background = DarkCanvas,
    surface = DarkCard,
    onBackground = Color(0xFFF8FAFC),
    onSurface = Color(0xFFF8FAFC),
)

@Composable
fun PharmacyFantasyTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit,
) {
    MaterialTheme(
        colorScheme = if (darkTheme) DarkColors else LightColors,
        content = content,
    )
}
