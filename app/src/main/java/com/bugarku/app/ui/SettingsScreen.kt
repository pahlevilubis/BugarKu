package com.bugarku.app.ui

import android.Manifest
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.provider.Settings
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.KeyboardArrowRight
import androidx.compose.material.icons.rounded.Add
import androidx.compose.material.icons.rounded.CheckCircle
import androidx.compose.material.icons.rounded.NotificationsActive
import androidx.compose.material.icons.rounded.PlayCircle
import androidx.compose.material.icons.rounded.Remove
import androidx.compose.material.icons.rounded.Warning
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TimePicker
import androidx.compose.material3.rememberTimePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import com.bugarku.app.data.Isi
import com.bugarku.app.data.NAMA_LEVEL
import com.bugarku.app.data.Store
import com.bugarku.app.latihan.PILIHAN_SUARA
import com.bugarku.app.latihan.PilihanSuara
import com.bugarku.app.latihan.SUARA_HP
import com.bugarku.app.latihan.rememberPemandu
import com.bugarku.app.notif.Pengingat

private val NAMA_HARI = listOf("Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min")

const val VERSI = "2.3"

fun teksJam(menit: Int): String = "%02d.%02d".format(menit / 60, menit % 60)

@Composable
fun SettingsScreen(aksi: Aksi) {
    val context = LocalContext.current
    val cs = MaterialTheme.colorScheme
    var segarkan by remember { mutableIntStateOf(0) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { segarkan++ }
    val izinNotif = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { segarkan++ }
    var pilihJam by remember { mutableStateOf<String?>(null) }
    val pemandu = rememberPemandu()

    val notifBoleh = remember(segarkan) { Pengingat.bolehNotif(context) }
    val tepatWaktu = remember(segarkan) { Pengingat.bolehTepatWaktu(context) }

    Tengah {
        Column(
            Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal = 18.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            Spacer(Modifier.height(8.dp))
            Text("Atur", style = MaterialTheme.typography.headlineMedium)

            // ── Profil ──
            JudulBagian("Profil")
            Kartu {
                var nama by remember { mutableStateOf(Store.nama) }
                OutlinedTextField(
                    value = nama, onValueChange = { nama = it.take(30); Store.aturNama(nama.trim()) },
                    label = { Text("Nama panggilan") }, singleLine = true, modifier = Modifier.fillMaxWidth(),
                )
                Spacer(Modifier.height(12.dp))
                Text("Jenis kelamin", style = MaterialTheme.typography.labelLarge, color = cs.onSurfaceVariant)
                Spacer(Modifier.height(6.dp))
                Segmen(listOf("Pria", "Wanita"), if (Store.pria) 0 else 1, { Store.aturPria(it == 0) })
                Text(
                    "Dipakai untuk batas lingkar perut (pria 90 cm, wanita 80 cm).",
                    style = MaterialTheme.typography.bodySmall, color = cs.onSurfaceVariant, modifier = Modifier.padding(top = 4.dp),
                )
                Spacer(Modifier.height(12.dp))
                Text("Peraga gerakan", style = MaterialTheme.typography.labelLarge, color = cs.onSurfaceVariant)
                Spacer(Modifier.height(6.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    PILIHAN_PERAGA.forEach { (peraga, label) ->
                        val dipilih = Store.peraga == peraga
                        Column(
                            Modifier
                                .weight(1f)
                                .clip(RoundedCornerShape(18.dp))
                                .border(
                                    if (dipilih) 3.dp else 1.dp,
                                    if (dipilih) cs.primary else cs.outlineVariant,
                                    RoundedCornerShape(18.dp),
                                )
                                .clickable { Store.aturPeraga(peraga) }
                                .padding(6.dp),
                            horizontalAlignment = Alignment.CenterHorizontally,
                        ) {
                            GambarPeraga(peraga, Modifier.fillMaxWidth().height(132.dp))
                            Spacer(Modifier.height(6.dp))
                            Text(
                                label, style = MaterialTheme.typography.titleMedium,
                                color = if (dipilih) cs.primary else cs.onSurface,
                            )
                        }
                    }
                }
                Spacer(Modifier.height(10.dp))
                Stepper("Tinggi badan", "${Store.tinggi} cm",
                    onKurang = { Store.aturTinggi((Store.tinggi - 1).coerceAtLeast(100)) },
                    onTambah = { Store.aturTinggi((Store.tinggi + 1).coerceAtMost(230)) })
                Stepper("Berat badan", "${angka1(Store.berat)} kg",
                    onKurang = { Store.aturBerat((Store.berat - 0.5f).coerceAtLeast(30f)) },
                    onTambah = { Store.aturBerat((Store.berat + 0.5f).coerceAtMost(250f)) })
                Spacer(Modifier.height(6.dp))
                Text("Level latihan", style = MaterialTheme.typography.labelLarge, color = cs.onSurfaceVariant)
                Spacer(Modifier.height(6.dp))
                Segmen(NAMA_LEVEL, Store.level - 1, { Store.aturLevel(it + 1) })
            }

            // ── Pengingat ──
            JudulBagian("Pengingat")
            if (!notifBoleh) {
                Peringatan(
                    "Notifikasi BugarKu belum diizinkan, jadi pengingat tidak akan muncul.",
                    "Izinkan",
                ) {
                    if (Build.VERSION.SDK_INT >= 33) izinNotif.launch(Manifest.permission.POST_NOTIFICATIONS)
                    else bukaPengaturanNotif(context)
                }
            }
            if (!tepatWaktu && Build.VERSION.SDK_INT >= 31) {
                Peringatan("Izinkan \"Alarm & pengingat\" supaya pengingat muncul tepat waktu.", "Buka pengaturan") {
                    try {
                        context.startActivity(
                            Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM, Uri.parse("package:" + context.packageName))
                                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                        )
                    } catch (_: Exception) {
                        bukaInfoApp(context)
                    }
                }
            }
            Kartu {
                BarisSaklar("Pengingat olahraga", "Hari & jam latihan", Store.olahragaAktif) { Store.aturOlahraga(aktif = it) }
                if (Store.olahragaAktif) {
                    BarisJam("Jam", Store.olahragaJam) { pilihJam = "olahraga" }
                    PilihHari(Store.olahragaHari) { Store.aturOlahraga(hari = it) }
                }
            }
            Kartu {
                BarisSaklar(
                    "Gerak saat kerja", "Ajakan berdiri & peregangan setelah duduk lama", Store.gerakAktif,
                ) { Store.aturGerak(aktif = it) }
                if (Store.gerakAktif) {
                    Text("Setiap", style = MaterialTheme.typography.labelLarge, color = cs.onSurfaceVariant)
                    PilihAngka(listOf(30, 45, 60, 90, 120), Store.gerakInterval, "mnt") { Store.aturGerak(interval = it) }
                    BarisJam("Mulai kerja", Store.gerakMulai) { pilihJam = "gerakMulai" }
                    BarisJam("Selesai kerja", Store.gerakSelesai) { pilihJam = "gerakSelesai" }
                    PilihHari(Store.gerakHari) { Store.aturGerak(hari = it) }
                }
            }
            Kartu {
                BarisSaklar("Minum air", "Pengingat minum air putih", Store.minumAktif) { Store.aturMinum(aktif = it) }
                if (Store.minumAktif) {
                    Text("Setiap", style = MaterialTheme.typography.labelLarge, color = cs.onSurfaceVariant)
                    PilihAngka(listOf(60, 90, 120, 180), Store.minumInterval, "mnt") { Store.aturMinum(interval = it) }
                    BarisJam("Dari jam", Store.minumMulai) { pilihJam = "minumMulai" }
                    BarisJam("Sampai jam", Store.minumSelesai) { pilihJam = "minumSelesai" }
                }
            }
            Kartu(warna = cs.surfaceContainerHigh) {
                Text(
                    "Pengingat tidak muncul? Di HP Samsung/Xiaomi/Oppo, buka Info aplikasi → Baterai → pilih \"Tidak dibatasi\" untuk BugarKu.",
                    style = MaterialTheme.typography.bodyMedium,
                )
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    TextButton(onClick = { bukaInfoApp(context) }) { Text("Info aplikasi") }
                    TextButton(onClick = { Pengingat.tampilkan(context, Pengingat.OLAHRAGA, uji = true) }) {
                        Icon(Icons.Rounded.NotificationsActive, null, modifier = Modifier.size(18.dp))
                        Spacer(Modifier.width(4.dp))
                        Text("Coba notifikasi")
                    }
                }
            }

            // ── Latihan ──
            JudulBagian("Saat latihan")
            Kartu {
                BarisSaklar("Suara pemandu", "Aba-aba dan penyemangat yang diucapkan", Store.suara) {
                    Store.aturSuara(it)
                    if (!it) pemandu().diam()
                }
                if (Store.suara) {
                    val pilih = { id: String ->
                        Store.aturJenisSuara(id)
                        pemandu().bicara(if (id == SUARA_HP) "Ayo, kita mulai!" else Ucapan.KENALAN)
                    }
                    Text(
                        "Pilih suara Naya", style = MaterialTheme.typography.labelLarge, color = cs.onSurfaceVariant,
                        modifier = Modifier.padding(top = 2.dp, bottom = 3.dp),
                    )
                    PILIHAN_SUARA.chunked(2).forEach { baris ->
                        Row(Modifier.fillMaxWidth().height(IntrinsicSize.Min), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            baris.forEach { p ->
                                KotakSuara(p, Store.jenisSuara == p.id, Modifier.weight(1f).fillMaxHeight()) { pilih(p.id) }
                            }
                            if (baris.size == 1) Spacer(Modifier.weight(1f))
                        }
                    }
                    Text(
                        if (Store.jenisSuara == SUARA_HP) {
                            "Kalau tidak terdengar, pasang suara Bahasa Indonesia di Pengaturan HP → Text-to-speech."
                        } else {
                            "Ketuk untuk memilih sekaligus mendengar contohnya. Suara Naya dibuat dengan AI dan tetap jalan tanpa internet; " +
                                "musik dari aplikasi lain mengecil sebentar saat Naya bicara."
                        },
                        style = MaterialTheme.typography.bodySmall, color = cs.onSurfaceVariant, modifier = Modifier.padding(top = 2.dp, bottom = 8.dp),
                    )
                }
                HorizontalDivider(color = cs.outlineVariant)
                BarisSaklar("Kata penyemangat", "Peraga menyemangati di tengah gerakan", Store.semangat) { Store.aturSemangat(it) }
                HorizontalDivider(color = cs.outlineVariant)
                BarisSaklar("Hitung mundur dan bip", "3-2-1 disebutkan Naya; suara HP memakai bunyi bip", Store.bip) { Store.aturBip(it) }
                HorizontalDivider(color = cs.outlineVariant)
                BarisSaklar("Getar", "Getar kecil saat hitung mundur", Store.getar) { Store.aturGetar(it) }
                Spacer(Modifier.height(8.dp))
                Text("Istirahat antar gerakan", style = MaterialTheme.typography.labelLarge, color = cs.onSurfaceVariant)
                PilihAngka(listOf(10, 15, 20, 30, 45, 60), Store.istirahat, "dtk") { Store.aturIstirahat(it) }
                Spacer(Modifier.height(6.dp))
                Text("Waktu bersiap", style = MaterialTheme.typography.labelLarge, color = cs.onSurfaceVariant)
                PilihAngka(listOf(5, 10, 15), Store.bersiap, "dtk") { Store.aturBersiap(it) }
            }

            // ── Tampilan ──
            JudulBagian("Tampilan")
            Kartu {
                val pilihan = listOf("terang", "gelap", "sistem")
                Segmen(listOf("Terang", "Gelap", "Ikuti HP"), pilihan.indexOf(Store.tema).coerceAtLeast(0), { Store.aturTema(pilihan[it]) })
            }

            Kartu(onClick = { aksi.buka(Layar.Tentang) }) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text("Tentang BugarKu", style = MaterialTheme.typography.titleMedium)
                        Text("Versi $VERSI · by Pahlevi Lubis", style = MaterialTheme.typography.bodyMedium, color = cs.onSurfaceVariant)
                    }
                    Icon(Icons.AutoMirrored.Rounded.KeyboardArrowRight, null)
                }
            }
            Spacer(Modifier.height(16.dp))
        }
    }

    val jenis = pilihJam
    if (jenis != null) {
        val awal = when (jenis) {
            "olahraga" -> Store.olahragaJam
            "gerakMulai" -> Store.gerakMulai
            "gerakSelesai" -> Store.gerakSelesai
            "minumMulai" -> Store.minumMulai
            else -> Store.minumSelesai
        }
        DialogJam(awal, onPilih = { m ->
            when (jenis) {
                "olahraga" -> Store.aturOlahraga(jam = m)
                "gerakMulai" -> Store.aturGerak(mulai = m)
                "gerakSelesai" -> Store.aturGerak(selesai = m)
                "minumMulai" -> Store.aturMinum(mulai = m)
                else -> Store.aturMinum(selesai = m)
            }
        }, onTutup = { pilihJam = null })
    }
}

private fun bukaInfoApp(context: Context) {
    try {
        context.startActivity(
            Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + context.packageName))
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        )
    } catch (_: Exception) {
    }
}

private fun bukaPengaturanNotif(context: Context) {
    try {
        if (Build.VERSION.SDK_INT >= 26) {
            context.startActivity(
                Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                    .putExtra(Settings.EXTRA_APP_PACKAGE, context.packageName)
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            )
        } else {
            bukaInfoApp(context)
        }
    } catch (_: Exception) {
        bukaInfoApp(context)
    }
}

@Composable
private fun Peringatan(teks: String, tombol: String, onClick: () -> Unit) {
    val cs = MaterialTheme.colorScheme
    Kartu(warna = cs.errorContainer) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(Icons.Rounded.Warning, null, tint = cs.error)
            Spacer(Modifier.width(10.dp))
            Text(teks, style = MaterialTheme.typography.bodyMedium, modifier = Modifier.weight(1f))
        }
        TextButton(onClick = onClick) { Text(tombol, fontWeight = FontWeight.Bold) }
    }
}

@Composable
private fun BarisSaklar(judul: String, ket: String, nilai: Boolean, onUbah: (Boolean) -> Unit) {
    Row(
        Modifier.fillMaxWidth().clickable { onUbah(!nilai) }.padding(vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(Modifier.weight(1f)) {
            Text(judul, style = MaterialTheme.typography.titleMedium)
            Text(ket, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Switch(checked = nilai, onCheckedChange = onUbah)
    }
}

/** Satu pilihan suara; mengetuknya langsung memutar contoh. */
@Composable
private fun KotakSuara(p: PilihanSuara, dipilih: Boolean, modifier: Modifier, onPilih: () -> Unit) {
    val cs = MaterialTheme.colorScheme
    Column(
        modifier.padding(vertical = 3.dp).clip(RoundedCornerShape(14.dp))
            .background(if (dipilih) cs.primaryContainer else cs.surfaceContainerHigh)
            .clickable(onClickLabel = "Pilih dan dengarkan", onClick = onPilih)
            .padding(start = 12.dp, end = 8.dp, top = 8.dp, bottom = 10.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(
                p.nama, Modifier.weight(1f), style = MaterialTheme.typography.titleSmall,
                color = if (dipilih) cs.onPrimaryContainer else cs.onSurface,
            )
            Icon(
                if (dipilih) Icons.Rounded.CheckCircle else Icons.Rounded.PlayCircle, if (dipilih) "Dipilih" else "Dengarkan",
                tint = if (dipilih) cs.primary else cs.onSurfaceVariant, modifier = Modifier.size(24.dp),
            )
        }
        Text(
            p.ket, style = MaterialTheme.typography.bodySmall, modifier = Modifier.padding(end = 4.dp),
            color = if (dipilih) cs.onPrimaryContainer else cs.onSurfaceVariant,
        )
    }
}

@Composable
private fun BarisJam(judul: String, menit: Int, onClick: () -> Unit) {
    val cs = MaterialTheme.colorScheme
    Row(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).clickable(onClick = onClick).padding(vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(judul, style = MaterialTheme.typography.bodyLarge, modifier = Modifier.weight(1f))
        Text(
            teksJam(menit), style = MaterialTheme.typography.titleLarge, color = cs.primary,
            modifier = Modifier.clip(RoundedCornerShape(10.dp)).background(cs.primaryContainer).padding(horizontal = 12.dp, vertical = 4.dp),
        )
    }
}

@Composable
private fun PilihHari(mask: Int, onUbah: (Int) -> Unit) {
    val cs = MaterialTheme.colorScheme
    Row(Modifier.fillMaxWidth().padding(vertical = 6.dp), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        NAMA_HARI.forEachIndexed { i, n ->
            val aktif = mask and (1 shl i) != 0
            Box(
                Modifier
                    .weight(1f)
                    .height(40.dp)
                    .clip(CircleShape)
                    .background(if (aktif) cs.primary else cs.surfaceContainerHigh)
                    .clickable { onUbah(mask xor (1 shl i)) },
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    n, color = if (aktif) cs.onPrimary else cs.onSurfaceVariant,
                    style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold, maxLines = 1,
                )
            }
        }
    }
}

@Composable
private fun PilihAngka(opsi: List<Int>, nilai: Int, satuan: String, onPilih: (Int) -> Unit) {
    Row(
        Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(vertical = 6.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        opsi.forEach { o -> Pilihan("$o $satuan", o == nilai, { onPilih(o) }) }
    }
}

@Composable
private fun Stepper(judul: String, nilai: String, onKurang: () -> Unit, onTambah: () -> Unit) {
    val cs = MaterialTheme.colorScheme
    Row(Modifier.fillMaxWidth().padding(vertical = 2.dp), verticalAlignment = Alignment.CenterVertically) {
        Text(judul, style = MaterialTheme.typography.bodyLarge, modifier = Modifier.weight(1f))
        IconButton(onClick = onKurang) { Icon(Icons.Rounded.Remove, "Kurangi", tint = cs.primary) }
        Text(nilai, style = MaterialTheme.typography.titleMedium, modifier = Modifier.width(80.dp), maxLines = 1)
        IconButton(onClick = onTambah) { Icon(Icons.Rounded.Add, "Tambah", tint = cs.primary) }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun DialogJam(menit: Int, onPilih: (Int) -> Unit, onTutup: () -> Unit) {
    val state = rememberTimePickerState(initialHour = menit / 60, initialMinute = menit % 60, is24Hour = true)
    AlertDialog(
        onDismissRequest = onTutup,
        title = { Text("Pilih jam") },
        text = { TimePicker(state = state) },
        confirmButton = {
            TextButton(onClick = {
                onPilih(state.hour * 60 + state.minute)
                onTutup()
            }) { Text("Simpan") }
        },
        dismissButton = { TextButton(onClick = onTutup) { Text("Batal") } },
    )
}

@Composable
fun TentangScreen(aksi: Aksi) {
    val cs = MaterialTheme.colorScheme
    Column(Modifier.fillMaxSize().background(cs.background)) {
        BarAtas("Tentang", aksi.kembali)
        Tengah {
            Column(
                Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal = 20.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                Box(Modifier.size(84.dp).clip(RoundedCornerShape(24.dp)).background(GradasiApi), contentAlignment = Alignment.Center) {
                    Text("B", color = androidx.compose.ui.graphics.Color.White, style = MaterialTheme.typography.displaySmall)
                }
                Text("BugarKu", style = MaterialTheme.typography.headlineLarge)
                Text("Versi $VERSI · by Pahlevi Lubis", style = MaterialTheme.typography.titleMedium, color = cs.primary)
                Text(
                    "Latihan di rumah tanpa alat untuk badan atas, lengan, perut, kaki, kardio, dan peregangan — " +
                        "lengkap dengan peraga 3D yang bisa diputar, peta otot, suara Naya yang menyemangati, program 28 hari, pengingat, dan panduan mengecilkan perut buncit.",
                    style = MaterialTheme.typography.bodyLarge,
                )
                Kartu(warna = cs.surfaceContainerHigh) {
                    Text("Privasi", style = MaterialTheme.typography.titleMedium)
                    Text(
                        "Semua data (riwayat, berat, lingkar perut) hanya tersimpan di HP ini. BugarKu tidak memakai internet dan tidak mengirim data ke mana pun. Tombol \"Lihat contoh video\" membuka YouTube di luar aplikasi.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                }
                Kartu(warna = cs.surfaceContainerHigh) {
                    Text("Penting", style = MaterialTheme.typography.titleMedium)
                    Text(
                        "BugarKu memberi panduan umum, bukan pengganti saran dokter. Konsultasikan dulu bila punya penyakit jantung, " +
                            "tekanan darah tinggi, diabetes, cedera, atau sedang hamil. Hentikan latihan bila nyeri dada, pusing, atau sesak berlebihan. " +
                            "Angka kalori adalah perkiraan.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                }
                Kartu(warna = cs.surfaceContainerHigh) {
                    Text("Rujukan", style = MaterialTheme.typography.titleMedium)
                    Text(
                        "• WHO Guidelines on Physical Activity and Sedentary Behaviour (2020)\n" +
                            "• Kementerian Kesehatan RI: Isi Piringku, batas konsumsi gula-garam-lemak, klasifikasi IMT dan obesitas sentral",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                }
                Kartu(warna = cs.surfaceContainerHigh) {
                    Text("Suara Naya", style = MaterialTheme.typography.titleMedium)
                    Text(
                        "Suara Naya bukan suara orang sungguhan. Semuanya dibuat dengan AI, yaitu Supertonic 3 (© 2026 Supertone Inc., " +
                            "lisensi OpenRAIL-M), lalu diolah khusus untuk BugarKu.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                }
                Kartu(warna = cs.surfaceContainerHigh) {
                    Text("Peraga 3D", style = MaterialTheme.typography.titleMedium)
                    Text(
                        "Naya dibuat khusus untuk BugarKu: rambut kuncir, baju, sepatu, warna, dan ekspresinya. Badan, muka, dan poninya " +
                            "berangkat dari model contoh VRoid Project (pixiv) yang dilepas bebas dengan CC0.\n\n" +
                            "Peraga Wanita dan Pria dari Microsoft Rocketbox (© 2020 Microsoft, lisensi MIT), dengan pakaian yang diwarnai ulang.\n\n" +
                            "Gerakan, peta otot, dan benda-bendanya dibuat khusus untuk BugarKu.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    var lisensi by remember { mutableStateOf(false) }
                    TextButton(onClick = { lisensi = !lisensi }) { Text(if (lisensi) "Tutup lisensi" else "Lihat lisensi Rocketbox") }
                    if (lisensi) {
                        val context = LocalContext.current
                        val isi = remember {
                            context.assets.open("peraga/LISENSI-ROCKETBOX.txt").bufferedReader().use { it.readText() }
                        }
                        Text(isi, style = MaterialTheme.typography.bodySmall, color = cs.onSurfaceVariant)
                    }
                }
                Spacer(Modifier.height(20.dp))
            }
        }
    }
}
