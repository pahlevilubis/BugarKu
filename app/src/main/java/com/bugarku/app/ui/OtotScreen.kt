package com.bugarku.app.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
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
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.unit.dp
import com.bugarku.app.data.Isi
import com.bugarku.app.data.Store
import com.bugarku.app.data.jumlahUntuk
import com.bugarku.app.data.teksJumlah
import com.bugarku.app.peraga.Otot

/** Peta otot: pilih otot, badannya berputar memperlihatkan letaknya, dan muncul gerakan yang melatihnya. */
@OptIn(ExperimentalLayoutApi::class)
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
    val tinggi = (LocalConfiguration.current.screenHeightDp * 0.42f).dp.coerceIn(240.dp, 440.dp)

    Column(Modifier.fillMaxSize()) {
        Peraga3D(
            GERAK_DIAM, nilai, Modifier.fillMaxWidth().height(tinggi).padding(horizontal = 18.dp),
            kendali = kendali, modeOtot = true, geserTegak = true, sudut = 26.dp,
        )
        LazyColumn(contentPadding = PaddingValues(start = 18.dp, end = 18.dp, top = 12.dp, bottom = 24.dp)) {
            item(key = "pilihan") {
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Otot.entries.forEach { o ->
                        Pilihan(o.nama.substringBefore(" ("), o == otot, { kunci = o.kunci })
                    }
                }
                Text(otot.nama, style = MaterialTheme.typography.titleLarge, modifier = Modifier.padding(top = 18.dp))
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
