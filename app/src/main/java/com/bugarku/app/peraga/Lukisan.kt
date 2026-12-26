package com.bugarku.app.peraga

import android.content.res.AssetManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.opengl.GLES20
import android.opengl.GLES30
import android.opengl.GLUtils
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.PI
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt
import kotlin.math.sin
import org.json.JSONArray
import org.json.JSONObject

/** Bagian gambar Naya yang terlihat di layar selebar [lebar] dan setinggi [tinggi], dalam piksel gambar. */
class BingkaiLukisan(lebar: Int, tinggi: Int) {
    val w: Float
    val h: Float
    val x: Float
    val y: Float

    init {
        val bentuk = lebar.toFloat() / max(1, tinggi)
        // tinggi yang ditampilkan kira-kira tetap (kepala sampai pinggang); layar lebar melihat lebih banyak latar
        var l = (BAGIAN * bentuk).coerceIn(LEBAR_MIN, UKURAN_X)
        if (l / bentuk > UKURAN_Y - ATAS) l = (UKURAN_Y - ATAS) * bentuk
        w = l
        h = l / bentuk
        x = (TENGAH - l / 2f).coerceIn(0f, UKURAN_X - l)
        y = ATAS
    }

    companion object {
        /** Ukuran gambar lengkapnya, sama dengan assets/naya/susunan.json. */
        const val UKURAN_X = 1728f
        const val UKURAN_Y = 1880f
        private const val BAGIAN = 1500f
        private const val LEBAR_MIN = 1210f
        private const val TENGAH = 876f
        private const val ATAS = 46f
    }
}

/**
 * Naya 2.5D: gambar diam yang bernapas, berkedip, rambutnya bergerak, dan bibirnya mengikuti suara.
 * Gambarnya dipecah dan dikemas oleh tools/naya2d. Dipanggil hanya dari utas GL.
 */
internal class Lukisan(private val aset: AssetManager) {
    private val program = Program(teks("naya.vert"), teks("naya.frag"))
    private val s = JSONObject(teks("susunan.json"))
    private val badanKotak = kotak("badan")
    private val mataKiri = kotak("mataKiri")
    private val mataKanan = kotak("mataKanan")
    private val mulut = kotak("mulut")
    private val wajahUk = s.getJSONArray("wajah")
    private val barisMataKanan = s.getInt("barisMataKanan").toFloat()
    private val barisMulut = s.getInt("barisMulut").toFloat()
    private val kolomMulut = s.getInt("kolomMulut")
    private val petaUk = s.getJSONArray("peta")
    private val vao: Int
    private val badan = gambar("badan.webp")
    private val latar = gambar("latar.webp")
    private val wajah = gambar("wajah.webp")
    private val petaA: Int
    private val petaB: Int

    init {
        val a = IntArray(1)
        GLES30.glGenVertexArrays(1, a, 0)
        vao = a[0]
        val isi = aset.open("naya/peta.bin").use { it.readBytes() }
        petaA = peta(isi, 0)
        petaB = peta(isi, isi.size / 2)
    }

    private fun teks(nama: String) = aset.open("naya/$nama").use { String(it.readBytes(), Charsets.UTF_8) }

    private fun kotak(nama: String): FloatArray {
        val a: JSONArray = s.getJSONArray(nama)
        return FloatArray(4) { a.getDouble(it).toFloat() }
    }

    private fun aturTekstur(apa: Int, nilai: Int) = GLES20.glTexParameteri(GLES20.GL_TEXTURE_2D, apa, nilai)

    private fun baru(): Int {
        val t = IntArray(1)
        GLES20.glGenTextures(1, t, 0)
        GLES20.glBindTexture(GLES20.GL_TEXTURE_2D, t[0])
        aturTekstur(GLES20.GL_TEXTURE_WRAP_S, GLES20.GL_CLAMP_TO_EDGE)
        aturTekstur(GLES20.GL_TEXTURE_WRAP_T, GLES20.GL_CLAMP_TO_EDGE)
        aturTekstur(GLES20.GL_TEXTURE_MAG_FILTER, GLES20.GL_LINEAR)
        return t[0]
    }

    private fun gambar(nama: String): Int {
        val o = BitmapFactory.Options()
        o.inScaled = false
        o.inPreferredConfig = Bitmap.Config.ARGB_8888
        val b = aset.open("naya/$nama").use { BitmapFactory.decodeStream(it, null, o) } ?: error("Gambar $nama tidak terbaca")
        val t = baru()
        GLUtils.texImage2D(GLES20.GL_TEXTURE_2D, 0, b, 0)
        b.recycle()
        GLES20.glGenerateMipmap(GLES20.GL_TEXTURE_2D)
        aturTekstur(GLES20.GL_TEXTURE_MIN_FILTER, GLES20.GL_LINEAR_MIPMAP_LINEAR)
        return t
    }

    private fun peta(isi: ByteArray, mulai: Int): Int {
        val w = petaUk.getInt(0)
        val h = petaUk.getInt(1)
        val b = ByteBuffer.allocateDirect(w * h * 4).order(ByteOrder.nativeOrder())
        b.put(isi, mulai, w * h * 4)
        b.position(0)
        val t = baru()
        aturTekstur(GLES20.GL_TEXTURE_MIN_FILTER, GLES20.GL_LINEAR)
        GLES20.glPixelStorei(GLES20.GL_UNPACK_ALIGNMENT, 4)
        GLES20.glTexImage2D(GLES20.GL_TEXTURE_2D, 0, GLES20.GL_RGBA, w, h, 0, GLES20.GL_RGBA, GLES20.GL_UNSIGNED_BYTE, b)
        return t
    }

    /** Sudut fase gelombang dengan waktu ulang [ulang] detik. */
    private fun fase(t: Double, ulang: Double, geser: Double = 0.0): Float = ((t / ulang) % 1.0 * 2.0 * PI + geser).toFloat()

    fun gambar(v: Tampilan, lebar: Int, tinggi: Int) {
        val t = v.waktuMuka.toDouble()
        val bicara = Mulut.bicara()
        val senyum = senyum(v.waktuMuka)
        // sambil bicara kepalanya mengangguk kecil; saat tersenyum kepalanya sedikit terangkat
        val angguk = -0.10f * sin(fase(t, 0.91)) * bicara - 0.35f * senyum
        val napas = 0.5f - 0.5f * sin(fase(t, 3.8, PI / 2))
        val putar = (0.85f * sin(fase(t, 7.3)) + 0.35f * sin(fase(t, 4.1, 1.0)) + angguk * 0.9f) * (PI / 180.0).toFloat()

        GLES20.glBindFramebuffer(GLES20.GL_FRAMEBUFFER, 0)
        GLES20.glViewport(0, 0, lebar, tinggi)
        GLES20.glDisable(GLES20.GL_DEPTH_TEST)
        GLES20.glDisable(GLES20.GL_BLEND)
        GLES20.glDisable(GLES20.GL_CULL_FACE)
        val b = BingkaiLukisan(lebar, tinggi)
        val p = program
        p.pakai()
        p.v4("uKamera", b.x, b.y, b.w, b.h)
        p.v2("uPetaUk", petaUk.getInt(0) * petaUk.getInt(2).toFloat(), petaUk.getInt(1) * petaUk.getInt(2).toFloat())
        p.v2("uLatarUk", BingkaiLukisan.UKURAN_X, BingkaiLukisan.UKURAN_Y)
        p.v2("uWajahUk", wajahUk.getInt(0).toFloat(), wajahUk.getInt(1).toFloat())
        p.v4("uBadanKotak", badanKotak)
        p.v4("uKepala", putar, angguk * 3.2f + 1.2f * sin(fase(t, 5.2, 0.6)), 868f, 690f)
        p.v2("uNapas", 5.2f * napas, 0.0052f * napas)
        p.v3("uRambut", floatArrayOf(fase(t, 3.3), fase(t, 1.9, 1.0), fase(t, 2.3)))
        p.v3("uKain", floatArrayOf(3.4f * sin(fase(t, 2.9, 0.8)), 1.4f * sin(fase(t, 2.5)), 3.2f * sin(fase(t, 2.6, 2.0))))
        p.v4("uMataKi", mataKiri)
        p.v4("uMataKa", mataKanan)
        p.v4("uMulut", mulut)
        val mata = if (senyum >= 0.99f) MATA_SENYUM else (max(Ekspresi.kedip(v.waktuMuka), senyum) * MATA_TUTUP).roundToInt()
        p.v3("uUbinKi", floatArrayOf(mata * mataKiri[2], 0f, if (mata > 0) 1f else 0f))
        p.v3("uUbinKa", floatArrayOf(mata * mataKanan[2], barisMataKanan, if (mata > 0) 1f else 0f))
        val buka = (Mulut.buka() * BUKAAN).roundToInt().coerceIn(0, BUKAAN)
        val i = (Mulut.bulat() * 2f).roundToInt() * BUKAAN + max(buka, 1) - 1
        p.v3("uUbinMulut", floatArrayOf(i % kolomMulut * mulut[2], barisMulut + i / kolomMulut * mulut[3], if (buka > 0) 1f else 0f))
        // latar bergeser lebih lambat dari orangnya, jadi terasa ada jaraknya
        p.v4("uLatarGeser", b.x + b.w / 2f, b.y + b.h / 2f, 5f * sin(fase(t, 9.0)), 1.035f)
        p.f("uRedup", if (v.gelap) 0.9f else 1f)
        listOf("uBadan" to badan, "uLatar" to latar, "uWajah" to wajah, "uPetaA" to petaA, "uPetaB" to petaB).forEachIndexed { k, (nama, tekstur) ->
            GLES20.glActiveTexture(GLES20.GL_TEXTURE0 + k)
            GLES20.glBindTexture(GLES20.GL_TEXTURE_2D, tekstur)
            p.i(nama, k)
        }
        GLES20.glActiveTexture(GLES20.GL_TEXTURE0)
        GLES30.glBindVertexArray(vao)
        GLES20.glDrawArrays(GLES20.GL_TRIANGLES, 0, 3)
        GLES30.glBindVertexArray(0)
    }

    /** Mata ikut tersenyum (0-1): sebentar sesudah selesai bicara, dan sesekali saat diam. */
    private fun senyum(t: Float): Float {
        val s = Mulut.sejakSelesai()
        val habisBicara = min((s - 0.15f) / 0.12f, (1.45f - s) / 0.14f)
        val u = t % 13f
        val sesekali = if (s < 0f) 0f else min((u - 9.4f) / 0.12f, (10.6f - u) / 0.14f)
        return max(habisBicara, sesekali).coerceIn(0f, 1f)
    }

    private companion object {
        /** Banyak bukaan mulut di wajah.webp untuk tiap bentuk bibir. */
        const val BUKAAN = 9

        /** Urutan mata di wajah.webp: 0 terbuka ... 5 tertutup, lalu 6 tersenyum. */
        const val MATA_TUTUP = 5
        const val MATA_SENYUM = 6
    }
}
