package com.bugarku.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.bugarku.app.data.Isi
import com.bugarku.app.data.Store
import com.bugarku.app.data.jumlahUntuk
import com.bugarku.app.data.teksJumlah
import com.bugarku.app.peraga.Otot

// urut dari atas ke bawah badan
private val OTOT_DEPAN = listOf(
    Otot.BAHU, Otot.DADA, Otot.BISEP, Otot.LENGAN_BAWAH, Otot.PERUT, Otot.OBLIK, Otot.PAHA_DALAM, Otot.PAHA_DEPAN,
)
private val OTOT_BELAKANG = listOf(
    Otot.LEHER, Otot.PUNGGUNG_ATAS, Otot.TRISEP, Otot.PUNGGUNG_BAWAH, Otot.BOKONG, Otot.PAHA_BELAKANG, Otot.BETIS,
)

/** Peta otot: pilih otot, badannya berputar memperlihatkan letaknya, dan muncul gerakan yang melatihnya. */
@Composable
fun PetaOtot(aksi: Aksi) {
    val cs = MaterialTheme.colorScheme
    var kunci by rememberSaveable { mutableStateOf(Otot.PERUT.kunci) }
    val otot = Otot.dari(kunci) ?: Otot.PERUT
    val kendali = rememberKendali()
    LaunchedEffect(otot) {
        // sudut bawaan pose berdiri = agak dari kanan depan
        kendali.arahkan(
            when {
                otot.belakang -> 175f
                otot == Otot.OBLIK -> -25f
                else -> 22f
            }
        )
    }
    val nilai = remember(otot) { Otot.nilai(listOf(otot), emptyList()) }
    val daftar = remember(otot) { Isi.untukOtot(otot) }
    val tinggi = (LocalConfiguration.current.screenHeightDp * 0.44f).dp.coerceIn(330.dp, 470.dp)

    Column(Modifier.fillMaxSize()) {
        Box(Modifier.fillMaxWidth().height(tinggi).padding(horizontal = 18.dp)) {
            Peraga3D(
                GERAK_DIAM, nilai, Modifier.fillMaxSize(),
                kendali = kendali, modeOtot = true, geserTegak = true, sudut = 26.dp,
            )
            KolomOtot("Depan", OTOT_DEPAN, otot, Modifier.align(Alignment.CenterStart)) { kunci = it.kunci }
            KolomOtot("Belakang", OTOT_BELAKANG, otot, Modifier.align(Alignment.CenterEnd), kanan = true) { kunci = it.kunci }
        }
        LazyColumn(contentPadding = PaddingValues(start = 18.dp, end = 18.dp, top = 14.dp, bottom = 24.dp)) {
            item(key = "judul") {
                Text(otot.nama, style = MaterialTheme.typography.titleLarge)
                Text(
                    "${daftar.size} gerakan untuk otot ini", style = MaterialTheme.typography.bodyMedium,
                    color = cs.onSurfaceVariant, modifier = Modifier.padding(bottom = 4.dp),
                )
            }
            items(daftar, key = { it.id }) { g ->
                val n = Store.jumlahGerakan(g.id) ?: jumlahUntuk(g, g.n, Store.level, 1.0)
                BarisGerakan(
                    g, teksJumlah(g, n),
                    keterangan = if (otot in g.utama) "Otot utama" else "Otot pendukung",
                ) { aksi.buka(Layar.DetailGerakan(g.id)) }
                HorizontalDivider(color = cs.outlineVariant, modifier = Modifier.padding(start = 106.dp))
            }
        }
    }
}

/** Daftar otot di sisi badan, seperti bagan anatomi. */
@Composable
private fun KolomOtot(judul: String, daftar: List<Otot>, pilih: Otot, modifier: Modifier, kanan: Boolean = false, onPilih: (Otot) -> Unit) {
    val cs = MaterialTheme.colorScheme
    Column(
        modifier.padding(horizontal = 10.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
        horizontalAlignment = if (kanan) Alignment.End else Alignment.Start,
    ) {
        Text(judul, style = MaterialTheme.typography.labelMedium, color = cs.onSurfaceVariant, modifier = Modifier.padding(horizontal = 6.dp))
        daftar.forEach { o ->
            val aktif = o == pilih
            Text(
                o.nama.substringBefore(" ("),
                style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.SemiBold, maxLines = 1,
                color = if (aktif) cs.onPrimary else cs.onSurface,
                modifier = Modifier.clip(CircleShape)
                    .background(if (aktif) cs.primary else cs.surfaceContainerLowest.copy(alpha = 0.82f))
                    .clickable { onPilih(o) }.padding(horizontal = 11.dp, vertical = 8.dp),
            )
        }
    }
}
