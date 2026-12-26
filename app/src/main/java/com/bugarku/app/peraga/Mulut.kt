package com.bugarku.app.peraga

import android.os.SystemClock
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min

/** Gerak bibir Naya, mengikuti rekaman suara yang sedang diputar. */
object Mulut {
    /** Banyaknya angka pola per detik (sama dengan tools/suara/kemas.py). */
    private const val LAJU = 25

    /** Suara baru terdengar sesaat setelah diputar. */
    private const val JEDA_MS = 70L

    /** Satu rekaman: [angka] pola bibirnya, [mulai] saat terdengar, [sejak] saat Naya mulai bicara (bisa beberapa rekaman lalu). */
    private class Pola(val angka: String, val mulai: Long, val sejak: Long) {
        val habis: Long get() = mulai + angka.length * 1000L / LAJU
    }

    @Volatile private var pola: Pola? = null

    /** Mulai mengikuti [angka]: satu angka heksadesimal (0 tertutup, f terbuka lebar) tiap 1/25 detik. */
    fun ikuti(angka: String) {
        val kini = SystemClock.uptimeMillis()
        val lama = pola
        val sejak = if (lama != null && kini - lama.habis < SAMBUNG) lama.sejak else kini
        pola = Pola(angka, kini + JEDA_MS, sejak)
    }

    /** Suaranya dipotong: bibir langsung menutup. */
    fun diam() {
        val lama = pola ?: return
        val kini = SystemClock.uptimeMillis()
        if (kini < lama.habis) pola = Pola("", kini, lama.sejak)
    }

    /** Seberapa terbuka mulutnya saat ini, 0 sampai 1. */
    fun buka(): Float {
        val p = pola ?: return 0f
        val x = (SystemClock.uptimeMillis() - p.mulai) * LAJU / 1000f
        val i = floor(x).toInt()
        if (i < -1 || i >= p.angka.length) return 0f
        val a = nilai(p.angka, i)
        return (a + (nilai(p.angka, i + 1) - a) * (x - i)) / 15f
    }

    /** Sedang bicara atau tidak, 0 sampai 1; memudar halus sesudah kalimatnya habis. */
    fun bicara(): Float {
        val p = pola ?: return 0f
        val kini = SystemClock.uptimeMillis()
        val masuk = (kini - p.sejak) / 120f
        val keluar = 1f - (kini - p.habis - SAMBUNG) / 250f
        return max(0f, min(1f, min(masuk, keluar)))
    }

    /** Jeda antar potongan kalimat yang masih dianggap satu ucapan. */
    private const val SAMBUNG = 320L

    private fun nilai(s: String, i: Int): Float =
        if (i < 0 || i >= s.length) 0f else Character.digit(s[i], 16).coerceAtLeast(0).toFloat()
}
