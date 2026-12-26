package com.bugarku.app.peraga

import android.content.Context
import android.graphics.SurfaceTexture
import android.opengl.EGL14
import android.opengl.EGLConfig
import android.opengl.EGLContext
import android.opengl.EGLDisplay
import android.opengl.EGLSurface
import android.os.Handler
import android.os.HandlerThread
import android.os.Process
import android.util.Log
import android.view.Choreographer
import kotlin.math.abs
import kotlin.math.exp

/**
 * Satu layar peraga. Nilai yang ditulis dari UI dibaca utas GL saat menggambar frame berikutnya.
 */
class Tampilan {
    /** Bukan peraga 3D, melainkan gambar Naya yang hidup (lihat [Lukisan]). */
    @Volatile var lukisan: Boolean = false
    @Volatile var gerak: String = "diam"
    @Volatile var model: String = "naya"
    @Volatile var jalan: Boolean = true
    @Volatile var kecepatan: Float = 1f
    @Volatile var modeOtot: Boolean = false
    @Volatile var otot: FloatArray = FloatArray(16)
    @Volatile var gelap: Boolean = false

    /** Sisi yang diperlihatkan: 0 = apa adanya, 1 = kanan, 2 = kiri. */
    @Volatile var sisi: Int = 0

    /** Animasinya memuat kedua sisi: paruh pertama kanan, paruh kedua kiri. */
    @Volatile var gantian: Boolean = false

    /** Ekspresi muka (hanya Naya). */
    @Volatile var suasana: Suasana = Suasana.SANTAI

    /** Letak gambar di layar: geser kanan/atas (satuan setengah layar). */
    @Volatile var geserX: Float = 0f
    @Volatile var geserY: Float = 0f
    @Volatile var zoomDasar: Float = 1f

    /** Tanpa latar studio (kartu di belakangnya tetap terlihat). */
    @Volatile var tembus: Boolean = false

    /** Cukup 30 gambar per detik (untuk yang terus bergerak di halaman biasa, supaya hemat baterai). */
    @Volatile var hemat: Boolean = false

    /** Sudut pandang yang dituju (derajat, relatif terhadap sudut bawaan gerakan). */
    @Volatile var yaw: Float = 0f
    @Volatile var pitch: Float = 0f
    @Volatile var zoom: Float = 1f

    // ── milik utas GL ──
    internal var permukaan: EGLSurface? = null
    internal var asal: SurfaceTexture? = null
    internal val adegan = Adegan()
    internal var waktu = 0f
    internal var gerakKini = ""
    internal var yawKini = 0f
    internal var pitchKini = 0f
    internal var zoomKini = 1f
    internal var ototKini = 0f
    internal var waktuMuka = 0f
    private var suasanaKini = Suasana.SANTAI
    internal var kotor = true
    internal var tunda = 0f
    private var modelKini = ""
    private var sisiKini = 0
    private var gelapKini = false
    private var ototLama: FloatArray? = null

    /** Majukan keadaan sebanyak [dt] detik. true = perlu digambar ulang. */
    internal fun maju(dt: Float): Boolean {
        var ubah = kotor
        kotor = false
        val dekat = 1f - exp(-dt * 13f)
        fun kejar(kini: Float, tuju: Float, halus: Float): Float {
            val b = tuju - kini
            if (abs(b) < halus) {
                if (b != 0f) ubah = true
                return tuju
            }
            ubah = true
            return kini + b * dekat
        }
        yawKini = kejar(yawKini, yaw, 0.05f)
        pitchKini = kejar(pitchKini, pitch, 0.05f)
        zoomKini = kejar(zoomKini, zoom, 0.002f)
        ototKini = kejar(ototKini, if (modeOtot) 1f else 0f, 0.01f)
        if (gerakKini != gerak) {
            gerakKini = gerak
            waktu = 0f
            ubah = true
        }
        if (sisiKini != sisi) {
            sisiKini = sisi
            waktu = 0f
            ubah = true
        }
        if (modelKini != model || gelapKini != gelap || ototLama !== otot || suasanaKini != suasana) {
            modelKini = model
            suasanaKini = suasana
            gelapKini = gelap
            ototLama = otot
            ubah = true
        }
        if (jalan) {
            waktu += dt * kecepatan
            waktuMuka += dt
            ubah = true
        }
        return ubah
    }
}

/**
 * Mesin peraga 3D: satu utas dan satu konteks OpenGL ES 3.0 yang dipakai bersama oleh semua [Tampilan].
 * Hanya menggambar selama ada tampilan yang terlihat, jadi tidak memakai baterai di latar belakang.
 */
object Mesin {
    private const val TAG = "Peraga3D"
    private const val EGL_OPENGL_ES3_BIT = 0x40

    /** true kalau HP tidak mendukung OpenGL ES 3.0: app memakai gambar diam. */
    @Volatile
    var gagal = false
        private set

    private var utas: HandlerThread? = null
    private var tangan: Handler? = null
    private lateinit var app: Context

    // ── milik utas GL ──
    private var layar: EGLDisplay = EGL14.EGL_NO_DISPLAY
    private var konteks: EGLContext = EGL14.EGL_NO_CONTEXT
    private var susunan: EGLConfig? = null
    private var penggambar: Penggambar? = null
    private var lukisan: Lukisan? = null
    private val aktif = ArrayList<Tampilan>()
    private var terjadwal = false
    private var lalu = 0L

    private val tiapFrame = Choreographer.FrameCallback { t ->
        terjadwal = false
        frame(t)
    }

    @Synchronized
    private fun tangan(context: Context): Handler {
        tangan?.let { return it }
        app = context.applicationContext
        val u = HandlerThread("peraga3d", Process.THREAD_PRIORITY_DISPLAY)
        u.start()
        utas = u
        return Handler(u.looper).also { tangan = it }
    }

    /** Muat model lebih awal (di utas GL) supaya layar pertama langsung tampil. Gambar Naya di Beranda didahulukan. */
    fun panaskan(context: Context, model: String) {
        tangan(context).postDelayed({
            if (penggambar != null || !siapkan()) return@postDelayed
            // tanpa permukaan; kalau HP tidak mendukung, model dimuat saat layar pertama dibuka
            if (!EGL14.eglMakeCurrent(layar, EGL14.EGL_NO_SURFACE, EGL14.EGL_NO_SURFACE, konteks)) {
                EGL14.eglGetError()
                return@postDelayed
            }
            try {
                penggambar = Penggambar(app.assets).also { it.siapkan(model) }
            } catch (e: Throwable) {
                Log.e(TAG, "Gagal memuat peraga", e)
                penggambar = null
            }
        }, if (model == "naya") 1500L else 350L)
    }

    fun pasang(context: Context, t: Tampilan, st: SurfaceTexture) {
        tangan(context).post {
            if (!siapkan()) return@post
            val s = try {
                EGL14.eglCreateWindowSurface(layar, susunan, st, intArrayOf(EGL14.EGL_NONE), 0)
            } catch (e: Exception) {
                Log.w(TAG, "Permukaan gagal", e)
                null
            }
            if (s == null || s == EGL14.EGL_NO_SURFACE) return@post
            t.permukaan = s
            t.asal = st
            t.kotor = true
            aktif.add(t)
            jadwalkan()
        }
    }

    /** Lepas permukaan; [st] dibebaskan setelah utas GL selesai memakainya. */
    fun lepas(context: Context, t: Tampilan, st: SurfaceTexture) {
        tangan(context).post {
            if (t.asal === st) {
                aktif.remove(t)
                t.permukaan?.let { p ->
                    EGL14.eglMakeCurrent(layar, EGL14.EGL_NO_SURFACE, EGL14.EGL_NO_SURFACE, EGL14.EGL_NO_CONTEXT)
                    EGL14.eglDestroySurface(layar, p)
                }
                t.permukaan = null
                t.asal = null
            }
            st.release()
        }
    }

    /** Beri tahu bahwa ada nilai yang berubah (atau ukuran layar berganti). */
    fun bangunkan(t: Tampilan, paksa: Boolean = false) {
        tangan?.post {
            if (paksa) t.kotor = true
            jadwalkan()
        }
    }

    private fun jadwalkan() {
        if (terjadwal || aktif.isEmpty()) return
        terjadwal = true
        Choreographer.getInstance().postFrameCallback(tiapFrame)
    }

    private fun frame(t: Long) {
        if (aktif.isEmpty()) {
            lalu = 0L
            return
        }
        val jeda = if (lalu == 0L) 16_000_000L else t - lalu
        // layar 120 Hz: cukup 60 gambar per detik supaya hemat baterai
        if (lalu != 0L && jeda < 13_000_000L) {
            jadwalkan()
            return
        }
        lalu = t
        val dt = (jeda / 1_000_000_000f).coerceIn(0f, 0.1f)
        var lagi = false
        for (v in aktif.toList()) {
            v.tunda += dt
            if (v.hemat && v.tunda < 0.028f) {
                lagi = true
                continue
            }
            val langkah = v.tunda
            v.tunda = 0f
            if (!v.maju(langkah)) continue
            lagi = true
            try {
                gambar(v)
            } catch (e: Throwable) {
                Log.e(TAG, "Gagal menggambar ${v.gerakKini}", e)
                // shader atau tekstur tidak bisa dimuat di HP ini: pakai gambar diam saja
                if (v.lukisan && lukisan == null || !v.lukisan && penggambar == null) gagal = true
                v.permukaan?.let { EGL14.eglDestroySurface(layar, it) }
                v.permukaan = null
                aktif.remove(v)
            }
        }
        if (lagi) jadwalkan() else lalu = 0L
    }

    private fun gambar(v: Tampilan) {
        val s = v.permukaan ?: return
        if (!EGL14.eglMakeCurrent(layar, s, s, konteks)) {
            periksaKonteks()
            return
        }
        val uk = IntArray(2)
        EGL14.eglQuerySurface(layar, s, EGL14.EGL_WIDTH, uk, 0)
        EGL14.eglQuerySurface(layar, s, EGL14.EGL_HEIGHT, uk, 1)
        if (uk[0] < 2 || uk[1] < 2) return
        if (v.lukisan) {
            (lukisan ?: Lukisan(app.assets).also { lukisan = it }).gambar(v, uk[0], uk[1])
            if (!EGL14.eglSwapBuffers(layar, s)) periksaKonteks()
            return
        }
        val p = penggambar ?: Penggambar(app.assets).also { penggambar = it }
        val g = p.gerak(v.model, v.gerakKini) ?: p.gerak(v.model, "diam") ?: return
        val a = v.adegan
        a.model = v.model
        a.gerak = g
        val sisi = v.sisi
        a.cermin = sisi == 2 && !v.gantian
        a.pos = if (sisi != 0 && v.gantian) {
            // paruh pertama = sisi kanan, paruh kedua = sisi kiri; keduanya mulai dan berakhir di posisi tengah
            val separuh = g.nf / 2
            (v.waktu * g.fps) % separuh + (sisi - 1) * separuh
        } else {
            (v.waktu % g.detik) * g.fps
        }
        a.yaw = v.yawKini
        a.pitch = v.pitchKini
        a.zoom = v.zoomKini * v.zoomDasar
        a.tembus = v.tembus
        a.modeOtot = v.ototKini
        a.gelap = v.gelap
        a.otot = v.otot
        a.geserX = v.geserX
        a.geserY = v.geserY
        Ekspresi.hitung(v.suasana, v.waktuMuka, a.ekspresi)
        Ekspresi.bicara(Mulut.bicara(), Mulut.buka(), Mulut.bulat(), a.ekspresi)
        p.gambar(a, uk[0], uk[1])
        if (!EGL14.eglSwapBuffers(layar, s)) periksaKonteks()
    }

    /** Konteks bisa hilang (misalnya driver dimulai ulang): bangun lagi dari awal. */
    private fun periksaKonteks() {
        val e = EGL14.eglGetError()
        if (e == EGL14.EGL_SUCCESS || e != EGL14.EGL_CONTEXT_LOST) return
        Log.w(TAG, "Konteks hilang, dibuat ulang")
        penggambar = null
        lukisan = null
        EGL14.eglMakeCurrent(layar, EGL14.EGL_NO_SURFACE, EGL14.EGL_NO_SURFACE, EGL14.EGL_NO_CONTEXT)
        EGL14.eglDestroyContext(layar, konteks)
        konteks = EGL14.EGL_NO_CONTEXT
        siapkan()
        aktif.forEach { it.kotor = true }
    }

    private fun siapkan(): Boolean {
        if (gagal) return false
        if (konteks != EGL14.EGL_NO_CONTEXT) return true
        try {
            if (layar == EGL14.EGL_NO_DISPLAY) {
                layar = EGL14.eglGetDisplay(EGL14.EGL_DEFAULT_DISPLAY)
                val v = IntArray(2)
                check(EGL14.eglInitialize(layar, v, 0, v, 1)) { "eglInitialize" }
            }
            val c = susunan ?: pilihSusunan().also { susunan = it }
            konteks = EGL14.eglCreateContext(
                layar, c, EGL14.EGL_NO_CONTEXT, intArrayOf(EGL14.EGL_CONTEXT_CLIENT_VERSION, 3, EGL14.EGL_NONE), 0,
            )
            check(konteks != EGL14.EGL_NO_CONTEXT) { "Konteks ES 3.0 tidak tersedia" }
            return true
        } catch (e: Exception) {
            Log.e(TAG, "OpenGL ES 3.0 tidak bisa dipakai", e)
            gagal = true
            return false
        }
    }

    private fun pilihSusunan(): EGLConfig {
        // penghalus tepi 4x dari layar kalau ada; kalau tidak, Penggambar memakai penghalusnya sendiri
        for (contoh in intArrayOf(4, 0)) {
            val a = intArrayOf(
                EGL14.EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT,
                EGL14.EGL_SURFACE_TYPE, EGL14.EGL_WINDOW_BIT,
                EGL14.EGL_RED_SIZE, 8, EGL14.EGL_GREEN_SIZE, 8, EGL14.EGL_BLUE_SIZE, 8, EGL14.EGL_ALPHA_SIZE, 8,
                EGL14.EGL_DEPTH_SIZE, 16,
                EGL14.EGL_SAMPLE_BUFFERS, if (contoh > 0) 1 else 0, EGL14.EGL_SAMPLES, contoh,
                EGL14.EGL_NONE,
            )
            val hasil = arrayOfNulls<EGLConfig>(1)
            val n = IntArray(1)
            if (EGL14.eglChooseConfig(layar, a, 0, hasil, 0, 1, n, 0) && n[0] > 0) hasil[0]?.let { return it }
        }
        error("Tidak ada susunan EGL yang cocok")
    }
}
