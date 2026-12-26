package com.bugarku.app.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.bugarku.app.data.Gerakan
import com.bugarku.app.data.Store
import java.time.LocalTime
import kotlin.math.cos
import kotlin.math.sin
import kotlin.random.Random

/** Nilai otot kosong untuk gerakan yang bukan latihan (menyapa, minum, bersorak). */
val TANPA_OTOT = FloatArray(16)

/**
 * Kata-kata peraga di berbagai saat. Semua kalimat di daftar-daftar ini juga direkam dalam suara Naya:
 * setelah mengubahnya, rekam ulang dengan tools/suara (cek_data.py akan mengingatkan kalau ada yang belum direkam).
 */
object Ucapan {
    // Aba-aba yang sering terdengar punya beberapa versi, supaya tidak seperti rekaman yang diulang
    private val MULAI = listOf("Oke, mulai!", "Ayo, mulai!", "Yuk, kita mulai!")
    private val MULAI_SISI = listOf("Mulai dari sisi kanan, ya!", "Sisi kanan dulu, ya!")
    private val GANTI_SISI = listOf("Ganti sisi, ya!", "Sekarang sisi satunya!")
    private val SEPULUH = listOf("Sepuluh detik lagi!", "Tinggal sepuluh detik, ayo!")
    private val LATIHAN = listOf(
        "Bagus, pertahankan!",
        "Ayo, kamu bisa!",
        "Keren! Napasnya dijaga, ya.",
        "Nah, gitu dong. Kuat banget kamu!",
        "Sedikit lagi, jangan berhenti!",
        "Pelan tapi benar, itu yang penting.",
        "Aku suka semangatmu hari ini!",
        "Kuat! Lanjut terus!",
        "Perutnya dikencangkan, ya.",
        "Keringatan begini, kamu malah makin ganteng.",
        "Ayo dong, semangat!",
        "Makin berkeringat, kamu makin keren.",
        "Semangat! Keringat hari ini, sehat besok.",
        "Aku temani sampai selesai, ya.",
        "Bahunya rileks, napas tetap jalan.",
        "Rasakan ototnya bekerja. Enak, kan?",
        "Mantap! Kamu lebih kuat dari kemarin.",
        "Nah, begitu. Kamu makin kuat, ya.",
        "Jangan menyerah dulu, aku masih di sini.",
    )
    /** Untuk gerakan yang ditahan diam. */
    private val TAHAN = listOf(
        "Tahan di situ, ya. Bagus sekali.",
        "Tetap tenang, napasnya jangan ditahan.",
        "Kencangkan perutnya. Nah, begitu.",
        "Jangan turun dulu. Kamu kuat, kok.",
        "Bagus, pertahankan!",
        "Aku temani sampai selesai, ya.",
    )
    private val PEREGANGAN = listOf(
        "Tarik napas pelan, lalu hembuskan.",
        "Rasakan tarikannya, jangan dipaksa.",
        "Lemaskan bahunya. Nah, begitu.",
        "Santai saja, napasnya jangan ditahan.",
        "Enak, kan? Tahan sebentar lagi.",
        "Pelan-pelan, nikmati regangannya.",
    )
    private val ISTIRAHAT = listOf(
        "Minum dulu, ya. Kamu hebat!",
        "Atur napas. Sebentar lagi lanjut!",
        "Capek itu tandanya badanmu bekerja.",
        "Napas pelan-pelan. Aku tunggu, ya.",
        "Seteguk air dulu, lalu kita gas lagi!",
        "Goyangkan tangan dan kaki, biar rileks.",
        "Istirahat dulu. Keringatmu keren, lho.",
    )
    private val SELESAI = listOf(
        "Selesai! Kamu keren banget!",
        "Hebat! Besok kita latihan lagi, ya.",
        "Hebat banget kamu hari ini. Aku kagum!",
        "Mantap! Jangan lupa minum yang cukup.",
        "Yeay, beres! Aku bangga sama kamu.",
        "Besok temani aku lagi, ya? Janji, lho!",
        "Selesai! Besok ketemu aku lagi, ya?",
    )
    private val KETUK = listOf(
        "Ayo, kita mulai!",
        "Semangat! Aku temani, ya.",
        "Akhirnya kamu datang juga!",
        "Hai! Kangen olahraga, ya?",
        "Aku tungguin dari tadi, lho.",
        "Lima menit saja sudah berarti.",
        "Aku sudah siap. Kamu?",
        "Badan sehat, hati senang!",
        "Pilih satu latihan, yuk!",
    )
    /** Perkenalan, dipakai juga sebagai contoh suara di menu Atur. */
    const val KENALAN = "Hai, aku Naya. Keringatan bareng, yuk?"

    private val DIAM = setOf("plank", "plank_samping", "wall_sit")

    fun mulai(g: Gerakan): String = (if (g.sisi && g.detik) MULAI_SISI else MULAI).random()
    fun gantiSisi(): String = GANTI_SISI.random()
    fun sepuluhDetik(): String = SEPULUH.random()

    fun latihan(g: Gerakan, ke: Int): String = when {
        g.kat == "regang" -> PEREGANGAN
        g.id in DIAM -> TAHAN
        else -> LATIHAN
    }.let { it[ke.mod(it.size)] }

    fun istirahat(ke: Int): String = ISTIRAHAT[ke.mod(ISTIRAHAT.size)]
    fun selesai(): String = SELESAI[Store.riwayat.size.mod(SELESAI.size)]
    fun ketuk(ke: Int): String = if (Store.peraga == "naya" && ke == 1) KENALAN else KETUK[ke.mod(KETUK.size)]

    /** Sapaan di Beranda, tergantung sudah latihan atau belum, runtutan hari, dan jam. */
    fun beranda(): String {
        val runtut = Store.runtutan()
        if (Store.sudahLatihanHariIni()) {
            return if (runtut >= 2) "Keren, sudah $runtut hari beruntun! Istirahat yang cukup, ya." else "Hari ini sudah latihan. Keren! Besok lagi, ya."
        }
        if (runtut >= 2) return "Sudah $runtut hari beruntun. Jangan putus hari ini, yuk!"
        val j = LocalTime.now().hour
        return when {
            j < 4 -> "Belum tidur? Regangan ringan saja, lalu istirahat, ya."
            j < 11 -> "Pagi! Gerak lima menit dulu, yuk?"
            j < 15 -> "Mulai ngantuk? Yuk, gerak sebentar!"
            j < 18 -> "Sore begini enak buat keringatan!"
            else -> "Belum telat, kok. Gerak ringan dulu, yuk!"
        }
    }
}

/** Balon ucapan peraga; sudut kanan bawahnya lancip mengarah ke yang bicara. */
@Composable
fun Balon(teks: String, modifier: Modifier = Modifier) {
    val gelap = LocalGelap.current
    val bentuk = RoundedCornerShape(topStart = 18.dp, topEnd = 18.dp, bottomStart = 18.dp, bottomEnd = 4.dp)
    Text(
        teks,
        style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold,
        color = if (gelap) Color(0xFFF1F5F9) else Color(0xFF1B2540),
        modifier = modifier.clip(bentuk).background(if (gelap) Color(0xE6263042) else Color(0xF2FFFFFF))
            .padding(horizontal = 14.dp, vertical = 10.dp),
    )
}

private class Butir(val x: Float, val mulai: Float, val laju: Float, val ayun: Float, val fase: Float, val putar: Float, val uk: Float, val warna: Color)

/** Hujan kertas warna-warni selama beberapa detik. */
@Composable
fun Konfeti(modifier: Modifier = Modifier) {
    val butir = remember {
        val warna = listOf(0xFFFF7A3D, 0xFFFFC145, 0xFF2CC7A8, 0xFF4C8DF6, 0xFFF25C8A, 0xFF9B7BEA).map { Color(it) }
        List(90) {
            Butir(
                Random.nextFloat(), Random.nextFloat() * 1.8f, 0.26f + Random.nextFloat() * 0.22f, 0.015f + Random.nextFloat() * 0.03f,
                Random.nextFloat() * 6.28f, 90f + Random.nextFloat() * 260f, 0.7f + Random.nextFloat() * 0.6f, warna[it % warna.size],
            )
        }
    }
    var t by remember { mutableFloatStateOf(0f) }
    LaunchedEffect(Unit) {
        val awal = withFrameNanos { it }
        while (t < 7f) t = withFrameNanos { (it - awal) / 1_000_000_000f }
    }
    if (t >= 7f) return
    Canvas(modifier) {
        val s = 9.dp.toPx()
        for (b in butir) {
            val u = t - b.mulai
            if (u < 0f) continue
            val y = -0.05f + u * b.laju
            if (y > 1.05f) continue
            val p = Offset((b.x + b.ayun * sin(b.fase + u * 3.1f)) * size.width, y * size.height)
            // lembaran yang berputar: lebarnya menyempit dan melebar
            val l = s * b.uk * (0.35f + 0.65f * kotlin.math.abs(cos(b.fase + u * 4.3f)))
            rotate(b.putar * u, p) {
                drawRect(b.warna, Offset(p.x - l / 2f, p.y - s * b.uk * 0.75f), Size(l, s * b.uk * 1.5f), alpha = (7f - t).coerceIn(0f, 1f))
            }
        }
    }
}
