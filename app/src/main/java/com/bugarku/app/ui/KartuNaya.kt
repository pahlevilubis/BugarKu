package com.bugarku.app.ui

import android.graphics.BitmapFactory
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.VolumeOff
import androidx.compose.material.icons.automirrored.rounded.VolumeUp
import androidx.compose.material.icons.rounded.PlayArrow
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.boundsInWindow
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import com.bugarku.app.data.Isi
import com.bugarku.app.data.Store
import com.bugarku.app.data.buatRencana
import com.bugarku.app.latihan.rememberPemandu
import com.bugarku.app.peraga.BingkaiLukisan
import com.bugarku.app.peraga.Mesin
import com.bugarku.app.peraga.Tampilan
import java.time.LocalDate
import kotlin.math.roundToInt
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** Gambar Naya yang hidup. Selama dimuat, atau di HP tanpa OpenGL ES 3.0, yang terlihat gambar diamnya. */
@Composable
fun NayaHidup(modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val gelap = LocalGelap.current
    val t = remember {
        Tampilan().apply {
            lukisan = true
            hemat = true
        }
    }
    var tampil by remember { mutableStateOf(false) }
    val pudar by animateFloatAsState(if (tampil) 0f else 1f, tween(260), label = "pudar")
    val diam by produceState<ImageBitmap?>(null) {
        value = withContext(Dispatchers.IO) {
            try {
                context.assets.open("naya/diam.webp").use { BitmapFactory.decodeStream(it) }?.asImageBitmap()
            } catch (_: Exception) {
                null
            }
        }
    }
    SideEffect {
        t.gelap = gelap
        Mesin.bangunkan(t)
    }
    Box(
        modifier.background(Color(0xFF8E979B)).onGloballyPositioned {
            // berhenti menggambar kalau kartunya sedang tergulir ke luar layar
            val terlihat = it.boundsInWindow().height > 1f
            if (t.jalan != terlihat) {
                t.jalan = terlihat
                Mesin.bangunkan(t)
            }
        }
    ) {
        LayarGl(t, buram = true, Modifier.fillMaxSize()) { tampil = it }
        val g = diam
        if (g != null && (pudar > 0.01f || Mesin.gagal)) {
            Canvas(Modifier.fillMaxSize().alpha(if (Mesin.gagal) 1f else pudar)) {
                val b = BingkaiLukisan(size.width.roundToInt(), size.height.roundToInt())
                val k = g.width / BingkaiLukisan.UKURAN_X
                drawImage(
                    g, IntOffset((b.x * k).roundToInt(), (b.y * k).roundToInt()), IntSize((b.w * k).roundToInt(), (b.h * k).roundToInt()),
                    dstSize = IntSize(size.width.roundToInt(), size.height.roundToInt()), filterQuality = FilterQuality.Medium,
                )
            }
        }
    }
}

/** Naya menyambut di Beranda. Ucapannya diketik seirama suaranya; ketuk orangnya untuk disemangati. */
@Composable
fun KartuNaya(aksi: Aksi, modifier: Modifier = Modifier) {
    val sapaan = remember(Store.riwayat.size) { Ucapan.beranda() }
    var ketukan by remember { mutableIntStateOf(0) }
    val kata = if (ketukan == 0) sapaan else Ucapan.ketuk(ketukan)
    val pemandu = rememberPemandu()
    var huruf by remember { mutableIntStateOf(0) }
    LaunchedEffect(kata) {
        huruf = 0
        var lama = kata.length * 26L
        if (ketukan > 0 && Store.suara) {
            pemandu().bicara(kata)
            pemandu().lama(kata).let { if (it > 0) lama = it * 9L / 10 }
        }
        val awal = withFrameNanos { it }
        while (huruf < kata.length) {
            val maju = withFrameNanos { (it - awal) / 1_000_000f }
            huruf = ((maju / lama) * kata.length).toInt().coerceIn(huruf, kata.length)
        }
    }
    val tinggi = (LocalConfiguration.current.screenHeightDp * 0.48f).coerceIn(340f, 440f).dp
    Box(modifier.fillMaxWidth().height(tinggi).clip(RoundedCornerShape(28.dp))) {
        NayaHidup(Modifier.fillMaxSize())
        Box(
            Modifier.fillMaxSize()
                .clickable(remember { MutableInteractionSource() }, indication = null, onClickLabel = "Semangati aku") { ketukan++ }
        )
        Icon(
            if (Store.suara) Icons.AutoMirrored.Rounded.VolumeUp else Icons.AutoMirrored.Rounded.VolumeOff, null, tint = Color.White,
            modifier = Modifier.align(Alignment.TopEnd).padding(12.dp).clip(CircleShape).background(Color(0x66101C30)).padding(8.dp).size(20.dp),
        )
        // bagian bawah digelapkan sedikit supaya kotak ucapannya menonjol
        Box(
            Modifier.align(Alignment.BottomCenter).fillMaxWidth().height(170.dp)
                .background(Brush.verticalGradient(listOf(Color(0x000A1628), Color(0x990A1628))))
        )
        KotakUcapan(kata, huruf, aksi, Modifier.align(Alignment.BottomCenter).padding(12.dp).widthIn(max = 460.dp).fillMaxWidth())
    }
}

/** Kotak ucapan bergaya novel visual, lengkap dengan ajakan latihan hari ini. */
@Composable
private fun KotakUcapan(kata: String, huruf: Int, aksi: Aksi, modifier: Modifier) {
    val gelap = LocalGelap.current
    val kategori = Isi.kategori[LocalDate.now().dayOfWeek.value % Isi.kategori.size]
    val sesi = Isi.sesiUntuk(kategori.id, Store.level)
    val tinta = if (gelap) Color(0xFFF1F5F9) else Color(0xFF14203A)
    Box(modifier) {
        Column(
            Modifier.padding(top = 14.dp).fillMaxWidth().clip(RoundedCornerShape(22.dp))
                .background(if (gelap) Color(0xEB1B2536) else Color(0xF2FFFFFF))
                .padding(start = 16.dp, end = 12.dp, top = 20.dp, bottom = 12.dp),
        ) {
            // seluruh kalimat sudah menempati ruangnya, yang belum diucapkan hanya belum terlihat
            Text(
                buildAnnotatedString {
                    append(kata.take(huruf))
                    withStyle(SpanStyle(color = Color.Transparent)) { append(kata.drop(huruf)) }
                },
                color = tinta, style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold, minLines = 2, maxLines = 3,
            )
            if (sesi != null) {
                val r = buatRencana(sesi, Store.level)
                Spacer(Modifier.height(6.dp))
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
                    Text(
                        "Hari ini: ${kategori.nama}", style = MaterialTheme.typography.labelLarge, maxLines = 1, overflow = TextOverflow.Ellipsis,
                        color = tinta.copy(alpha = 0.72f), modifier = Modifier.weight(1f),
                    )
                    Spacer(Modifier.width(8.dp))
                    Row(
                        Modifier.clip(CircleShape).background(GradasiApi).clickable { aksi.buka(Layar.DetailSesi(sesi.id)) }
                            .padding(start = 12.dp, end = 16.dp, top = 9.dp, bottom = 9.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(Icons.Rounded.PlayArrow, null, tint = Color.White, modifier = Modifier.size(20.dp))
                        Spacer(Modifier.width(4.dp))
                        Text("±${r.perkiraanMenit} menit", color = Color.White, fontWeight = FontWeight.Bold, maxLines = 1)
                    }
                }
            }
        }
        Text(
            "Naya", color = Color.White, style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.Bold,
            modifier = Modifier.padding(start = 14.dp).clip(CircleShape).background(Color(0xFF0F9E8E)).padding(horizontal = 14.dp, vertical = 4.dp),
        )
    }
}
