package com.bugarku.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Add
import androidx.compose.material.icons.rounded.Check
import androidx.compose.material.icons.rounded.Close
import androidx.compose.material.icons.rounded.Edit
import androidx.compose.material.icons.rounded.KeyboardArrowDown
import androidx.compose.material.icons.rounded.KeyboardArrowUp
import androidx.compose.material.icons.rounded.LocalFireDepartment
import androidx.compose.material.icons.rounded.PlayArrow
import androidx.compose.material.icons.rounded.Repeat
import androidx.compose.material.icons.rounded.SwapHoriz
import androidx.compose.material.icons.rounded.Timer
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.bugarku.app.data.Gerakan
import com.bugarku.app.data.Isi
import com.bugarku.app.data.ItemSesi
import com.bugarku.app.data.NAMA_LEVEL
import com.bugarku.app.data.Store
import com.bugarku.app.data.buatRencana
import com.bugarku.app.data.jumlahItem
import com.bugarku.app.data.kalori
import com.bugarku.app.data.teksJumlah
import kotlin.math.roundToInt

@Composable
fun SesiScreen(sesiId: String, programId: String?, hari: Int?, aksi: Aksi) {
    val s = Isi.sesi(sesiId)
    val cs = MaterialTheme.colorScheme
    if (s == null) {
        Column(Modifier.fillMaxSize()) { BarAtas("Latihan", aksi.kembali) }
        return
    }
    val program = programId?.let { Isi.program(it) }
    val kali = if (program != null && hari != null) program.hari.getOrNull(hari)?.kali ?: 1.0 else 1.0
    var level by remember { mutableIntStateOf(Store.level) }
    var ubah by rememberSaveable { mutableStateOf(s.saya && s.item.isEmpty()) }
    var gantiNama by remember { mutableStateOf(false) }
    var tanyaHapus by remember { mutableStateOf(false) }
    val isi = Store.isiSesi(s)
    val rencana = buatRencana(s, level, kali, programId = programId, hariKe = hari)
    val totalPutaran = rencana.langkah.firstOrNull()?.totalPutaran ?: s.putaran
    val kal = rencana.langkah.sumOf { kalori(it.g.met, Store.berat, it.perkiraanDetik) }.roundToInt()
    val judul = if (program != null && hari != null) "Hari ${hari + 1}" else s.judul

    fun simpan(baru: List<ItemSesi>) = Store.ubahSesi(s, baru)

    Column(Modifier.fillMaxSize().background(cs.background)) {
        BarAtas(if (program != null) program.judul else "", aksi.kembali) {
            if (s.saya) TextButton(onClick = { tanyaHapus = true }) { Text("Hapus", color = cs.error) }
        }
        Box(Modifier.weight(1f)) {
            Tengah {
                LazyColumn(contentPadding = PaddingValues(start = 18.dp, end = 18.dp, bottom = 16.dp)) {
                    item(key = "atas") {
                        Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Text(judul, style = MaterialTheme.typography.displaySmall, modifier = Modifier.weight(1f, fill = false))
                                if (s.saya) IconButton(onClick = { gantiNama = true }) { Icon(Icons.Rounded.Edit, "Ganti nama", tint = cs.primary) }
                            }
                            if (program != null) Text(s.judul, style = MaterialTheme.typography.titleLarge, color = cs.primary)
                            Text(s.ringkas, style = MaterialTheme.typography.bodyLarge, color = cs.onSurfaceVariant)
                            Row(horizontalArrangement = Arrangement.spacedBy(18.dp)) {
                                InfoKecil(Icons.Rounded.Timer, "${rencana.perkiraanMenit} menit")
                                InfoKecil(Icons.Rounded.LocalFireDepartment, "±$kal kkal")
                                if (totalPutaran > 1) InfoKecil(Icons.Rounded.Repeat, "$totalPutaran putaran")
                            }
                            Segmen(NAMA_LEVEL, level - 1, {
                                level = it + 1
                                Store.aturLevel(level)
                            })
                            if (s.saya && ubah) {
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Text("Banyak putaran", style = MaterialTheme.typography.titleMedium, modifier = Modifier.weight(1f))
                                    TombolBundar(Icons.Rounded.KeyboardArrowDown, "Kurangi putaran", 40.dp, aktif = s.putaran > 1) {
                                        Store.aturSesiSaya(s.id, putaran = s.putaran - 1)
                                    }
                                    Text("${s.putaran}", style = MaterialTheme.typography.titleLarge, modifier = Modifier.padding(horizontal = 18.dp))
                                    TombolBundar(Icons.Rounded.KeyboardArrowUp, "Tambah putaran", 40.dp, aktif = s.putaran < 6) {
                                        Store.aturSesiSaya(s.id, putaran = s.putaran + 1)
                                    }
                                }
                            }
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Text("Gerakan", style = MaterialTheme.typography.titleLarge)
                                Text(
                                    "  ${isi.size}", style = MaterialTheme.typography.titleMedium, color = cs.onSurfaceVariant,
                                    modifier = Modifier.weight(1f),
                                )
                                TextButton(onClick = { ubah = !ubah }) {
                                    Icon(if (ubah) Icons.Rounded.Check else Icons.Rounded.Edit, null, modifier = Modifier.size(18.dp))
                                    Spacer(Modifier.width(6.dp))
                                    Text(if (ubah) "Selesai" else "Ubah")
                                }
                            }
                            if (ubah && program != null) {
                                Text(
                                    "Perubahan berlaku untuk semua hari yang memakai \"${s.judul}\".",
                                    style = MaterialTheme.typography.bodyMedium, color = cs.onSurfaceVariant,
                                )
                            }
                            if (!ubah && totalPutaran > 1) {
                                Text(
                                    "Daftar di bawah diulang $totalPutaran kali, dengan istirahat ${rencana.istirahatPutaran} detik di antara putaran.",
                                    style = MaterialTheme.typography.bodyMedium, color = cs.onSurfaceVariant,
                                )
                            }
                            if (isi.isEmpty()) {
                                Text(
                                    "Belum ada gerakan. Tekan \"Tambah gerakan\" untuk mulai menyusun latihanmu.",
                                    style = MaterialTheme.typography.bodyLarge, color = cs.onSurfaceVariant,
                                )
                            }
                        }
                    }
                    itemsIndexed(isi) { i, item ->
                        val g = Isi.gerakan(item.g)
                        if (g != null) {
                            val n = jumlahItem(g, item, level, kali)
                            if (ubah) {
                                KartuUbah(
                                    g, n, awal = i == 0, akhir = i == isi.lastIndex,
                                    onJumlah = { b -> simpan(isi.mapIndexed { k, x -> if (k == i) ItemSesi(x.g, b, tetap = true) else x }) },
                                    onGeser = { arah ->
                                        val b = isi.toMutableList()
                                        b.add(i + arah, b.removeAt(i))
                                        simpan(b)
                                    },
                                    onGanti = { aksi.buka(Layar.PilihGerakan(s.id, i)) },
                                    onHapus = { simpan(isi.filterIndexed { k, _ -> k != i }) },
                                )
                            } else {
                                BarisGerakan(g, teksJumlah(g, n), keterangan = g.otot) {
                                    aksi.buka(Layar.DetailGerakan(g.id, KonteksSesi(s.id, kali, i)))
                                }
                                if (i < isi.lastIndex) {
                                    HorizontalDivider(color = cs.outlineVariant, modifier = Modifier.padding(start = 106.dp))
                                }
                            }
                        }
                    }
                    if (ubah) {
                        item(key = "tambah") {
                            Kartu(Modifier.padding(top = 10.dp), onClick = { aksi.buka(Layar.PilihGerakan(s.id, null)) }, warna = cs.primaryContainer) {
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Icon(Icons.Rounded.Add, null, tint = cs.onPrimaryContainer)
                                    Spacer(Modifier.width(10.dp))
                                    Text("Tambah gerakan", style = MaterialTheme.typography.titleMedium, color = cs.onPrimaryContainer)
                                }
                            }
                        }
                    }
                    item(key = "bawah") {
                        Spacer(Modifier.height(6.dp))
                        if (Store.sesiDiubah(s)) {
                            TextButton(onClick = { Store.pulihkanSesi(s) }) { Text("Kembalikan susunan awal") }
                        }
                        Text(
                            "Istirahat ${rencana.istirahat} detik di antara gerakan (bisa diubah di menu Atur). Dengarkan tubuhmu — berhenti bila nyeri dada, pusing, atau sesak berlebihan.",
                            style = MaterialTheme.typography.bodySmall, color = cs.onSurfaceVariant,
                        )
                    }
                }
            }
        }
        Tengah {
            Box(Modifier.fillMaxWidth().navigationBarsPadding().padding(horizontal = 18.dp, vertical = 12.dp)) {
                if (ubah) {
                    TombolBesar("Selesai mengubah", ikon = Icons.Rounded.Check, onClick = { ubah = false }, gradasi = GradasiToska)
                } else {
                    TombolBesar("Mulai", ikon = Icons.Rounded.PlayArrow, aktif = rencana.langkah.isNotEmpty(), onClick = { aksi.buka(Layar.Main(rencana)) })
                }
            }
        }
    }

    if (gantiNama) {
        var nama by remember { mutableStateOf(s.judul) }
        AlertDialog(
            onDismissRequest = { gantiNama = false },
            title = { Text("Nama latihan") },
            text = { OutlinedTextField(nama, { nama = it.take(30) }, singleLine = true, modifier = Modifier.fillMaxWidth()) },
            confirmButton = {
                TextButton(onClick = {
                    if (nama.isNotBlank()) Store.aturSesiSaya(s.id, judul = nama.trim())
                    gantiNama = false
                }) { Text("Simpan") }
            },
            dismissButton = { TextButton(onClick = { gantiNama = false }) { Text("Batal") } },
        )
    }
    if (tanyaHapus) {
        AlertDialog(
            onDismissRequest = { tanyaHapus = false },
            title = { Text("Hapus \"${s.judul}\"?") },
            text = { Text("Susunan latihan ini akan dihapus. Riwayat latihan tetap ada.") },
            confirmButton = {
                TextButton(onClick = {
                    tanyaHapus = false
                    aksi.kembali()
                    Store.hapusSesiSaya(s.id)
                }) { Text("Hapus", color = cs.error) }
            },
            dismissButton = { TextButton(onClick = { tanyaHapus = false }) { Text("Batal") } },
        )
    }
}

/** Satu gerakan dalam mode ubah: atur jumlah, geser urutan, ganti, atau buang. */
@Composable
private fun KartuUbah(
    g: Gerakan,
    n: Int,
    awal: Boolean,
    akhir: Boolean,
    onJumlah: (Int) -> Unit,
    onGeser: (Int) -> Unit,
    onGanti: () -> Unit,
    onHapus: () -> Unit,
) {
    val cs = MaterialTheme.colorScheme
    Kartu(Modifier.padding(top = 10.dp), padding = 10.dp) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            GambarGerakan(g.id, Modifier.size(64.dp), sudut = 14.dp)
            Spacer(Modifier.width(12.dp))
            Text(
                g.nama, style = MaterialTheme.typography.titleMedium, maxLines = 2, overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f),
            )
            IconButton(onClick = { onGeser(-1) }, enabled = !awal) { Icon(Icons.Rounded.KeyboardArrowUp, "Naikkan ${g.nama}") }
            IconButton(onClick = { onGeser(1) }, enabled = !akhir) { Icon(Icons.Rounded.KeyboardArrowDown, "Turunkan ${g.nama}") }
        }
        Row(Modifier.padding(top = 6.dp), verticalAlignment = Alignment.CenterVertically) {
            PengaturJumlah(g, n, onJumlah, kecil = true)
            Spacer(Modifier.weight(1f))
            TextButton(onClick = onGanti) {
                Icon(Icons.Rounded.SwapHoriz, null, modifier = Modifier.size(20.dp))
                Spacer(Modifier.width(4.dp))
                Text("Ganti")
            }
            IconButton(onClick = onHapus) { Icon(Icons.Rounded.Close, "Buang ${g.nama}", tint = cs.error) }
        }
    }
}

/** Pilih gerakan pengganti (urut dari yang paling mirip) atau tambahan untuk sebuah sesi. */
@Composable
fun PilihGerakanScreen(sesiId: String, ganti: Int?, aksi: Aksi) {
    val s = Isi.sesi(sesiId)
    val cs = MaterialTheme.colorScheme
    if (s == null) {
        Column(Modifier.fillMaxSize()) { BarAtas("Pilih gerakan", aksi.kembali) }
        return
    }
    val isi = Store.isiSesi(s)
    val lama = remember { ganti?.let { isi.getOrNull(it) }?.let { Isi.gerakan(it.g) } }
    var ditambah by rememberSaveable { mutableIntStateOf(0) }
    val dasar = remember(lama) { if (lama != null) Isi.serupa(lama) else Isi.gerakan }

    Column(Modifier.fillMaxSize().background(cs.background)) {
        BarAtas(if (lama != null) "Ganti gerakan" else "Tambah gerakan", aksi.kembali)
        Box(Modifier.weight(1f)) {
            Tengah {
                Column(Modifier.fillMaxSize()) {
                    if (lama != null) {
                        Row(
                            Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 4.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            GambarGerakan(lama.id, Modifier.size(56.dp), sudut = 14.dp)
                            Spacer(Modifier.width(12.dp))
                            Column {
                                Text("Pengganti untuk", style = MaterialTheme.typography.labelLarge, color = cs.onSurfaceVariant)
                                Text(lama.nama, style = MaterialTheme.typography.titleMedium)
                            }
                        }
                    }
                    DaftarPilih(dasar) { g ->
                        val baru = ItemSesi(g.id, g.n)
                        // baca ulang isinya supaya ketukan cepat berturut-turut tidak ada yang hilang
                        val kini = Isi.sesi(sesiId)
                        if (kini != null && ganti != null) {
                            Store.ubahSesi(kini, Store.isiSesi(kini).mapIndexed { i, x -> if (i == ganti) baru else x })
                            aksi.kembali()
                        } else if (kini != null) {
                            Store.ubahSesi(kini, Store.isiSesi(kini) + baru)
                            ditambah++
                        }
                    }
                }
            }
        }
        if (ganti == null) {
            Tengah {
                Box(Modifier.navigationBarsPadding().padding(horizontal = 18.dp, vertical = 12.dp)) {
                    TombolBesar(
                        if (ditambah == 0) "Selesai" else "Selesai · $ditambah ditambahkan",
                        ikon = Icons.Rounded.Check, onClick = aksi.kembali, gradasi = GradasiToska,
                    )
                }
            }
        }
    }
}

@Composable
private fun DaftarPilih(dasar: List<Gerakan>, onPilih: (Gerakan) -> Unit) {
    val cs = MaterialTheme.colorScheme
    var kat by rememberSaveable { mutableStateOf("") }
    var cari by rememberSaveable { mutableStateOf("") }
    val daftar = saringGerakan(dasar, kat, cari)
    Column(Modifier.fillMaxSize()) {
        CariGerakan(cari, { cari = it }, kat, { kat = it })
        LazyColumn(contentPadding = PaddingValues(start = 18.dp, end = 18.dp, top = 4.dp, bottom = 24.dp)) {
            itemsIndexed(daftar, key = { _, g -> g.id }) { _, g ->
                Row(Modifier.clickable { onPilih(g) }, verticalAlignment = Alignment.CenterVertically) {
                    GambarGerakan(g.id, Modifier.padding(vertical = 8.dp).size(80.dp), sudut = 16.dp)
                    Spacer(Modifier.width(14.dp))
                    Column(Modifier.weight(1f)) {
                        Text(g.nama, style = MaterialTheme.typography.titleMedium, maxLines = 2, overflow = TextOverflow.Ellipsis)
                        Text(
                            "${Isi.namaKategori(g.kat)} · ${NAMA_LEVEL[(g.level - 1).coerceIn(0, 2)]}",
                            style = MaterialTheme.typography.bodyMedium, color = cs.onSurfaceVariant,
                        )
                        Text(g.otot, style = MaterialTheme.typography.labelMedium, color = cs.onSurfaceVariant, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    }
                    Icon(Icons.Rounded.Add, "Pilih ${g.nama}", tint = cs.primary, modifier = Modifier.padding(8.dp))
                }
                HorizontalDivider(color = cs.outlineVariant, modifier = Modifier.padding(start = 94.dp))
            }
        }
    }
}
