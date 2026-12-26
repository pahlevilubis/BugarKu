package com.bugarku.app.peraga

import kotlin.math.PI
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin

/** Suasana muka Naya. */
enum class Suasana {
    /** Tersenyum tipis, berkedip biasa. */
    SANTAI,

    /** Sedang latihan: alis tegas, napas lewat mulut. */
    TEKAD,

    /** Senang: senyum lebar, sesekali mata ikut tersenyum. */
    GEMBIRA,

    /** Peregangan: mata terpejam lembut. */
    TENANG,
}

/** Bobot ekspresi muka tiap saat. Urutannya sama dengan tools/peraga3d/naya_dasar.py (MORF). */
internal object Ekspresi {
    const val JUMLAH = 12
    private const val KEDIP = 0
    private const val MATA_SENYUM = 1
    private const val SENYUM = 2
    private const val GEMBIRA = 3
    private const val A = 4
    private const val O = 5
    private const val ALIS_NAIK = 6
    private const val ALIS_SENYUM = 7
    private const val ALIS_TEKAD = 8

    /** Bobot kedipan pada detik [t]: mata berkedip tiap 2,3 sampai 5 detik, kadang dua kali. */
    fun kedip(t: Float): Float {
        var hasil = 0f
        // jadwal tetap 17 detik yang diulang, cukup acak untuk mata
        val u = t % 17f
        for (k in JADWAL) {
            val d = u - k
            if (d in 0f..0.24f) hasil = max(hasil, if (d < 0.08f) d / 0.08f else if (d < 0.12f) 1f else 1f - (d - 0.12f) / 0.12f)
        }
        return hasil
    }

    private val JADWAL = floatArrayOf(1.4f, 4.9f, 5.25f, 8.1f, 11.6f, 14.2f)

    /** Isi [w] dengan bobot untuk [s] pada detik [t]. */
    fun hitung(s: Suasana, t: Float, w: FloatArray) {
        w.fill(0f)
        val kd = kedip(t)
        when (s) {
            Suasana.SANTAI -> {
                w[SENYUM] = 0.50f
                w[ALIS_SENYUM] = 0.40f
                w[KEDIP] = kd
            }
            Suasana.TEKAD -> {
                val napas = 0.5f + 0.5f * sin(t * 2f * PI.toFloat() / 2.2f)
                w[ALIS_TEKAD] = 0.22f
                w[SENYUM] = 0.28f * (1f - napas)
                w[O] = 0.34f * napas
                w[KEDIP] = kd
            }
            Suasana.GEMBIRA -> {
                // tiap 4 detik mata ikut tersenyum sebentar
                val u = t % 4.2f
                val m = min(1f, max(0f, min((u - 2.4f) / 0.12f, (3.7f - u) / 0.14f)))
                w[GEMBIRA] = 0.78f
                w[ALIS_SENYUM] = 0.85f
                w[ALIS_NAIK] = 0.12f
                w[MATA_SENYUM] = m
                w[KEDIP] = kd * (1f - m)
            }
            Suasana.TENANG -> {
                // mata terpejam beberapa saat, lalu terbuka sambil tersenyum
                val u = t % 10f
                val m = min(1f, max(0f, min((u - 1.8f) / 0.5f, (7.6f - u) / 0.45f)))
                w[SENYUM] = 0.60f
                w[ALIS_SENYUM] = 0.55f
                w[KEDIP] = max(0.97f * m, kd)
            }
        }
        w[A] = 0f
    }

    /**
     * Sedang bicara sebesar [aktif] (0-1) dengan mulut terbuka [buka] (0-1) pada detik [t]. Senyum lebar yang mulutnya sudah
     * terbuka diganti senyum tertutup dulu, supaya gerak bibirnya kelihatan.
     */
    fun bicara(aktif: Float, buka: Float, t: Float, w: FloatArray) {
        if (aktif <= 0f) return
        w[SENYUM] = max(w[SENYUM], 0.62f * w[GEMBIRA] * aktif) * (1f - 0.45f * buka)
        w[GEMBIRA] *= 1f - 0.9f * aktif
        // sesekali bibirnya membulat, supaya tidak hanya buka-tutup
        val bulat = 0.5f + 0.5f * sin(t * 9f)
        w[A] = buka * (0.62f - 0.22f * bulat)
        w[O] = w[O] * (1f - aktif) + buka * 0.30f * bulat
    }
}
