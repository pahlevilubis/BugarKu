package com.bugarku.app.ui

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.widget.Toast
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Accessibility
import androidx.compose.material.icons.rounded.Add
import androidx.compose.material.icons.rounded.CheckCircle
import androidx.compose.material.icons.rounded.ChevronLeft
import androidx.compose.material.icons.rounded.ChevronRight
import androidx.compose.material.icons.rounded.FitnessCenter
import androidx.compose.material.icons.rounded.Lightbulb
import androidx.compose.material.icons.rounded.PlayArrow
import androidx.compose.material.icons.rounded.PlayCircle
import androidx.compose.material.icons.rounded.Remove
import androidx.compose.material.icons.rounded.Replay
import androidx.compose.material.icons.rounded.SlowMotionVideo
import androidx.compose.material.icons.rounded.SwapHoriz
import androidx.compose.material.icons.rounded.Warning
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bugarku.app.data.Gerakan
import com.bugarku.app.data.Isi
import com.bugarku.app.data.ItemSesi
import com.bugarku.app.data.NAMA_LEVEL
import com.bugarku.app.data.Store
import com.bugarku.app.data.geserJumlah
import com.bugarku.app.data.jamMenit
import com.bugarku.app.data.jumlahItem
import com.bugarku.app.data.jumlahUntuk
import com.bugarku.app.data.rencanaSatu
import com.bugarku.app.peraga.Otot
import com.bugarku.app.peraga.Suasana
import kotlinx.coroutines.delay

val WarnaOtotUtama = Color(0xFFF2542D)
val WarnaOtotPendukung = Color(0xFFF5A623)

/**
 * Detail satu gerakan. Kalau dibuka dari sebuah sesi ([konteks] terisi), jumlahnya bisa diatur khusus
 * untuk sesi itu, gerakannya bisa diganti, dan bisa pindah ke gerakan sebelum/sesudahnya.
 */
@Composable
fun GerakanScreen(id: String, konteks: KonteksSesi?, aksi: Aksi) {
    val cs = MaterialTheme.colorScheme
    val sesi = konteks?.let { Isi.sesi(it.sesiId) }
    val isi = sesi?.let { Store.isiSesi(it) }.orEmpty()
    val urut = konteks?.indeks?.coerceIn(0, maxOf(0, isi.lastIndex)) ?: 0
    val item = isi.getOrNull(urut)
    val g = Isi.gerakan(item?.g ?: id)
    if (g == null) {
        Column(Modifier.fillMaxSize()) { BarAtas("Gerakan", aksi.kembali) }
        return
    }
    val bawaan = jumlahUntuk(g, g.n, Store.level, 1.0)
    val n: Int
    val diubah: Boolean
    if (item != null && konteks != null) {
        n = jumlahItem(g, item, Store.level, konteks.kali)
        diubah = item.tetap
    } else {
        n = Store.jumlahGerakan(g.id) ?: bawaan
        diubah = Store.jumlahGerakan(g.id) != null
    }

    fun aturJumlah(baru: Int?) {
        if (item != null && sesi != null) {
            val dasar = sesi.item.firstOrNull { it.g == g.id }?.n ?: g.n
            val ganti = if (baru == null) ItemSesi(g.id, dasar) else ItemSesi(g.id, baru, tetap = true)
            Store.ubahSesi(sesi, isi.mapIndexed { i, x -> if (i == urut) ganti else x })
        } else {
            Store.aturJumlahGerakan(g.id, baru)
        }
    }

    val kendali = rememberKendali()
    LaunchedEffect(g.id) { kendali.kembalikan() }
    val konfig = LocalConfiguration.current
    val mendatar = konfig.screenWidthDp > konfig.screenHeightDp && konfig.screenWidthDp >= 560

    val gambar: @Composable (Modifier) -> Unit = { m -> PeragaBerkendali(g, kendali, m) }
    val rincian: @Composable () -> Unit = {
        Rincian(g, n, diubah, onJumlah = { aturJumlah(it) }, onOtot = { o ->
            Store.aturModeOtot(true)
            kendali.arahkan(sudutOtot(o, g))
        })
    }

    Column(Modifier.fillMaxSize().background(cs.background)) {
        BarAtas(if (sesi != null) sesi.judul else Isi.namaKategori(g.kat), aksi.kembali)
        if (mendatar) {
            Row(Modifier.weight(1f).padding(horizontal = 16.dp), horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                gambar(Modifier.weight(1f).fillMaxHeight().padding(bottom = 12.dp))
                Column(Modifier.weight(1f).fillMaxHeight()) {
                    Column(
                        Modifier.weight(1f).verticalScroll(rememberScrollState()),
                        verticalArrangement = Arrangement.spacedBy(14.dp),
                    ) { rincian() }
                    BarBawah(g, n, konteks, isi.size, urut, aksi)
                }
            }
        } else {
            Box(Modifier.weight(1f)) {
                Tengah {
                    Column(Modifier.fillMaxSize()) {
                        // Peraga diam di atas supaya tetap terlihat sambil membaca langkahnya
                        gambar(
                            Modifier.fillMaxWidth().padding(horizontal = 16.dp)
                                .height((konfig.screenHeightDp * 0.40f).dp.coerceIn(220.dp, 460.dp))
                        )
                        Column(
                            Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 18.dp),
                            verticalArrangement = Arrangement.spacedBy(14.dp),
                        ) {
                            rincian()
                        }
                    }
                }
            }
            Tengah { BarBawah(g, n, konteks, isi.size, urut, aksi) }
        }
    }
}

/** Sudut pandang (derajat dari sudut bawaan gerakan) supaya otot [o] terlihat pada peraga berdiri. */
private fun sudutOtot(o: Otot, g: Gerakan): Float = when {
    g.id == GERAK_DIAM -> if (o.belakang) 170f else 20f
    // di gerakan lain sudut bawaannya sudah dipilih; cukup putar kalau ototnya di sisi belakang
    o.belakang && !g.utama.contains(o) -> 60f
    else -> 0f
}

/** Peraga 3D dengan tombol mode otot, gerak lambat, dan kembalikan sudut pandang. */
@Composable
fun PeragaBerkendali(
    g: Gerakan,
    kendali: KendaliPeraga,
    modifier: Modifier = Modifier,
    jalan: Boolean = true,
    sisi: Int = 0,
    suasana: Suasana = suasanaUntuk(g),
) {
    var lambat by rememberSaveable { mutableStateOf(false) }
    var petunjuk by rememberSaveable { mutableStateOf(!Store.tahuPutar) }
    LaunchedEffect(kendali.berubah) {
        if (kendali.berubah) {
            petunjuk = false
            Store.sudahTahuPutar()
        }
    }
    LaunchedEffect(Unit) {
        delay(9000)
        petunjuk = false
    }
    Box(modifier) {
        Peraga3D(
            g, Modifier.fillMaxSize(), kendali = kendali, jalan = jalan, kecepatan = if (lambat) 0.45f else 1f,
            modeOtot = Store.modeOtot, sisi = sisi, sudut = 26.dp, geserTegak = true, suasana = suasana,
        )
        Row(
            Modifier.align(Alignment.BottomStart).padding(10.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically,
        ) {
            TombolPeraga("Otot", Icons.Rounded.Accessibility, Store.modeOtot) { Store.aturModeOtot(!Store.modeOtot) }
            TombolPeraga("Lambat", Icons.Rounded.SlowMotionVideo, lambat) { lambat = !lambat }
            if (kendali.berubah) TombolPeraga("", Icons.Rounded.Replay, false, "Kembalikan sudut pandang") { kendali.kembalikan() }
        }
        if (petunjuk) {
            Text(
                "Geser untuk memutar",
                color = Color.White, style = MaterialTheme.typography.labelMedium,
                modifier = Modifier.align(Alignment.BottomCenter).padding(bottom = 58.dp).clip(CircleShape)
                    .background(Color.Black.copy(alpha = 0.45f)).padding(horizontal = 12.dp, vertical = 5.dp),
            )
        }
    }
}

@Composable
private fun TombolPeraga(teks: String, ikon: ImageVector, aktif: Boolean, ket: String? = null, onClick: () -> Unit) {
    val cs = MaterialTheme.colorScheme
    val latar = if (aktif) cs.primary else cs.surfaceContainerLowest.copy(alpha = 0.88f)
    val warna = if (aktif) cs.onPrimary else cs.onSurface
    Row(
        Modifier.clip(CircleShape).background(latar)
            .border(1.dp, if (aktif) cs.primary else cs.outlineVariant, CircleShape)
            .clickable(onClick = onClick).padding(horizontal = if (teks.isEmpty()) 9.dp else 12.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(ikon, ket ?: teks, tint = warna, modifier = Modifier.size(18.dp))
        if (teks.isNotEmpty()) {
            Spacer(Modifier.width(6.dp))
            Text(teks, color = warna, style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.SemiBold)
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun Rincian(g: Gerakan, n: Int, diubah: Boolean, onJumlah: (Int?) -> Unit, onOtot: (Otot) -> Unit) {
    val cs = MaterialTheme.colorScheme
    val context = LocalContext.current
    Spacer(Modifier.height(0.dp))
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(g.nama, style = MaterialTheme.typography.headlineMedium)
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Lencana(Isi.namaKategori(g.kat))
            Lencana(NAMA_LEVEL[(g.level - 1).coerceIn(0, 2)], cs.tertiaryContainer, cs.onTertiaryContainer)
            if (g.ringan) Lencana("Ramah lutut", cs.secondaryContainer, cs.onSecondaryContainer)
        }
    }

    Kartu(padding = 12.dp) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f).padding(start = 4.dp)) {
                Text(if (g.detik) "Durasi" else "Jumlah", style = MaterialTheme.typography.titleMedium)
                Text(
                    if (g.sisi) "tiap sisi" else if (g.detik) "menit:detik" else "kali",
                    style = MaterialTheme.typography.bodySmall, color = cs.onSurfaceVariant,
                )
            }
            PengaturJumlah(g, n, onJumlah)
        }
        if (diubah) {
            TextButton(onClick = { onJumlah(null) }) { Text("Kembalikan ke jumlah sesuai level") }
        }
    }

    Column {
        Text(
            if (g.kat == "regang") "Otot yang diregangkan" else "Otot yang bekerja",
            style = MaterialTheme.typography.titleMedium,
        )
        Spacer(Modifier.height(8.dp))
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            g.utama.forEach { ChipOtot(it, WarnaOtotUtama) { onOtot(it) } }
            g.pendukung.forEach { ChipOtot(it, WarnaOtotPendukung) { onOtot(it) } }
        }
        if (g.pendukung.isNotEmpty()) {
            Text(
                "Merah = otot utama, kuning = otot pendukung", style = MaterialTheme.typography.bodySmall,
                color = cs.onSurfaceVariant, modifier = Modifier.padding(top = 6.dp),
            )
        }
    }

    Bagian("Cara melakukan", Icons.Rounded.FitnessCenter) {
        g.langkah.forEachIndexed { i, t ->
            Row(Modifier.padding(vertical = 4.dp)) {
                Box(Modifier.size(28.dp).clip(CircleShape).background(cs.primary), contentAlignment = Alignment.Center) {
                    Text("${i + 1}", color = cs.onPrimary, fontWeight = FontWeight.Bold)
                }
                Spacer(Modifier.width(12.dp))
                Text(t, style = MaterialTheme.typography.bodyLarge, modifier = Modifier.weight(1f))
            }
        }
    }
    if (g.tips.isNotEmpty()) {
        Bagian("Tips", Icons.Rounded.Lightbulb) { g.tips.forEach { Poin(it, Icons.Rounded.CheckCircle, cs.secondary) } }
    }
    if (g.salah.isNotEmpty()) {
        Bagian("Hindari", Icons.Rounded.Warning) { g.salah.forEach { Poin(it, Icons.Rounded.Warning, cs.error) } }
    }
    if (g.mudah.isNotBlank()) {
        Kartu(warna = cs.secondaryContainer) {
            Text("Terlalu berat?", style = MaterialTheme.typography.titleMedium, color = cs.onSecondaryContainer)
            Text(g.mudah, style = MaterialTheme.typography.bodyLarge, color = cs.onSecondaryContainer)
        }
    }
    Kartu(onClick = { bukaVideo(context, g) }) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(Icons.Rounded.PlayCircle, null, tint = cs.primary, modifier = Modifier.size(34.dp))
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text("Lihat contoh video", style = MaterialTheme.typography.titleMedium)
                Text("Membuka YouTube (perlu internet)", style = MaterialTheme.typography.bodySmall, color = cs.onSurfaceVariant)
            }
            Icon(Icons.Rounded.ChevronRight, null, tint = cs.onSurfaceVariant)
        }
    }
    Spacer(Modifier.height(8.dp))
}

/** Tombol − jumlah +. */
@Composable
fun PengaturJumlah(g: Gerakan, n: Int, onJumlah: (Int) -> Unit, kecil: Boolean = false) {
    val cs = MaterialTheme.colorScheme
    val ukuran = if (kecil) 36.dp else 46.dp
    Row(verticalAlignment = Alignment.CenterVertically) {
        TombolBundar(Icons.Rounded.Remove, "Kurangi", ukuran) { onJumlah(geserJumlah(g, n, -1)) }
        Text(
            if (g.detik) jamMenit(n) else "$n",
            style = if (kecil) MaterialTheme.typography.titleMedium else MaterialTheme.typography.headlineSmall,
            fontWeight = FontWeight.Bold, textAlign = TextAlign.Center, color = cs.onSurface, maxLines = 1,
            modifier = Modifier.width(if (kecil) 58.dp else 88.dp),
        )
        TombolBundar(Icons.Rounded.Add, "Tambah", ukuran) { onJumlah(geserJumlah(g, n, 1)) }
    }
}

@Composable
fun TombolBundar(ikon: ImageVector, ket: String, ukuran: androidx.compose.ui.unit.Dp = 46.dp, aktif: Boolean = true, onClick: () -> Unit) {
    val cs = MaterialTheme.colorScheme
    Box(
        Modifier.size(ukuran).clip(CircleShape).background(cs.surfaceContainerHigh).clickable(enabled = aktif, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) { Icon(ikon, ket, tint = if (aktif) cs.primary else cs.outlineVariant, modifier = Modifier.size(ukuran * 0.52f)) }
}

@Composable
fun ChipOtot(o: Otot, warna: Color, aktif: Boolean = false, onClick: () -> Unit) {
    val cs = MaterialTheme.colorScheme
    Row(
        Modifier.clip(CircleShape).background(if (aktif) cs.primaryContainer else cs.surfaceContainer)
            .border(1.dp, if (aktif) cs.primary else cs.outlineVariant, CircleShape)
            .clickable(onClick = onClick).padding(horizontal = 12.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Box(Modifier.size(10.dp).clip(CircleShape).background(warna))
        Spacer(Modifier.width(8.dp))
        Text(o.nama, style = MaterialTheme.typography.labelLarge, color = if (aktif) cs.onPrimaryContainer else cs.onSurface)
    }
}

@Composable
private fun BarBawah(g: Gerakan, n: Int, konteks: KonteksSesi?, banyak: Int, urut: Int, aksi: Aksi) {
    val cs = MaterialTheme.colorScheme
    Box(Modifier.navigationBarsPadding().padding(horizontal = 18.dp, vertical = 10.dp)) {
        if (konteks == null) {
            TombolBesar(
                "Coba gerakan ini", ikon = Icons.Rounded.PlayArrow,
                onClick = { aksi.buka(Layar.Main(rencanaSatu(g, n))) },
            )
        } else {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                TombolBundar(Icons.Rounded.ChevronLeft, "Gerakan sebelumnya", 54.dp, aktif = urut > 0) { konteks.indeks = urut - 1 }
                Text(
                    "${urut + 1}/$banyak", style = MaterialTheme.typography.titleMedium, textAlign = TextAlign.Center,
                    modifier = Modifier.width(48.dp),
                )
                TombolBundar(Icons.Rounded.ChevronRight, "Gerakan berikutnya", 54.dp, aktif = urut < banyak - 1) { konteks.indeks = urut + 1 }
                Row(
                    Modifier.weight(1f).height(54.dp).clip(CircleShape).background(cs.primaryContainer)
                        .clickable { aksi.buka(Layar.PilihGerakan(konteks.sesiId, urut)) },
                    horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(Icons.Rounded.SwapHoriz, null, tint = cs.onPrimaryContainer)
                    Spacer(Modifier.width(8.dp))
                    Text("Ganti gerakan", color = cs.onPrimaryContainer, fontWeight = FontWeight.Bold, fontSize = 16.sp, maxLines = 1)
                }
            }
        }
    }
}

/** Buka pencarian YouTube. BugarKu sendiri tidak memakai internet. */
private fun bukaVideo(context: Context, g: Gerakan) {
    val cari = "cara " + g.nama + if (g.kat == "regang") "" else " yang benar"
    val i = Intent(Intent.ACTION_VIEW, Uri.parse("https://www.youtube.com/results?search_query=" + Uri.encode(cari)))
        .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    try {
        context.startActivity(i)
    } catch (_: Exception) {
        Toast.makeText(context, "Tidak ada aplikasi untuk membuka video", Toast.LENGTH_LONG).show()
    }
}

@Composable
private fun Bagian(judul: String, ikon: ImageVector, isi: @Composable () -> Unit) {
    Kartu {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(ikon, null, tint = MaterialTheme.colorScheme.primary)
            Spacer(Modifier.width(8.dp))
            Text(judul, style = MaterialTheme.typography.titleMedium)
        }
        Spacer(Modifier.height(8.dp))
        isi()
    }
}

@Composable
fun Poin(teks: String, ikon: ImageVector, warna: Color) {
    Row(Modifier.padding(vertical = 3.dp)) {
        Icon(ikon, null, tint = warna, modifier = Modifier.size(20.dp).padding(top = 2.dp))
        Spacer(Modifier.width(10.dp))
        Text(teks, style = MaterialTheme.typography.bodyLarge, modifier = Modifier.weight(1f))
    }
}
