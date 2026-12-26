package com.bugarku.app.peraga

import android.content.res.AssetManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.opengl.GLES20
import android.opengl.GLES30
import android.opengl.GLUtils
import android.util.Log
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlin.math.sqrt
import kotlin.math.tan

private const val D2R = (PI / 180.0).toFloat()
private const val MESH_MATRAS = 0
private const val MESH_DINDING = 2
private const val MESH_BOTOL = 3
private const val FOV = 24f

/** Yang harus digambar pada satu frame. */
internal class Adegan {
    var model = "wanita"
    var gerak: GerakData? = null
    var pos = 0f
    var yaw = 0f
    var pitch = 0f
    var zoom = 1f
    var modeOtot = 0f
    var gelap = false
    /** Tukar kiri-kanan (untuk memperlihatkan sisi kiri). */
    var cermin = false
    /** Kekuatan 16 kelompok otot (0..1), lihat [Otot]. */
    var otot: FloatArray = FloatArray(16)
    /** Bobot ekspresi muka (hanya Naya), lihat [Ekspresi]. */
    val ekspresi = FloatArray(Ekspresi.JUMLAH)
    /** Geser gambar, dalam satuan setengah lebar / setengah tinggi layar. */
    var geserX = 0f
    var geserY = 0f
    /** Tanpa latar studio: yang di belakang layar peraga tetap terlihat. */
    var tembus = false
}

/** Matriks 4x4 kolom-mayor, sama dengan versi web (tools/peraga3d/web/peraga.js). */
private object M4 {
    fun kali(a: FloatArray, b: FloatArray): FloatArray {
        val o = FloatArray(16)
        for (c in 0..3) for (r in 0..3) {
            var s = 0f
            for (k in 0..3) s += a[k * 4 + r] * b[c * 4 + k]
            o[c * 4 + r] = s
        }
        return o
    }

    fun perspektif(fovy: Float, asp: Float, n: Float, f: Float): FloatArray {
        val t = 1f / tan(fovy / 2f)
        val o = FloatArray(16)
        o[0] = t / asp
        o[5] = t
        o[10] = (f + n) / (n - f)
        o[11] = -1f
        o[14] = 2f * f * n / (n - f)
        return o
    }

    fun orto(w: Float, h: Float, n: Float, f: Float): FloatArray {
        val o = FloatArray(16)
        o[0] = 1f / w
        o[5] = 1f / h
        o[10] = -2f / (f - n)
        o[14] = -(f + n) / (f - n)
        o[15] = 1f
        return o
    }

    fun lihat(mata: FloatArray, ke: FloatArray, atas: FloatArray): FloatArray {
        val z = satuan(floatArrayOf(mata[0] - ke[0], mata[1] - ke[1], mata[2] - ke[2]))
        val x = satuan(silang(atas, z))
        val y = silang(z, x)
        return floatArrayOf(
            x[0], y[0], z[0], 0f, x[1], y[1], z[1], 0f, x[2], y[2], z[2], 0f,
            -titik(x, mata), -titik(y, mata), -titik(z, mata), 1f,
        )
    }

    fun titik(a: FloatArray, b: FloatArray) = a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

    fun silang(a: FloatArray, b: FloatArray) = floatArrayOf(
        a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0],
    )

    fun satuan(a: FloatArray): FloatArray {
        val l = max(1e-9f, sqrt(titik(a, a)))
        return floatArrayOf(a[0] / l, a[1] / l, a[2] / l)
    }

    fun arah(yaw: Float, el: Float) = floatArrayOf(cos(yaw) * cos(el), sin(yaw) * cos(el), sin(el))
}

/** Peta otot satu bahan: tiap teksel menyimpan sampai dua otot beserta bobotnya. */
private class PetaOtot(val n: Int, val piksel: IntArray, val tekstur: Int) {
    /** Nilai otot yang terakhir disusun ke tekstur. */
    var terakhir: FloatArray? = null
}

private class ModelGl(
    val data: ModelData, val vao: Int, val warna: IntArray, val detail: IntArray, val otot: Array<PetaOtot>, val muka: MukaGl? = null,
)

/** Muka Naya: titik yang sama, ditambah geseran ekspresi yang disusun ulang setiap ekspresinya berubah. */
private class MukaGl(val vao: Int, val penyangga: Int, n: Int) {
    val geser = FloatArray(n * 3)
    val isi: ByteBuffer = ByteBuffer.allocateDirect(n * 12).order(ByteOrder.nativeOrder())
    val terakhir = FloatArray(Ekspresi.JUMLAH) { -1f }
}

private class BendaGl(val vao: Int, val nIndeks: Int)

/** Bidang gambar multisample (4 contoh per piksel) yang lalu disalin ke layar dengan tepi halus. */
private class Penghalus {
    val contoh: Int
    private var fb = 0
    private var warna = 0
    private var dalam = 0
    private var lebar = 0
    private var tinggi = 0

    init {
        val n = IntArray(1)
        GLES20.glGetIntegerv(GLES30.GL_MAX_SAMPLES, n, 0)
        contoh = min(4, n[0])
    }

    /** Nomor bidang gambar untuk ukuran ini, atau -1 kalau HP tidak sanggup. */
    fun siapkan(w: Int, h: Int): Int {
        if (contoh < 2) return -1
        if (fb != 0 && w == lebar && h == tinggi) return fb
        val a = IntArray(2)
        if (fb != 0) {
            GLES20.glDeleteFramebuffers(1, intArrayOf(fb), 0)
            GLES20.glDeleteRenderbuffers(2, intArrayOf(warna, dalam), 0)
        }
        GLES20.glGenRenderbuffers(2, a, 0)
        warna = a[0]
        dalam = a[1]
        GLES20.glBindRenderbuffer(GLES20.GL_RENDERBUFFER, warna)
        GLES30.glRenderbufferStorageMultisample(GLES20.GL_RENDERBUFFER, contoh, GLES30.GL_RGBA8, w, h)
        GLES20.glBindRenderbuffer(GLES20.GL_RENDERBUFFER, dalam)
        GLES30.glRenderbufferStorageMultisample(GLES20.GL_RENDERBUFFER, contoh, GLES30.GL_DEPTH_COMPONENT24, w, h)
        GLES20.glGenFramebuffers(1, a, 0)
        fb = a[0]
        GLES20.glBindFramebuffer(GLES20.GL_FRAMEBUFFER, fb)
        GLES20.glFramebufferRenderbuffer(GLES20.GL_FRAMEBUFFER, GLES20.GL_COLOR_ATTACHMENT0, GLES20.GL_RENDERBUFFER, warna)
        GLES20.glFramebufferRenderbuffer(GLES20.GL_FRAMEBUFFER, GLES20.GL_DEPTH_ATTACHMENT, GLES20.GL_RENDERBUFFER, dalam)
        if (GLES20.glCheckFramebufferStatus(GLES20.GL_FRAMEBUFFER) != GLES20.GL_FRAMEBUFFER_COMPLETE) return -1
        lebar = w
        tinggi = h
        return fb
    }

    fun salinKeLayar() {
        GLES20.glBindFramebuffer(GLES30.GL_READ_FRAMEBUFFER, fb)
        GLES20.glBindFramebuffer(GLES30.GL_DRAW_FRAMEBUFFER, 0)
        GLES30.glBlitFramebuffer(0, 0, lebar, tinggi, 0, 0, lebar, tinggi, GLES20.GL_COLOR_BUFFER_BIT, GLES20.GL_NEAREST)
        GLES30.glInvalidateFramebuffer(GLES30.GL_READ_FRAMEBUFFER, 2, intArrayOf(GLES20.GL_COLOR_ATTACHMENT0, GLES20.GL_DEPTH_ATTACHMENT), 0)
        GLES20.glBindFramebuffer(GLES20.GL_FRAMEBUFFER, 0)
    }
}

internal class Program(vert: String, frag: String) {
    val id: Int = GLES20.glCreateProgram()
    private val lokasi = HashMap<String, Int>()

    init {
        for ((jenis, isi) in listOf(GLES20.GL_VERTEX_SHADER to vert, GLES20.GL_FRAGMENT_SHADER to frag)) {
            val s = GLES20.glCreateShader(jenis)
            GLES20.glShaderSource(s, isi)
            GLES20.glCompileShader(s)
            val ok = IntArray(1)
            GLES20.glGetShaderiv(s, GLES20.GL_COMPILE_STATUS, ok, 0)
            check(ok[0] != 0) { "Shader gagal: " + GLES20.glGetShaderInfoLog(s) }
            GLES20.glAttachShader(id, s)
            GLES20.glDeleteShader(s)
        }
        GLES20.glLinkProgram(id)
        val ok = IntArray(1)
        GLES20.glGetProgramiv(id, GLES20.GL_LINK_STATUS, ok, 0)
        check(ok[0] != 0) { "Program gagal: " + GLES20.glGetProgramInfoLog(id) }
    }

    fun pakai() = GLES20.glUseProgram(id)
    private fun l(nama: String): Int = lokasi.getOrPut(nama) { GLES20.glGetUniformLocation(id, nama) }
    fun m4(nama: String, m: FloatArray) = GLES20.glUniformMatrix4fv(l(nama), 1, false, m, 0)
    fun v4(nama: String, v: FloatArray, n: Int = v.size / 4) = GLES20.glUniform4fv(l(nama), n, v, 0)
    fun v4(nama: String, a: Float, b: Float, c: Float, d: Float) = GLES20.glUniform4f(l(nama), a, b, c, d)
    fun v2(nama: String, a: Float, b: Float) = GLES20.glUniform2f(l(nama), a, b)
    fun v3(nama: String, v: FloatArray) = GLES20.glUniform3f(l(nama), v[0], v[1], v[2])
    fun f(nama: String, v: Float) = GLES20.glUniform1f(l(nama), v)
    fun i(nama: String, v: Int) = GLES20.glUniform1i(l(nama), v)
}

/**
 * Penggambar peraga 3D dengan OpenGL ES 3.0. Semua fungsi harus dipanggil dari utas GL
 * dengan konteks yang sedang aktif. Shader-nya ada di assets/peraga/shader.
 */
internal class Penggambar(private val aset: AssetManager) {
    /** Penghalus tepi buatan sendiri, dipakai kalau layar HP tidak menyediakannya. */
    private var penghalus: Penghalus? = null
    private var penghalusTeruji = false
    /** Banyak contoh per piksel; -1 = belum diperiksa. */
    private var contoh = -1

    private val badan = Program(teks("badan.vert"), teks("badan.frag"))
    private val peta = Program(teks("peta.vert"), teks("peta.frag"))
    private val benda = Program(teks("benda.vert"), teks("benda.frag"))
    private val petaBenda = Program(teks("benda.vert"), teks("peta.frag"))
    private val lantai = Program(teks("lantai.vert"), teks("lantai.frag"))
    private val latar = Program(teks("latar.vert"), teks("latar.frag"))
    private val anime by lazy { Program(teks("anime.vert"), teks("anime.frag")) }

    private val bayangan: Int
    private val fbBayangan: Int
    private val tinggi: Int
    private val fbTinggi: Int
    private val segiVao: Int
    private val mesh: List<BendaGl>
    private val model = HashMap<String, ModelGl>()
    private val gerakan = HashMap<String, Map<String, GerakData>>()
    private val pose = Pose()
    private val tulang = FloatArray(12 * MAKS_TULANG)

    init {
        val (t1, f1) = petaKedalaman(UKURAN_BAYANGAN, GLES30.GL_DEPTH_COMPONENT24, true)
        bayangan = t1
        fbBayangan = f1
        val (t2, f2) = petaKedalaman(UKURAN_TINGGI, GLES20.GL_DEPTH_COMPONENT16, false)
        tinggi = t2
        fbTinggi = f2

        segiVao = vaoBaru()
        val segi = ByteBuffer.allocateDirect(32).order(ByteOrder.nativeOrder())
        floatArrayOf(-1f, -1f, 1f, -1f, -1f, 1f, 1f, 1f).forEach { segi.putFloat(it) }
        segi.position(0)
        penyangga(GLES20.GL_ARRAY_BUFFER, segi)
        atribut(0, 2, GLES20.GL_FLOAT, false, 0, 0)

        mesh = BendaData.baca(byte("benda.bin")).map { b ->
            val v = vaoBaru()
            penyangga(GLES20.GL_ARRAY_BUFFER, b.titik)
            atribut(0, 3, GLES20.GL_FLOAT, false, BendaData.LANGKAH, 0)
            atribut(1, 3, GLES20.GL_BYTE, true, BendaData.LANGKAH, 12)
            atribut(2, 4, GLES20.GL_UNSIGNED_BYTE, true, BendaData.LANGKAH, 16)
            penyangga(GLES20.GL_ELEMENT_ARRAY_BUFFER, b.indeks)
            BendaGl(v, b.nIndeks)
        }
        GLES30.glBindVertexArray(0)
    }

    private fun byte(nama: String): ByteArray = aset.open("peraga/$nama").use { it.readBytes() }
    private fun teks(nama: String): String = String(byte("shader/$nama"), Charsets.UTF_8)

    /** Daftar gerakan untuk satu peraga (dibaca sekali). */
    fun gerak(nama: String, id: String): GerakData? =
        gerakan.getOrPut(nama) { GerakData.baca(byte("gerak_$nama.bin")) }[id]

    private fun vaoBaru(): Int {
        val a = IntArray(1)
        GLES30.glGenVertexArrays(1, a, 0)
        GLES30.glBindVertexArray(a[0])
        return a[0]
    }

    private fun penyangga(jenis: Int, isi: ByteBuffer, pakai: Int = GLES20.GL_STATIC_DRAW): Int {
        val a = IntArray(1)
        GLES20.glGenBuffers(1, a, 0)
        GLES20.glBindBuffer(jenis, a[0])
        GLES20.glBufferData(jenis, isi.remaining(), isi, pakai)
        return a[0]
    }

    private fun atribut(i: Int, n: Int, jenis: Int, normal: Boolean, langkah: Int, geser: Int) {
        GLES20.glEnableVertexAttribArray(i)
        GLES20.glVertexAttribPointer(i, n, jenis, normal, langkah, geser)
    }

    private fun petaKedalaman(n: Int, format: Int, bandingkan: Boolean): Pair<Int, Int> {
        val t = IntArray(1)
        GLES20.glGenTextures(1, t, 0)
        GLES20.glBindTexture(GLES20.GL_TEXTURE_2D, t[0])
        GLES30.glTexStorage2D(GLES20.GL_TEXTURE_2D, 1, format, n, n)
        val saring = if (bandingkan) GLES20.GL_LINEAR else GLES20.GL_NEAREST
        aturTekstur(GLES20.GL_TEXTURE_MIN_FILTER, saring)
        aturTekstur(GLES20.GL_TEXTURE_MAG_FILTER, saring)
        aturTekstur(GLES20.GL_TEXTURE_WRAP_S, GLES20.GL_CLAMP_TO_EDGE)
        aturTekstur(GLES20.GL_TEXTURE_WRAP_T, GLES20.GL_CLAMP_TO_EDGE)
        if (bandingkan) {
            aturTekstur(GLES30.GL_TEXTURE_COMPARE_MODE, GLES30.GL_COMPARE_REF_TO_TEXTURE)
            aturTekstur(GLES30.GL_TEXTURE_COMPARE_FUNC, GLES20.GL_LEQUAL)
        }
        val f = IntArray(1)
        GLES20.glGenFramebuffers(1, f, 0)
        GLES20.glBindFramebuffer(GLES20.GL_FRAMEBUFFER, f[0])
        GLES20.glFramebufferTexture2D(GLES20.GL_FRAMEBUFFER, GLES20.GL_DEPTH_ATTACHMENT, GLES20.GL_TEXTURE_2D, t[0], 0)
        GLES30.glDrawBuffers(1, intArrayOf(GLES20.GL_NONE), 0)
        GLES30.glReadBuffer(GLES20.GL_NONE)
        val status = GLES20.glCheckFramebufferStatus(GLES20.GL_FRAMEBUFFER)
        check(status == GLES20.GL_FRAMEBUFFER_COMPLETE) { "Peta kedalaman gagal: $status" }
        GLES20.glBindFramebuffer(GLES20.GL_FRAMEBUFFER, 0)
        return t[0] to f[0]
    }

    private fun aturTekstur(apa: Int, nilai: Int) = GLES20.glTexParameteri(GLES20.GL_TEXTURE_2D, apa, nilai)

    private fun bitmap(nama: String): Bitmap {
        val o = BitmapFactory.Options()
        o.inPremultiplied = false
        o.inScaled = false
        o.inPreferredConfig = Bitmap.Config.ARGB_8888
        return aset.open("peraga/tex/$nama.webp").use { BitmapFactory.decodeStream(it, null, o) }
            ?: error("Tekstur $nama tidak terbaca")
    }

    private fun tekstur(nama: String): Int {
        val b = bitmap(nama)
        val t = IntArray(1)
        GLES20.glGenTextures(1, t, 0)
        GLES20.glBindTexture(GLES20.GL_TEXTURE_2D, t[0])
        GLUtils.texImage2D(GLES20.GL_TEXTURE_2D, 0, b, 0)
        b.recycle()
        GLES20.glGenerateMipmap(GLES20.GL_TEXTURE_2D)
        aturTekstur(GLES20.GL_TEXTURE_MIN_FILTER, GLES20.GL_LINEAR_MIPMAP_LINEAR)
        aturTekstur(GLES20.GL_TEXTURE_MAG_FILTER, GLES20.GL_LINEAR)
        return t[0]
    }

    private fun petaOtot(nama: String): PetaOtot {
        val b = bitmap(nama)
        val n = b.width
        val p = IntArray(n * n)
        b.getPixels(p, 0, n, 0, 0, n, n)
        b.recycle()
        val t = IntArray(1)
        GLES20.glGenTextures(1, t, 0)
        return PetaOtot(n, p, t[0])
    }

    /** Gabungkan otot yang aktif jadi satu tekstur: R = bentuk otot, G = seberapa kuat bekerja. */
    private fun susunOtot(p: PetaOtot, aktif: FloatArray) {
        GLES20.glBindTexture(GLES20.GL_TEXTURE_2D, p.tekstur)
        if (p.terakhir === aktif) return
        p.terakhir = aktif
        val o = ByteArray(p.piksel.size * 2)
        for (i in p.piksel.indices) {
            val c = p.piksel[i]
            val id = (c shr 16) and 0xFF
            if (id == 0) continue
            val k1 = aktif[id shr 4]
            val k2 = aktif[id and 15]
            val a = if (k1 > 0f) (c shr 8) and 0xFF else 0
            val b = if (k2 > 0f) c and 0xFF else 0
            if (a >= b) {
                o[i * 2] = a.toByte()
                o[i * 2 + 1] = (k1 * 255f).toInt().toByte()
            } else {
                o[i * 2] = b.toByte()
                o[i * 2 + 1] = (k2 * 255f).toInt().toByte()
            }
        }
        val bb = ByteBuffer.allocateDirect(o.size).order(ByteOrder.nativeOrder())
        bb.put(o)
        bb.position(0)
        GLES20.glPixelStorei(GLES20.GL_UNPACK_ALIGNMENT, 1)
        GLES20.glTexImage2D(GLES20.GL_TEXTURE_2D, 0, GLES30.GL_RG8, p.n, p.n, 0, GLES30.GL_RG, GLES20.GL_UNSIGNED_BYTE, bb)
        GLES20.glPixelStorei(GLES20.GL_UNPACK_ALIGNMENT, 4)
        GLES20.glGenerateMipmap(GLES20.GL_TEXTURE_2D)
        aturTekstur(GLES20.GL_TEXTURE_MIN_FILTER, GLES20.GL_LINEAR_MIPMAP_LINEAR)
        aturTekstur(GLES20.GL_TEXTURE_MAG_FILTER, GLES20.GL_LINEAR)
    }

    /** Muat model & gerakan lebih awal. */
    fun siapkan(nama: String) {
        muatModel(nama)
        gerak(nama, "diam")
    }

    private fun muatModel(nama: String): ModelGl = model.getOrPut(nama) {
        val d = ModelData(byte("$nama.bin"))
        check(d.nTulang <= MAKS_TULANG) { "Tulang terlalu banyak" }
        if (d.jenis != null) return@getOrPut muatNaya(d)
        val v = vaoBaru()
        penyangga(GLES20.GL_ARRAY_BUFFER, d.posisi)
        atribut(0, 3, GLES20.GL_FLOAT, false, 0, 0)
        penyangga(GLES20.GL_ARRAY_BUFFER, d.uv)
        atribut(2, 2, GLES20.GL_FLOAT, false, 0, 0)
        penyangga(GLES20.GL_ARRAY_BUFFER, d.atribut)
        atribut(1, 3, GLES20.GL_BYTE, true, ModelData.LANGKAH, 8)
        atribut(3, 4, GLES20.GL_UNSIGNED_BYTE, false, ModelData.LANGKAH, 16)
        atribut(4, 4, GLES20.GL_UNSIGNED_BYTE, true, ModelData.LANGKAH, 20)
        penyangga(GLES20.GL_ELEMENT_ARRAY_BUFFER, d.indeks)
        GLES30.glBindVertexArray(0)
        val k = if (nama == "wanita") "f" else "m"
        GLES20.glActiveTexture(GLES20.GL_TEXTURE0)
        val warna = ArrayList<Int>()
        warna.add(tekstur("${k}_badan"))
        warna.add(tekstur("${k}_kepala"))
        if (d.grup.size > 2) warna.add(tekstur("${k}_rambut"))
        ModelGl(
            d, v, warna.toIntArray(),
            intArrayOf(tekstur("${k}_badan_n"), tekstur("${k}_kepala_n")),
            arrayOf(petaOtot("${k}_badan_o"), petaOtot("${k}_kepala_o")),
        )
    }

    private fun muatNaya(d: ModelData): ModelGl {
        GLES30.glBindVertexArray(0)
        val titik = penyangga(GLES20.GL_ARRAY_BUFFER, d.posisi)
        val uv = penyangga(GLES20.GL_ARRAY_BUFFER, d.uv)
        val lain = penyangga(GLES20.GL_ARRAY_BUFFER, d.atribut)
        val indeks = penyangga(GLES20.GL_ELEMENT_ARRAY_BUFFER, d.indeks)
        fun susun(): Int {
            val v = vaoBaru()
            GLES20.glBindBuffer(GLES20.GL_ARRAY_BUFFER, titik)
            atribut(0, 3, GLES20.GL_FLOAT, false, 0, 0)
            GLES20.glBindBuffer(GLES20.GL_ARRAY_BUFFER, uv)
            atribut(2, 2, GLES20.GL_FLOAT, false, 0, 0)
            GLES20.glBindBuffer(GLES20.GL_ARRAY_BUFFER, lain)
            atribut(1, 4, GLES20.GL_BYTE, true, ModelData.LANGKAH, 8)
            atribut(3, 4, GLES20.GL_UNSIGNED_BYTE, false, ModelData.LANGKAH, 16)
            atribut(4, 4, GLES20.GL_UNSIGNED_BYTE, true, ModelData.LANGKAH, 20)
            GLES20.glBindBuffer(GLES20.GL_ELEMENT_ARRAY_BUFFER, indeks)
            return v
        }
        val badan = susun()
        val muka = susun()
        val kosong = ByteBuffer.allocateDirect(d.nTitikMuka * 12).order(ByteOrder.nativeOrder())
        val geser = penyangga(GLES20.GL_ARRAY_BUFFER, kosong, GLES20.GL_DYNAMIC_DRAW)
        atribut(5, 3, GLES20.GL_FLOAT, false, 0, 0)
        GLES30.glBindVertexArray(0)
        GLES20.glActiveTexture(GLES20.GL_TEXTURE0)
        val warna = IntArray(TEKSTUR_NAYA.size) { tekstur("n_" + TEKSTUR_NAYA[it]) }
        return ModelGl(d, badan, warna, IntArray(0), arrayOf(petaOtot("n_badan_o")), MukaGl(muka, geser, d.nTitikMuka))
    }

    /** Tanya langsung ke layar yang sedang aktif, karena ada HP yang mengaku bisa padahal tidak. */
    private fun periksaPenghalus() {
        GLES20.glBindFramebuffer(GLES20.GL_FRAMEBUFFER, 0)
        val n = IntArray(1)
        GLES20.glGetIntegerv(GLES20.GL_SAMPLES, n, 0)
        contoh = if (n[0] > 1) n[0] else Penghalus().also { penghalus = it }.contoh
        Log.i("Peraga3D", "${GLES20.glGetString(GLES20.GL_RENDERER)}, contoh layar ${n[0]}, dipakai $contoh")
    }

    private class BendaSiap(val gl: BendaGl, val id: Int, val m: FloatArray)

    fun gambar(o: Adegan, lebar: Int, tinggiLayar: Int) {
        val g = o.gerak ?: return
        if (contoh < 0) periksaPenghalus()
        val m = muatModel(o.model)
        val kam = g.kam
        pose.hitung(m.data, g, o.pos, tulang)
        if (o.cermin) cerminkan(tulang, m.data.nTulang)

        // ── kamera & lampu ──
        val asp = lebar.toFloat() / tinggiLayar
        val yaw0 = kam[0] * D2R
        val yaw = (kam[0] + o.yaw) * D2R
        val el = (kam[1] + o.pitch).coerceIn(1.5f, 75f) * D2R
        val pusat = floatArrayOf(kam[2], if (o.cermin) -kam[3] else kam[3], kam[4])
        val ukuran = floatArrayOf(kam[5], kam[6], kam[7])
        val fov = FOV * D2R
        val jarak = jarakKamera(ukuran, yaw0, kam[1] * D2R, fov, asp) / o.zoom
        val cv = M4.arah(yaw, el)
        val mata = floatArrayOf(pusat[0] + cv[0] * jarak, pusat[1] + cv[1] * jarak, pusat[2] + cv[2] * jarak)
        val atas = floatArrayOf(0f, 0f, 1f)
        val vp = M4.kali(M4.perspektif(fov, asp, jarak * 0.2f, jarak * 3f + 400f), M4.lihat(mata, pusat, atas))
        tengahkan(vp, pusat, ukuran)
        for (k in 0..3) {
            vp[k * 4] += o.geserX * vp[k * 4 + 3]
            vp[k * 4 + 1] += o.geserY * vp[k * 4 + 3]
        }

        var sisi = 1f
        for (b in g.benda) {
            if (b.mesh == MESH_DINDING && b.m[0] * cos(yaw0 + 40f * D2R) + b.m[4] * sin(yaw0 + 40f * D2R) > -0.1f) sisi = -1f
        }
        // lampu ikut kamera, seolah orangnya berdiri di meja putar
        val kunci = M4.arah(yaw + sisi * 40f * D2R, 50f * D2R)
        val isi = M4.arah(yaw - sisi * 65f * D2R, 25f * D2R)
        val tepi = M4.arah(yaw + 180f * D2R, 35f * D2R)
        val r = sqrt(M4.titik(ukuran, ukuran)) + 12f
        val lampu = floatArrayOf(pusat[0] + kunci[0] * 400f, pusat[1] + kunci[1] * 400f, pusat[2] + kunci[2] * 400f)
        val cahaya = M4.kali(M4.orto(r, r, 400f - r * 1.6f, 400f + r * 2.2f), M4.lihat(lampu, pusat, atas))
        val rt = max(ukuran[0], ukuran[1]) + 40f
        val zt = 80f
        // dilihat dari bawah lantai: kedalaman = tinggi titik terendah badan (untuk bayangan lembut)
        val dariBawah = M4.kali(
            M4.orto(rt, rt, 10f, 10f + zt),
            M4.lihat(floatArrayOf(pusat[0], pusat[1], -10f), floatArrayOf(pusat[0], pusat[1], 100f), floatArrayOf(0f, 1f, 0f)),
        )
        val siap = g.benda.map { BendaSiap(mesh[it.mesh], it.mesh, matriksBenda(it, o.cermin)) }
        GLES20.glFrontFace(if (o.cermin) GLES20.GL_CW else GLES20.GL_CCW)

        // ── peta bayangan ──
        GLES20.glEnable(GLES20.GL_DEPTH_TEST)
        GLES20.glDepthFunc(GLES20.GL_LEQUAL)
        GLES20.glDisable(GLES20.GL_BLEND)
        GLES20.glDisable(GLES20.GL_CULL_FACE)
        GLES20.glDepthMask(true)
        GLES20.glEnable(GLES20.GL_POLYGON_OFFSET_FILL)
        GLES20.glPolygonOffset(1.5f, 3f)
        kedalaman(fbBayangan, UKURAN_BAYANGAN, cahaya, m, siap)
        GLES20.glDisable(GLES20.GL_POLYGON_OFFSET_FILL)
        kedalaman(fbTinggi, UKURAN_TINGGI, dariBawah, m, siap)

        // ── layar ──
        var bidang = penghalus?.siapkan(lebar, tinggiLayar) ?: 0
        if (bidang < 0) {
            tanpaPenghalus()
            bidang = 0
        }
        GLES20.glBindFramebuffer(GLES20.GL_FRAMEBUFFER, bidang)
        GLES20.glViewport(0, 0, lebar, tinggiLayar)
        GLES20.glClearColor(0f, 0f, 0f, if (o.tembus) 0f else 1f)
        GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT or GLES20.GL_DEPTH_BUFFER_BIT)
        val gelap = if (o.gelap) 1f else 0f
        val sorot = o.modeOtot * 0.96f
        GLES20.glActiveTexture(GLES20.GL_TEXTURE2)
        GLES20.glBindTexture(GLES20.GL_TEXTURE_2D, bayangan)
        GLES20.glActiveTexture(GLES20.GL_TEXTURE3)
        GLES20.glBindTexture(GLES20.GL_TEXTURE_2D, tinggi)

        GLES30.glBindVertexArray(segiVao)
        if (!o.tembus) {
            GLES20.glDisable(GLES20.GL_DEPTH_TEST)
            latar.pakai()
            latar.v4("uMode", o.modeOtot, sorot, gelap, 1f)
            GLES20.glDrawArrays(GLES20.GL_TRIANGLE_STRIP, 0, 4)
            GLES20.glEnable(GLES20.GL_DEPTH_TEST)
        }

        GLES20.glEnable(GLES20.GL_BLEND)
        GLES20.glBlendFuncSeparate(GLES20.GL_SRC_ALPHA, GLES20.GL_ONE_MINUS_SRC_ALPHA, GLES20.GL_ONE, GLES20.GL_ONE_MINUS_SRC_ALPHA)
        GLES20.glDepthMask(false)
        lantai.pakai()
        lantai.m4("uVP", vp)
        lantai.m4("uCahaya", cahaya)
        lantai.v4("uLantai", pusat[0], pusat[1], rt * 1.5f, 0f)
        lantai.v4("uKotakTinggi", pusat[0], pusat[1], rt, zt)
        lantai.v4("uMode", o.modeOtot, sorot, gelap, 1f)
        lantai.i("uPeta", 2)
        lantai.i("uTinggi", 3)
        GLES20.glDrawArrays(GLES20.GL_TRIANGLE_STRIP, 0, 4)
        GLES20.glDepthMask(true)
        GLES20.glDisable(GLES20.GL_BLEND)

        fun gambarBenda(b: BendaSiap, tembus: Float) {
            benda.pakai()
            benda.m4("uVP", vp)
            benda.m4("uCahaya", cahaya)
            benda.v4("uGerak", b.m)
            benda.v3("uMata", mata)
            benda.v3("uArahKunci", kunci)
            benda.v3("uArahIsi", isi)
            benda.v4("uMode", o.modeOtot, sorot, gelap, 1f)
            benda.v4("uKotakTinggi", pusat[0], pusat[1], rt, zt)
            benda.f("uTembus", tembus)
            benda.i("uPeta", 2)
            benda.i("uTinggi", 3)
            GLES30.glBindVertexArray(b.gl.vao)
            GLES20.glDrawElements(GLES20.GL_TRIANGLES, b.gl.nIndeks, GLES20.GL_UNSIGNED_SHORT, 0)
        }
        for (b in siap) if (b.id != MESH_DINDING && b.id != MESH_BOTOL) gambarBenda(b, 1f)

        // ── badan ──
        if (m.muka != null) gambarNaya(o, m, m.muka, vp, cahaya, mata, kunci, tepi, sorot, gelap) else gambarOrang(o, m, vp, cahaya, mata, kunci, isi, tepi, sorot, gelap)

        // ── benda tembus pandang ──
        GLES20.glEnable(GLES20.GL_BLEND)
        for (b in siap) if (b.id == MESH_BOTOL) gambarBenda(b, 1f)
        for (b in siap) if (b.id == MESH_DINDING) {
            // dilihat dari belakang dinding: dinding dibuat tembus supaya orangnya tetap terlihat
            val s = b.m[0] * cv[0] + b.m[4] * cv[1]
            GLES20.glEnable(GLES20.GL_CULL_FACE)
            gambarBenda(b, if (s > 0.02f) 0.16f else 1f)
            GLES20.glDisable(GLES20.GL_CULL_FACE)
        }
        GLES20.glDisable(GLES20.GL_BLEND)
        GLES30.glBindVertexArray(0)
        penghalus?.let {
            if (!penghalusTeruji) while (GLES20.glGetError() != GLES20.GL_NO_ERROR) Unit
            it.salinKeLayar()
            if (!penghalusTeruji && GLES20.glGetError() != GLES20.GL_NO_ERROR) tanpaPenghalus()
            penghalusTeruji = true
        }
    }

    /** Peraga wanita dan pria (gaya nyata). */
    private fun gambarOrang(
        o: Adegan, m: ModelGl, vp: FloatArray, cahaya: FloatArray, mata: FloatArray, kunci: FloatArray, isi: FloatArray,
        tepi: FloatArray, sorot: Float, gelap: Float,
    ) {
        // tepi tembus pandang lewat MSAA tidak mengisi alfa, jadi tidak dipakai kalau latarnya tembus
        val halus = contoh > 1 && !o.tembus
        badan.pakai()
        badan.v4("uTulang", tulang, m.data.nTulang * 3)
        badan.m4("uVP", vp)
        badan.m4("uCahaya", cahaya)
        badan.v3("uMata", mata)
        badan.v3("uArahKunci", kunci)
        badan.v3("uArahIsi", isi)
        badan.v3("uArahTepi", tepi)
        badan.i("uWarna", 0)
        badan.i("uDetail", 1)
        badan.i("uPeta", 2)
        badan.i("uOtot", 4)
        GLES30.glBindVertexArray(m.vao)
        GLES20.glEnable(GLES20.GL_CULL_FACE)
        var mulai = 0
        for (i in m.data.grup.indices) {
            // 0 badan, 1 kepala, 2 kuncir, 3 helai rambut di kulit kepala & bulu mata (tidak dipakai di mode otot)
            val rambut = i >= 2
            if (i == 3 && o.modeOtot > 0.5f) break
            GLES20.glActiveTexture(GLES20.GL_TEXTURE0)
            GLES20.glBindTexture(GLES20.GL_TEXTURE_2D, m.warna[min(i, 2)])
            if (!rambut) {
                GLES20.glActiveTexture(GLES20.GL_TEXTURE1)
                GLES20.glBindTexture(GLES20.GL_TEXTURE_2D, m.detail[i])
                GLES20.glActiveTexture(GLES20.GL_TEXTURE4)
                susunOtot(m.otot[i], o.otot)
            }
            badan.v4("uMode", o.modeOtot, sorot, gelap, if (rambut) 0f else 1f)
            if (rambut) {
                GLES20.glDisable(GLES20.GL_CULL_FACE)
                if (halus) {
                    GLES20.glEnable(GLES20.GL_SAMPLE_ALPHA_TO_COVERAGE)
                    GLES20.glColorMask(true, true, true, false)
                    badan.f("uAlfa", 0.30f)
                } else {
                    badan.f("uAlfa", -0.40f)
                }
            } else {
                badan.f("uAlfa", 0f)
            }
            GLES20.glDrawElements(GLES20.GL_TRIANGLES, m.data.grup[i], GLES20.GL_UNSIGNED_SHORT, mulai * 2)
            mulai += m.data.grup[i]
            if (rambut) {
                GLES20.glDisable(GLES20.GL_SAMPLE_ALPHA_TO_COVERAGE)
                GLES20.glColorMask(true, true, true, true)
            }
        }
        GLES20.glDisable(GLES20.GL_CULL_FACE)
    }

    /** Naya: isi dengan dua tingkat terang, lalu garis tepi (selubung yang dibalik), terakhir mata dan alis. */
    private fun gambarNaya(
        o: Adegan, m: ModelGl, muka: MukaGl, vp: FloatArray, cahaya: FloatArray, mata: FloatArray, kunci: FloatArray,
        tepi: FloatArray, sorot: Float, gelap: Float,
    ) {
        val d = m.data
        val jenis = d.jenis ?: return
        val halus = contoh > 1 && !o.tembus
        susunMuka(d, muka, o.ekspresi)
        anime.pakai()
        anime.v4("uTulang", tulang, d.nTulang * 3)
        anime.m4("uVP", vp)
        anime.m4("uCahaya", cahaya)
        anime.v3("uMata", mata)
        anime.v3("uArahKunci", kunci)
        anime.v3("uArahTepi", tepi)
        anime.i("uWarna", 0)
        anime.i("uPeta", 2)
        anime.i("uOtot", 4)
        GLES20.glActiveTexture(GLES20.GL_TEXTURE4)
        susunOtot(m.otot[0], o.otot)
        GLES20.glActiveTexture(GLES20.GL_TEXTURE0)

        fun kelompok(i: Int, garis: Boolean) {
            var mulai = 0
            for (k in 0 until i) mulai += d.grup[k]
            val j = jenis[i]
            val kain = j == NAYA_BAJU
            GLES20.glBindTexture(GLES20.GL_TEXTURE_2D, m.warna[if (j == NAYA_MATA) NAYA_MUKA else j])
            when (j) {
                NAYA_BADAN, NAYA_BAJU -> anime.v4("uJenis", 1f, 0f, 0f, 1f)
                NAYA_LAIN -> anime.v4("uJenis", 1f, 0f, 0f, 0f)
                NAYA_MUKA -> anime.v4("uJenis", -1f, 0f, 0f, 0f)
                NAYA_RAMBUT -> anime.v4("uJenis", 0.75f, 1f, 0f, 0f)
                else -> anime.v4("uJenis", 0f, 0f, 1f, 0f)
            }
            anime.f("uAlfa", if (!kain) 0f else if (halus) 1f else 2f)
            anime.v4("uMode", o.modeOtot, sorot, gelap, if (garis) 1f else 0f)
            GLES30.glBindVertexArray(if (j == NAYA_MUKA || j == NAYA_MATA) muka.vao else m.vao)
            if (kain && halus) {
                GLES20.glEnable(GLES20.GL_SAMPLE_ALPHA_TO_COVERAGE)
                GLES20.glColorMask(true, true, true, false)
            }
            GLES20.glDrawElements(GLES20.GL_TRIANGLES, d.grup[i], GLES20.GL_UNSIGNED_SHORT, mulai * 2)
            if (kain && halus) {
                GLES20.glDisable(GLES20.GL_SAMPLE_ALPHA_TO_COVERAGE)
                GLES20.glColorMask(true, true, true, true)
            }
        }

        val pejal = jenis.indices.filter { jenis[it] != NAYA_MATA }
        anime.f("uGaris", 0f)
        for (i in pejal) {
            if (jenis[i] == NAYA_BAJU) GLES20.glDisable(GLES20.GL_CULL_FACE) else GLES20.glEnable(GLES20.GL_CULL_FACE)
            kelompok(i, false)
        }
        GLES20.glEnable(GLES20.GL_CULL_FACE)
        GLES20.glCullFace(GLES20.GL_FRONT)
        anime.f("uGaris", 2f * tan(FOV * D2R / 2f) * TEBAL_GARIS)
        for (i in pejal) kelompok(i, true)
        GLES20.glCullFace(GLES20.GL_BACK)
        GLES20.glDisable(GLES20.GL_CULL_FACE)
        anime.f("uGaris", 0f)
        GLES20.glEnable(GLES20.GL_BLEND)
        for (i in jenis.indices) if (jenis[i] == NAYA_MATA) kelompok(i, false)
        GLES20.glDisable(GLES20.GL_BLEND)
    }

    /** Gabungkan ekspresi menjadi geseran tiap titik muka. */
    private fun susunMuka(d: ModelData, muka: MukaGl, bobot: FloatArray) {
        if (muka.terakhir.contentEquals(bobot)) return
        bobot.copyInto(muka.terakhir)
        val g = muka.geser
        g.fill(0f)
        for (k in 0 until min(d.nMorf, bobot.size)) {
            if (bobot[k] == 0f) continue
            val q = bobot[k] * d.skalaMorf[k] / 127f
            var a = k * d.nTitikMuka * 4
            var i = 0
            while (i < g.size) {
                g[i] += d.morf[a] * q
                g[i + 1] += d.morf[a + 1] * q
                g[i + 2] += d.morf[a + 2] * q
                a += 4
                i += 3
            }
        }
        muka.isi.position(0)
        muka.isi.asFloatBuffer().put(g)
        GLES20.glBindBuffer(GLES20.GL_ARRAY_BUFFER, muka.penyangga)
        GLES20.glBufferSubData(GLES20.GL_ARRAY_BUFFER, 0, g.size * 4, muka.isi)
    }

    /** Penghalus tepi tidak jalan di HP ini: gambar langsung ke layar mulai frame berikutnya. */
    private fun tanpaPenghalus() {
        Log.i("Peraga3D", "tanpa penghalus tepi")
        penghalus = null
        contoh = 0
    }

    private fun kedalaman(fb: Int, n: Int, vp: FloatArray, m: ModelGl, daftar: List<BendaSiap>) {
        GLES20.glBindFramebuffer(GLES20.GL_FRAMEBUFFER, fb)
        GLES20.glViewport(0, 0, n, n)
        GLES20.glClear(GLES20.GL_DEPTH_BUFFER_BIT)
        peta.pakai()
        peta.v4("uTulang", tulang, m.data.nTulang * 3)
        peta.m4("uVP", vp)
        GLES30.glBindVertexArray(m.vao)
        GLES20.glDrawElements(GLES20.GL_TRIANGLES, m.data.nIndeks, GLES20.GL_UNSIGNED_SHORT, 0)
        petaBenda.pakai()
        petaBenda.m4("uVP", vp)
        for (b in daftar) {
            if (b.id == MESH_MATRAS || b.id == MESH_DINDING) continue
            petaBenda.v4("uGerak", b.m)
            GLES30.glBindVertexArray(b.gl.vao)
            GLES20.glDrawElements(GLES20.GL_TRIANGLES, b.gl.nIndeks, GLES20.GL_UNSIGNED_SHORT, 0)
        }
    }

    /** Geser gambar supaya kotak badan tepat di tengah (sedikit ke atas, memberi tempat untuk tombol di bawah). */
    private fun tengahkan(vp: FloatArray, pusat: FloatArray, uk: FloatArray) {
        var bawah = Float.MAX_VALUE
        var atas = -Float.MAX_VALUE
        for (i in 0..7) {
            val x = pusat[0] + if (i and 1 != 0) uk[0] else -uk[0]
            val y = pusat[1] + if (i and 2 != 0) uk[1] else -uk[1]
            val z = pusat[2] + if (i and 4 != 0) uk[2] else -uk[2]
            val cy = (vp[1] * x + vp[5] * y + vp[9] * z + vp[13]) / (vp[3] * x + vp[7] * y + vp[11] * z + vp[15])
            bawah = min(bawah, cy)
            atas = max(atas, cy)
        }
        val sisa = (1f - (atas - bawah) / 2f).coerceIn(0f, 1f)
        val geser = -(atas + bawah) / 2f + min(0.10f, sisa * 0.35f)
        for (k in 0..3) vp[k * 4 + 1] += geser * vp[k * 4 + 3]
    }

    /** Balik sumbu Y dunia (kiri <-> kanan) untuk [n] matriks 3x4. */
    private fun cerminkan(m: FloatArray, n: Int) {
        for (i in 0 until n) for (j in 4..7) m[i * 12 + j] = -m[i * 12 + j]
    }

    /** Matriks benda di dunia; benda yang dipegang ikut tulang tangan. */
    private fun matriksBenda(b: BendaGerak, cermin: Boolean): FloatArray {
        if (b.tulang < 0) return if (cermin) b.m.copyOf().also { cerminkan(it, 1) } else b.m
        val t = b.tulang * 12
        val r = FloatArray(12)
        for (i in 0..2) for (j in 0..3) {
            r[i * 4 + j] = tulang[t + i * 4] * b.m[j] + tulang[t + i * 4 + 1] * b.m[4 + j] +
                tulang[t + i * 4 + 2] * b.m[8 + j] + if (j == 3) tulang[t + i * 4 + 3] else 0f
        }
        return r
    }

    companion object {
        const val MAKS_TULANG = 68       // sama dengan uTulang[204] di shader
        private const val TEBAL_GARIS = 0.0021f
        private const val NAYA_BADAN = 0
        private const val NAYA_BAJU = 1
        private const val NAYA_LAIN = 2
        private const val NAYA_MUKA = 3
        private const val NAYA_RAMBUT = 4
        private const val NAYA_MATA = 5
        private val TEKSTUR_NAYA = arrayOf("badan", "baju", "lain", "muka", "rambut")
        private const val UKURAN_BAYANGAN = 1024
        private const val UKURAN_TINGGI = 128

        /** Jarak kamera supaya kotak badan muat di layar. */
        fun jarakKamera(uk: FloatArray, yaw: Float, el: Float, fov: Float, asp: Float): Float {
            val z = M4.arah(yaw, el)
            val x = M4.satuan(M4.silang(floatArrayOf(0f, 0f, 1f), z))
            val y = M4.silang(z, x)
            val ty = tan(fov / 2f) * 0.90f
            val tx = ty * asp
            var d = 0f
            for (i in 0..7) {
                val p = floatArrayOf(
                    if (i and 1 != 0) uk[0] else -uk[0], if (i and 2 != 0) uk[1] else -uk[1], if (i and 4 != 0) uk[2] else -uk[2],
                )
                val pz = M4.titik(p, z)
                d = max(d, max(abs(M4.titik(p, x)) / tx + pz, abs(M4.titik(p, y)) / ty + pz))
            }
            return min(d, 5000f)
        }
    }
}
