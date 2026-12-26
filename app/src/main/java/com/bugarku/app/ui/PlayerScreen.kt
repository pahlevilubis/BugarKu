package com.bugarku.app.ui

import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Check
import androidx.compose.material.icons.rounded.Close
import androidx.compose.material.icons.rounded.Pause
import androidx.compose.material.icons.rounded.PlayArrow
import androidx.compose.material.icons.rounded.SkipNext
import androidx.compose.material.icons.rounded.SkipPrevious
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableDoubleStateOf
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bugarku.app.data.Catatan
import com.bugarku.app.data.Isi
import com.bugarku.app.data.Langkah
import com.bugarku.app.data.Rencana
import com.bugarku.app.data.Store
import com.bugarku.app.data.jamMenit
import com.bugarku.app.latihan.Pemandu
import com.bugarku.app.peraga.Suasana
import java.time.LocalDate
import kotlin.math.ceil
import kotlin.math.roundToInt
import kotlin.random.Random
import kotlinx.coroutines.delay

private enum class Fase { BERSIAP, KERJA, ISTIRAHAT, SELESAI }

/** "90 detik" -> "1 menit", "30 detik". */
private fun ucapWaktu(detik: Int): List<String> = buildList {
    if (detik >= 60) add("${detik / 60} menit")
    if (detik < 60 || detik % 60 > 0) add("${detik % 60} detik")
}

/** Lama istirahat yang direkam sebagai satu kalimat utuh (REHAT di tools/suara/naskah.py). */
private val LAMA_REHAT = setOf(10, 15, 20, 30, 40, 45, 60)

/** Jumlah satu langkah dalam potongan yang ada rekamannya (lihat tools/suara/naskah.py). */
private fun ucapJumlah(l: Langkah): List<String> {
    val jumlah = when {
        l.g.detik -> ucapWaktu(l.n)
        l.n <= 50 || l.n % 10 == 0 -> listOf("${l.n} kali")
        else -> listOf("${l.n / 10 * 10}", "${l.n % 10} kali")
    }
    if (!l.g.sisi) return jumlah
    val rapat = jumlah.size == 1 && l.n in (if (l.g.detik) 10..45 else 3..20)
    return if (rapat) listOf("${jumlah[0]} tiap sisi") else jumlah + "tiap sisi"
}

private fun List<String>.akhiri(tanda: String): Array<String> = (dropLast(1) + (last() + tanda)).toTypedArray()

private fun lamaKerja(l: Langkah): Int = if (l.g.detik) l.n * (if (l.g.sisi) 2 else 1) else 0

@Composable
fun PlayerScreen(r: Rencana, onTutup: () -> Unit) {
    val context = LocalContext.current
    val cs = MaterialTheme.colorScheme
    val pemandu = remember { Pemandu(context) }
    DisposableEffect(Unit) { onDispose { pemandu.tutup() } }
    val view = LocalView.current
    DisposableEffect(Unit) {
        view.keepScreenOn = true
        onDispose { view.keepScreenOn = false }
    }
    if (r.langkah.isEmpty()) {
        LaunchedEffect(Unit) { onTutup() }
        return
    }

    var fase by remember { mutableStateOf(Fase.BERSIAP) }
    var idx by remember { mutableIntStateOf(0) }
    var sisa by remember { mutableFloatStateOf(Store.bersiap.toFloat()) }
    var totalFase by remember { mutableFloatStateOf(Store.bersiap.toFloat()) }
    var berjalan by remember { mutableFloatStateOf(0f) }
    var jeda by remember { mutableStateOf(false) }
    var totalAktif by remember { mutableFloatStateOf(0f) }
    var kkal by remember { mutableDoubleStateOf(0.0) }
    var selesaiN by remember { mutableIntStateOf(0) }
    var tanyaKeluar by remember { mutableStateOf(false) }
    var tersimpan by remember { mutableStateOf(false) }

    val pujian = remember { Ucapan.selesai() }
    val langkah = r.langkah[idx.coerceIn(0, r.langkah.lastIndex)]
    val kendali = rememberKendali()
    LaunchedEffect(langkah.g.id) { kendali.kembalikan() }

    fun mulaiKerja(i: Int) {
        idx = i.coerceIn(0, r.langkah.lastIndex)
        val l = r.langkah[idx]
        val lama = lamaKerja(l).toFloat()
        sisa = lama
        totalFase = lama
        berjalan = 0f
        fase = Fase.KERJA
    }

    fun selesaiLangkah(dihitung: Boolean) {
        if (dihitung) selesaiN++
        if (idx >= r.langkah.lastIndex) {
            fase = Fase.SELESAI
            return
        }
        val berikut = r.langkah[idx + 1]
        val kini = r.langkah[idx]
        val rehat = if (berikut.putaran != kini.putaran) r.istirahatPutaran else r.istirahat
        if (rehat <= 0) {
            mulaiKerja(idx + 1)
        } else {
            idx += 1
            sisa = rehat.toFloat()
            totalFase = rehat.toFloat()
            berjalan = 0f
            fase = Fase.ISTIRAHAT
        }
    }

    // Suara pemandu setiap pergantian fase
    LaunchedEffect(fase, idx) {
        val l = r.langkah[idx]
        when (fase) {
            Fase.BERSIAP -> {
                delay(400) // biarkan layarnya tampil dulu
                val ajakan = "Siap-siap, ya. Kita mulai dengan ${l.g.nama}."
                // waktu bersiap yang pendek hanya cukup untuk menyebut gerakannya
                if (Store.bersiap >= 8) pemandu.bicara(ajakan, *ucapJumlah(l).akhiri(".")) else pemandu.bicara(ajakan)
            }
            Fase.KERJA -> {
                pemandu.bip()
                pemandu.bicara(Ucapan.mulai(l.g))
            }
            Fase.ISTIRAHAT -> {
                val lama = totalFase.roundToInt()
                // istirahat yang sangat pendek (peregangan) langsung ke gerakan berikutnya
                val rehat = when (lama) {
                    in 0..7 -> emptyArray<String>()
                    in LAMA_REHAT -> arrayOf("Istirahat dulu, ${ucapWaktu(lama).single()}.")
                    else -> arrayOf("Istirahat dulu.", *ucapWaktu(lama).akhiri("."))
                }
                pemandu.bicara(*rehat, "Habis ini, ${l.g.nama}, ya.", *ucapJumlah(l).akhiri("."))
                // yang di balon ikut diucapkan, asal tidak menabrak hitungan mundur
                if (Store.semangat && lama >= 15) pemandu.bicara(Ucapan.istirahat(idx + 1), antre = true)
            }
            Fase.SELESAI -> {
                pemandu.bip()
                when {
                    !Store.semangat -> pemandu.bicara("Latihan selesai.", "Kerja bagus!")
                    pujian.startsWith("Selesai") -> pemandu.bicara(pujian)
                    else -> pemandu.bicara("Latihan selesai.", pujian)
                }
            }
        }
    }

    // Kata penyemangat di tengah gerakan: pertama setelah beberapa detik, lalu berselang
    var ucapan by remember { mutableStateOf<String?>(null) }
    var ucapanKe by remember { mutableIntStateOf(Random.nextInt(1000)) }
    LaunchedEffect(fase, idx, jeda) {
        ucapan = null
        if (!Store.semangat || fase != Fase.KERJA || jeda) return@LaunchedEffect
        val g = r.langkah[idx].g
        delay(if (g.detik && totalFase < 30f) 4500 else 7000)
        while (true) {
            val kata = Ucapan.latihan(g, ucapanKe)
            // harus selesai diucapkan sebelum aba-aba berikutnya: ganti sisi, sepuluh detik lagi, atau hitungan mundur
            val tengah = totalFase / 2f
            val batas = when {
                g.sisi && sisa > tengah -> tengah
                totalFase >= 30f && sisa > 10f -> 10f
                else -> 3.2f
            }
            if (!g.detik || sisa - maxOf(2.5f, pemandu.lama(kata) / 1000f) - 0.4f > batas) {
                ucapanKe++
                ucapan = kata
                pemandu.bicara(kata, antre = true)
                delay(maxOf(3600L, pemandu.lama(kata) + 500L))
                ucapan = null
                delay(10500)
            } else {
                delay(1000)
            }
        }
    }

    // Jam latihan
    LaunchedEffect(fase, idx, jeda) {
        if (jeda || fase == Fase.SELESAI) return@LaunchedEffect
        var lalu = System.nanoTime()
        while (true) {
            delay(100)
            val kini = System.nanoTime()
            val dt = (kini - lalu) / 1_000_000_000f
            lalu = kini
            totalAktif += dt
            berjalan += dt
            val l = r.langkah[idx]
            val met = if (fase == Fase.KERJA) l.g.met else 1.5
            kkal += met * Store.berat * dt / 3600.0
            val hitungMundur = fase != Fase.KERJA || l.g.detik
            if (!hitungMundur) continue
            val sebelum = sisa
            sisa -= dt
            val detikSebelum = ceil(sebelum).toInt()
            val detikSesudah = ceil(sisa).toInt()
            if (detikSesudah < detikSebelum && detikSesudah in 1..3) pemandu.hitung(detikSesudah)
            if (fase == Fase.KERJA && l.g.sisi) {
                val tengah = totalFase / 2f
                if (sebelum > tengah && sisa <= tengah) {
                    pemandu.bip()
                    pemandu.bicara(Ucapan.gantiSisi())
                }
            }
            if (fase == Fase.KERJA && totalFase >= 30f && sebelum > 10f && sisa <= 10f) {
                pemandu.bicara(Ucapan.sepuluhDetik())
            }
            if (sisa <= 0f) {
                when (fase) {
                    Fase.BERSIAP, Fase.ISTIRAHAT -> mulaiKerja(idx)
                    Fase.KERJA -> selesaiLangkah(true)
                    Fase.SELESAI -> Unit
                }
                break
            }
        }
    }

    // Simpan ke riwayat saat selesai
    LaunchedEffect(fase) {
        if (fase == Fase.SELESAI && !tersimpan) {
            tersimpan = true
            if (totalAktif >= 10f) {
                Store.catatLatihan(
                    Catatan(
                        waktu = System.currentTimeMillis(),
                        tanggal = LocalDate.now().toString(),
                        judul = r.judul,
                        sesiId = r.sesiId,
                        detik = totalAktif.roundToInt(),
                        kalori = kkal.roundToInt(),
                        gerakan = selesaiN,
                    )
                )
            }
            val pid = r.programId
            val h = r.hariKe
            if (pid != null && h != null) {
                Store.tandaiHari(pid, h)
                if (Store.programAktif.isEmpty()) Store.mulaiProgram(pid)
            }
        }
    }

    BackHandler {
        if (fase == Fase.SELESAI) {
            onTutup()
        } else {
            tanyaKeluar = true
        }
    }

    if (tanyaKeluar) {
        AlertDialog(
            onDismissRequest = { tanyaKeluar = false },
            title = { Text("Akhiri latihan?") },
            text = { Text("Latihan yang belum selesai tidak dicatat di riwayat.") },
            confirmButton = { TextButton(onClick = { tanyaKeluar = false; onTutup() }) { Text("Keluar") } },
            dismissButton = { TextButton(onClick = { tanyaKeluar = false }) { Text("Lanjut latihan") } },
        )
    }

    val konfig = LocalConfiguration.current
    val mendatar = konfig.screenWidthDp > konfig.screenHeightDp && konfig.screenHeightDp < 600

    val bagianPeraga: @Composable (Modifier) -> Unit = { m ->
        Box(m) {
            // gerakan per detik yang dua sisi: peraga ikut berganti sisi bersama aba-aba suara
            val perSisi = langkah.g.detik && langkah.g.sisi
            val sisi = if (!perSisi) 0 else if (fase == Fase.KERJA && sisa <= totalFase / 2f) 2 else 1
            PeragaBerkendali(
                langkah.g, kendali, Modifier.fillMaxSize(), jalan = !jeda, sisi = sisi,
                suasana = suasanaUntuk(langkah.g, sedangLatihan = fase == Fase.KERJA),
            )
            AnimatedVisibility(
                ucapan != null, Modifier.align(Alignment.TopStart).padding(12.dp),
                enter = fadeIn() + scaleIn(initialScale = 0.8f), exit = fadeOut(),
            ) {
                // teks terakhir tetap terlihat selama memudar
                var teks by remember { mutableStateOf("") }
                ucapan?.let { teks = it }
                Balon(teks, Modifier.widthIn(max = 230.dp))
            }
            if (fase == Fase.BERSIAP) {
                Row(
                    Modifier.align(Alignment.TopStart).padding(12.dp)
                        .clip(CircleShape).background(Color.Black.copy(alpha = 0.55f))
                        .padding(horizontal = 18.dp, vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text("BERSIAP", color = Color.White, fontWeight = FontWeight.Bold, letterSpacing = 2.sp)
                    Spacer(Modifier.width(12.dp))
                    Text("${ceil(sisa).toInt().coerceAtLeast(0)}", color = Color.White, fontSize = 30.sp, fontWeight = FontWeight.Black)
                }
            }
        }
    }
    val bagianKendali: @Composable () -> Unit = {
        Column(Modifier.padding(horizontal = 20.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            Text(langkah.g.nama, style = MaterialTheme.typography.headlineMedium, textAlign = TextAlign.Center)
            val ket = buildString {
                if (langkah.totalPutaran > 1) append("Putaran ${langkah.putaran} dari ${langkah.totalPutaran} · ")
                append(Isi.namaKategori(langkah.g.kat))
            }
            Text(ket, style = MaterialTheme.typography.bodyMedium, color = cs.onSurfaceVariant)
            Spacer(Modifier.height(6.dp))
            if (langkah.g.detik && fase == Fase.KERJA) {
                Text(jamMenit(ceil(sisa).toInt()), fontSize = 64.sp, fontWeight = FontWeight.Black, color = cs.onBackground)
                if (langkah.g.sisi) {
                    Text(
                        if (sisa > totalFase / 2f) "Sisi kanan" else "Sisi kiri",
                        style = MaterialTheme.typography.titleMedium, color = cs.primary,
                    )
                }
                LinearProgressIndicator(
                    progress = { if (totalFase > 0f) (1f - sisa / totalFase).coerceIn(0f, 1f) else 0f },
                    modifier = Modifier.fillMaxWidth().padding(top = 8.dp).height(8.dp).clip(CircleShape),
                    color = cs.primary, trackColor = cs.surfaceContainerHighest,
                )
            } else {
                val teks = if (langkah.g.detik) jamMenit(lamaKerja(langkah)) else "x${langkah.n}"
                Text(teks, fontSize = 64.sp, fontWeight = FontWeight.Black, color = cs.onBackground)
                if (langkah.g.sisi) Text("tiap sisi", style = MaterialTheme.typography.titleMedium, color = cs.primary)
                if (fase == Fase.KERJA) {
                    Text(
                        "Waktu ${jamMenit(berjalan.toInt())}", style = MaterialTheme.typography.bodyMedium,
                        color = cs.onSurfaceVariant,
                    )
                }
            }
            Spacer(Modifier.height(14.dp))
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                TombolBulat(Icons.Rounded.SkipPrevious, "Sebelumnya", aktif = idx > 0 || fase == Fase.KERJA) {
                    if (fase == Fase.KERJA && berjalan > 3f) mulaiKerja(idx) else mulaiKerja(idx - 1)
                }
                Spacer(Modifier.width(12.dp))
                Box(Modifier.weight(1f)) {
                    if (fase == Fase.KERJA && !langkah.g.detik) {
                        TombolBesar("Selesai", ikon = Icons.Rounded.Check, onClick = { selesaiLangkah(true) })
                    } else {
                        TombolBesar(
                            if (jeda) "Lanjut" else "Jeda",
                            ikon = if (jeda) Icons.Rounded.PlayArrow else Icons.Rounded.Pause,
                            onClick = {
                                jeda = !jeda
                                if (jeda) pemandu.diam() else if (Store.semangat) pemandu.bicara("Lanjut, yuk!")
                            },
                            gradasi = if (jeda) GradasiApi else GradasiToska,
                        )
                    }
                }
                Spacer(Modifier.width(12.dp))
                TombolBulat(Icons.Rounded.SkipNext, "Lewati", aktif = true) {
                    if (fase == Fase.BERSIAP) mulaiKerja(idx) else selesaiLangkah(false)
                }
            }
            Spacer(Modifier.height(14.dp))
        }
    }

    Column(Modifier.fillMaxSize().background(cs.background).safeDrawingPadding()) {
        if (fase == Fase.SELESAI) {
            LayarSelesai(r, totalAktif, kkal, selesaiN, pujian, onTutup)
        } else {
        // Bar atas: tutup + kemajuan
        Row(Modifier.fillMaxWidth().padding(horizontal = 6.dp, vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = { tanyaKeluar = true }) { Icon(Icons.Rounded.Close, "Tutup") }
            Row(Modifier.weight(1f).height(6.dp), horizontalArrangement = Arrangement.spacedBy(3.dp)) {
                val n = r.langkah.size
                for (i in 0 until n) {
                    val warna = when {
                        i < idx -> cs.primary
                        i == idx -> cs.primary.copy(alpha = 0.45f)
                        else -> cs.surfaceContainerHighest
                    }
                    Box(Modifier.weight(1f).height(6.dp).clip(CircleShape).background(warna))
                }
            }
            Text(
                "${idx + 1}/${r.langkah.size}", style = MaterialTheme.typography.labelLarge,
                modifier = Modifier.padding(horizontal = 12.dp),
            )
        }

        if (fase == Fase.ISTIRAHAT) {
            LayarIstirahat(
                langkah = langkah,
                urutan = idx + 1,
                total = r.langkah.size,
                sisa = sisa,
                jeda = jeda,
                mendatar = mendatar,
                onTambah = { sisa += 20f; totalFase += 20f },
                onLewati = { mulaiKerja(idx) },
            )
        } else if (mendatar) {
            Row(Modifier.weight(1f).fillMaxWidth().padding(horizontal = 16.dp), verticalAlignment = Alignment.CenterVertically) {
                bagianPeraga(Modifier.weight(1.1f).fillMaxHeight().padding(bottom = 12.dp))
                Column(Modifier.weight(1f).verticalScroll(rememberScrollState())) { bagianKendali() }
            }
        } else {
            bagianPeraga(Modifier.weight(1f).fillMaxWidth().padding(horizontal = 16.dp))
            Spacer(Modifier.height(12.dp))
            Tengah { bagianKendali() }
        }
        }
    }
}

@Composable
private fun TombolBulat(
    ikon: androidx.compose.ui.graphics.vector.ImageVector,
    label: String,
    aktif: Boolean,
    onClick: () -> Unit,
) {
    val cs = MaterialTheme.colorScheme
    Box(
        Modifier.size(60.dp).clip(CircleShape).background(cs.surfaceContainerHigh).clickable(enabled = aktif, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Icon(ikon, label, tint = if (aktif) cs.onSurface else cs.outline, modifier = Modifier.size(30.dp))
    }
}

@Composable
private fun LayarIstirahat(
    langkah: Langkah,
    urutan: Int,
    total: Int,
    sisa: Float,
    jeda: Boolean,
    mendatar: Boolean,
    onTambah: () -> Unit,
    onLewati: () -> Unit,
) {
    val cs = MaterialTheme.colorScheme
    val panel: @Composable (Modifier) -> Unit = { m ->
        // hitungan di kiri, peraga minum di kanan
        BoxWithConstraints(m.clip(RoundedCornerShape(28.dp)).background(GradasiToska)) {
            val pendek = maxHeight < 300.dp
            Peraga3D(
                "minum", TANPA_OTOT, Modifier.fillMaxSize(), jalan = !jeda,
                bisaDiputar = false, latar = false, bingkai = if (pendek) BINGKAI_MINUM_PENDEK else BINGKAI_MINUM,
            )
            Column(
                Modifier.align(Alignment.CenterStart).fillMaxHeight().width(maxWidth * 0.54f)
                    .padding(start = 18.dp, top = 18.dp, bottom = 18.dp),
                verticalArrangement = if (pendek) Arrangement.Center else Arrangement.Top,
            ) {
                if (!pendek) {
                    Balon(Ucapan.istirahat(urutan))
                    Spacer(Modifier.height(20.dp))
                }
                Text("ISTIRAHAT", color = Color.White, fontWeight = FontWeight.Bold, letterSpacing = 2.sp, fontSize = 17.sp)
                Text(
                    jamMenit(ceil(sisa).toInt()), color = Color.White, fontSize = if (pendek) 44.sp else 56.sp,
                    fontWeight = FontWeight.Black, maxLines = 1, softWrap = false,
                )
                if (pendek) Spacer(Modifier.height(6.dp)) else Spacer(Modifier.weight(1f))
                Box(
                    Modifier.clip(CircleShape).background(Color.White).clickable(onClick = onLewati)
                        .padding(horizontal = 26.dp, vertical = 11.dp)
                ) { Text("Lewati", color = Color(0xFF168FA9), fontWeight = FontWeight.Bold) }
                Spacer(Modifier.height(8.dp))
                Box(
                    Modifier.clip(CircleShape).background(Color.White.copy(alpha = 0.22f)).clickable(onClick = onTambah)
                        .padding(horizontal = 18.dp, vertical = 10.dp)
                ) { Text("+20 detik", color = Color.White, fontWeight = FontWeight.Bold) }
            }
        }
    }
    val berikutnya: @Composable () -> Unit = {
        Column(Modifier.padding(16.dp)) {
            Text("Selanjutnya  $urutan/$total", style = MaterialTheme.typography.labelLarge, color = cs.onSurfaceVariant)
            Spacer(Modifier.height(8.dp))
            Row(verticalAlignment = Alignment.CenterVertically) {
                Peraga3D(langkah.g, Modifier.size(136.dp), jalan = !jeda, bisaDiputar = false, sudut = 20.dp)
                Spacer(Modifier.width(14.dp))
                Column {
                    Text(langkah.g.nama, style = MaterialTheme.typography.titleLarge)
                    Text(langkah.teksJumlah(), style = MaterialTheme.typography.titleMedium, color = cs.primary)
                    Text(langkah.g.otot, style = MaterialTheme.typography.bodySmall, color = cs.onSurfaceVariant, maxLines = 2)
                }
            }
        }
    }
    if (mendatar) {
        Row(Modifier.fillMaxSize().padding(start = 16.dp, bottom = 12.dp), verticalAlignment = Alignment.CenterVertically) {
            panel(Modifier.weight(1f).fillMaxHeight())
            Box(Modifier.weight(1f)) { berikutnya() }
        }
    } else {
        Column(Modifier.fillMaxSize()) {
            panel(Modifier.weight(1f).fillMaxWidth().padding(horizontal = 16.dp))
            Tengah { berikutnya() }
        }
    }
}

private val BINGKAI_MINUM = Bingkai(zoom = 1.32f, geserX = 0.46f, geserY = -0.47f)
private val BINGKAI_MINUM_PENDEK = Bingkai(zoom = 1.9f, geserX = 0.42f, geserY = -0.90f)
private val BINGKAI_SORAK = Bingkai(zoom = 1.02f, geserY = -0.16f)

@Composable
private fun LayarSelesai(r: Rencana, detik: Float, kkal: Double, gerakan: Int, pujian: String, onTutup: () -> Unit) {
    val cs = MaterialTheme.colorScheme
    val gelap = LocalGelap.current
    Box(Modifier.fillMaxSize()) {
    Tengah {
        Column(
            Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(22.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            // peraga bersorak di depan lingkaran cahaya
            Box(Modifier.fillMaxWidth().height(290.dp), contentAlignment = Alignment.Center) {
                val terang = if (gelap) listOf(Color(0xFF7A3A22), Color(0x007A3A22)) else listOf(Color(0xFFFFD9A8), Color(0x00FFD9A8))
                Box(Modifier.size(290.dp).background(Brush.radialGradient(terang)))
                Peraga3D(
                    "sorak", TANPA_OTOT, Modifier.fillMaxSize(), bisaDiputar = false, suasana = Suasana.GEMBIRA,
                    latar = false, bingkai = BINGKAI_SORAK,
                )
                Balon(pujian, Modifier.align(Alignment.TopStart).widthIn(max = 128.dp))
            }
            Text("Latihan selesai!", style = MaterialTheme.typography.headlineLarge)
            Text(r.judul, style = MaterialTheme.typography.titleMedium, color = cs.onSurfaceVariant, textAlign = TextAlign.Center)
            val pid = r.programId
            val h = r.hariKe
            if (pid != null && h != null) {
                Lencana("Hari ${h + 1} ${Isi.program(pid)?.judul ?: ""} selesai ✓", cs.secondaryContainer, cs.onSecondaryContainer)
            }
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Angka("Durasi", jamMenit(detik.roundToInt()), Modifier.weight(1f))
                Angka("Kalori", "±${kkal.roundToInt()}", Modifier.weight(1f))
                Angka("Gerakan", "$gerakan", Modifier.weight(1f))
            }
            Text(
                "Kalori adalah perkiraan (berdasarkan berat badan ${Store.berat.roundToInt()} kg). " +
                    "Jangan lupa minum air dan lakukan peregangan ringan.",
                style = MaterialTheme.typography.bodyMedium, color = cs.onSurfaceVariant, textAlign = TextAlign.Center,
            )
            Spacer(Modifier.height(10.dp))
            TombolBesar("Selesai", onClick = onTutup, ikon = Icons.Rounded.Check)
        }
    }
    Konfeti(Modifier.fillMaxSize())
    }
}

@Composable
fun Angka(label: String, nilai: String, modifier: Modifier = Modifier) {
    val cs = MaterialTheme.colorScheme
    Column(
        modifier.clip(RoundedCornerShape(18.dp)).background(cs.surfaceContainer).padding(vertical = 14.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Text(nilai, style = MaterialTheme.typography.headlineSmall)
        Text(label, style = MaterialTheme.typography.labelMedium, color = cs.onSurfaceVariant)
    }
}
