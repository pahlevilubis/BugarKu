package com.bugarku.app.latihan

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.media.MediaPlayer
import android.os.Build
import android.os.Handler
import android.os.HandlerThread
import android.util.Log
import com.bugarku.app.peraga.Mulut
import org.json.JSONObject

/** Pilihan suara di menu Atur. */
class PilihanSuara(val id: String, val nama: String, val ket: String)

/** Memakai mesin Text-to-Speech bawaan HP. */
const val SUARA_HP = "hp"

/** Suara yang dipakai sebelum ada yang dipilih. */
const val SUARA_AWAL = "manis"

/** Tujuh karakter suara Naya (isinya dibuat oleh tools/suara), ditambah suara bawaan HP. */
val PILIHAN_SUARA = listOf(
    PilihanSuara("manis", "Manja lembut", "Manja dan halus, ala anime"),
    PilihanSuara("dalam", "Serak dalam", "Paling rendah dan tenang"),
    PilihanSuara("serak", "Serak basah", "Rendah, terdengar napasnya"),
    PilihanSuara("lembut", "Lembut", "Hangat dan pelan"),
    PilihanSuara("bisik", "Bisikan", "Dibisikkan di telinga, pakai earphone"),
    PilihanSuara("ceria", "Ceria", "Riang, ada tawa kecilnya"),
    PilihanSuara("pelatih", "Pelatih", "Tegas dan percaya diri"),
    PilihanSuara(SUARA_HP, "Suara HP", "Mesin bicara bawaan HP, bukan Naya"),
)

/** Satu rekaman di dalam berkas suara; [mulut] = pola bukaan bibirnya, [bentuk] = melebar atau membulat. */
private class Klip(val awal: Long, val panjang: Long, val ms: Int, val mulut: String, val bentuk: String)

/**
 * Pemutar rekaman suara Naya. Satu karakter suara = satu berkas assets/suara/<id>.ogg berisi semua rekaman yang
 * disambung, dengan daftar isinya di <id>.json. Keduanya dibuat oleh tools/suara.
 *
 * Semua pemutaran berjalan di utasnya sendiri supaya layar tetap mulus.
 */
class Rekaman private constructor(private val app: Context, val id: String, private val peta: Map<String, Klip>) {
    private class Isi(val kunci: String, val klip: Klip, val jeda: Long)

    private val utas = HandlerThread("suara").apply { start() }
    private val kerja = Handler(utas.looper)
    private val audio = app.getSystemService(Context.AUDIO_SERVICE) as AudioManager
    private val sifat = AudioAttributes.Builder()
        .setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build()

    // ── hanya disentuh dari utas suara ──
    private val antrean = ArrayDeque<Isi>()
    private var pemutar: MediaPlayer? = null
    private var berikut: Pair<Isi, MediaPlayer?>? = null
    private var fokus: Any? = null
    private val lanjut = Runnable { maju() }
    private val lepas = Runnable { fokuskan(false) }

    /** Masih ada kalimat yang sedang atau akan diucapkan. */
    @Volatile var sibuk = false
        private set

    /** HP ini tidak bisa memutar rekamannya (misalnya Android yang sangat lama): pakai suara HP saja. */
    @Volatile private var rusak = false
    private var pernahBunyi = false

    /** Yang sedang diucapkan hanya hitungan, boleh dipotong hitungan berikutnya. */
    @Volatile private var menghitung = false

    /** Lama satu rekaman (milidetik), 0 kalau belum direkam. */
    fun lama(teks: String): Int = peta[kunci(teks)]?.ms ?: 0

    /**
     * Ucapkan [potong] berurutan, dimulai setelah [tunda] milidetik. [antre] = tunggu yang sedang diucapkan selesai.
     * Hasilnya false kalau tidak ada yang diputar: ada potongan yang belum direkam, atau rekamannya tidak didukung HP ini.
     */
    fun putar(potong: List<String>, antre: Boolean = false, tunda: Long = 0, hitungan: Boolean = false): Boolean {
        if (rusak) return false
        val isi = potong.map { t -> Isi(kunci(t), peta[kunci(t)] ?: return false, jeda(t)) }
        if (isi.isEmpty()) return true
        sibuk = true
        menghitung = hitungan
        kerja.post {
            if (!antre) kosongkan()
            sibuk = true
            val menganggur = pemutar == null && antrean.isEmpty()
            antrean.addAll(isi)
            if (menganggur) {
                kerja.removeCallbacks(lanjut)
                if (tunda > 0) kerja.postDelayed(lanjut, tunda) else maju()
            }
        }
        return true
    }

    /** Sebut satu angka hitung mundur, kecuali sedang mengucapkan kalimat lain. */
    fun hitung(angka: String): Boolean = if (sibuk && !menghitung) false else putar(listOf(angka), hitungan = true)

    fun diam() {
        kerja.post { kosongkan(); selesai() }
    }

    fun tutup() {
        kerja.post {
            kosongkan()
            fokuskan(false)
            sibuk = false
            utas.quitSafely()
        }
    }

    private fun kosongkan() {
        kerja.removeCallbacks(lanjut)
        antrean.clear()
        berikut?.second?.release()
        berikut = null
        pemutar?.let { p ->
            pemutar = null
            try {
                p.stop()
            } catch (_: IllegalStateException) {
            }
            p.release()
        }
        Mulut.diam()
    }

    private fun maju() {
        // jangan menyela orang yang sedang menelepon
        if (audio.mode == AudioManager.MODE_IN_CALL || audio.mode == AudioManager.MODE_IN_COMMUNICATION) kosongkan()
        val isi = antrean.removeFirstOrNull()
        if (isi == null) {
            selesai()
            return
        }
        val m = berikut?.takeIf { it.first === isi }?.second ?: siapkan(isi)
        berikut = null
        if (m == null) {
            if (!pernahBunyi) rusak = true
            kerja.post(lanjut) // rekaman ini tidak bisa dibuka, teruskan ke berikutnya
            return
        }
        pemutar = m
        val usai = {
            if (pemutar === m) {
                pemutar = null
                Mulut.diam()
                m.release()
                kerja.postDelayed(lanjut, isi.jeda)
            }
        }
        m.setOnCompletionListener { usai() }
        m.setOnErrorListener { _, apa, rinci ->
            Log.w(TAG, "gagal memutar ${isi.kunci}: $apa/$rinci")
            usai()
            true
        }
        fokuskan(true)
        m.start()
        pernahBunyi = true
        Mulut.ikuti(isi.klip.mulut, isi.klip.bentuk)
        Log.i(TAG, "$id: ${isi.kunci} (${m.duration}/${isi.klip.ms} ms)")
        // siapkan yang berikutnya selagi yang ini terdengar, supaya sambungannya rapat
        antrean.firstOrNull()?.let { berikut = it to siapkan(it) }
    }

    private fun selesai() {
        sibuk = false
        menghitung = false
        kerja.removeCallbacks(lepas)
        kerja.postDelayed(lepas, 350)
    }

    private fun siapkan(isi: Isi): MediaPlayer? {
        val m = MediaPlayer()
        return try {
            m.setAudioAttributes(sifat)
            app.assets.openFd("suara/$id.ogg").use {
                m.setDataSource(it.fileDescriptor, it.startOffset + isi.klip.awal, isi.klip.panjang)
            }
            m.prepare()
            m
        } catch (e: Exception) {
            Log.w(TAG, "gagal membuka ${isi.kunci}", e)
            m.release()
            null
        }
    }

    /** Selama Naya bicara, musik dari aplikasi lain dikecilkan dulu. */
    private fun fokuskan(ya: Boolean) {
        kerja.removeCallbacks(lepas)
        if (ya == (fokus != null)) return
        try {
            if (Build.VERSION.SDK_INT >= 26) {
                if (ya) {
                    val r = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK).setAudioAttributes(sifat).build()
                    audio.requestAudioFocus(r)
                    fokus = r
                } else {
                    audio.abandonAudioFocusRequest(fokus as AudioFocusRequest)
                    fokus = null
                }
            } else {
                @Suppress("DEPRECATION")
                if (ya) {
                    audio.requestAudioFocus(PENDENGAR, AudioManager.STREAM_MUSIC, AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK)
                    fokus = PENDENGAR
                } else {
                    audio.abandonAudioFocus(PENDENGAR)
                    fokus = null
                }
            }
        } catch (_: Exception) {
        }
    }

    companion object {
        private const val TAG = "SuaraNaya"
        private val PENDENGAR = AudioManager.OnAudioFocusChangeListener { }
        private val BUKAN_HURUF = Regex("[^a-z0-9 ]")
        private val SPASI = Regex(" +")

        /** Teks yang disederhanakan untuk mencari rekamannya (sama dengan kunci() di tools/suara/naskah.py). */
        fun kunci(teks: String): String =
            teks.lowercase(java.util.Locale.ROOT).replace(BUKAN_HURUF, "").replace(SPASI, " ").trim()

        /** Jeda setelah satu potongan, mengikuti tanda baca di ujungnya. */
        private fun jeda(teks: String): Long = when (teks.lastOrNull()) {
            '.', '!', '?' -> 240L
            ',' -> 70L
            else -> 0L
        }

        /** Buka satu karakter suara; null kalau berkasnya tidak ada atau rusak. */
        fun buka(context: Context, id: String): Rekaman? = try {
            val app = context.applicationContext
            val akar = JSONObject(app.assets.open("suara/$id.json").bufferedReader().use { it.readText() })
            val peta = HashMap<String, Klip>()
            for (k in akar.keys()) {
                val a = akar.getJSONArray(k)
                peta[k] = Klip(a.getLong(0), a.getLong(1), a.getInt(2), a.getString(3), a.optString(4))
            }
            Rekaman(app, id, peta)
        } catch (e: Exception) {
            Log.w(TAG, "suara $id tidak bisa dibuka", e)
            null
        }
    }
}
