package com.bugarku.app.latihan

import android.content.Context
import android.media.AudioManager
import android.media.ToneGenerator
import android.os.Build
import android.os.SystemClock
import android.os.VibrationEffect
import android.os.Vibrator
import android.speech.tts.TextToSpeech
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalContext
import com.bugarku.app.data.Store
import java.util.Locale

/**
 * Suara pemandu, bunyi bip, dan getar selama latihan. Suaranya rekaman Naya sesuai pilihan di menu Atur, atau
 * Text-to-Speech HP kalau itu yang dipilih (atau kalau rekamannya tidak bisa dipakai).
 */
class Pemandu(context: Context) {
    private val app = context.applicationContext
    private var rekaman: Rekaman? = null
    private var mesin: MesinHp? = null
    private var dipakai = ""
    private var nada: ToneGenerator? = null
    private var bipSampai = 0L

    init {
        nada = try {
            ToneGenerator(AudioManager.STREAM_MUSIC, 80)
        } catch (_: Exception) {
            null
        }
        if (Store.suara) sesuaikan()
    }

    /** Ikuti jenis suara yang sedang dipilih. */
    private fun sesuaikan() {
        val pilihan = Store.jenisSuara
        if (pilihan == dipakai) return
        dipakai = pilihan
        rekaman?.tutup()
        rekaman = if (pilihan == SUARA_HP) null else Rekaman.buka(app, pilihan)
        mesin?.diam()
        if (rekaman == null && mesin == null) mesin = MesinHp(app)
    }

    /**
     * Ucapkan [potong] berurutan, misalnya "Bersiap.", "Push Up,", "12 kali". Rekaman Naya diputar per potong;
     * mesin suara HP membacanya sebagai satu kalimat. [antre] = tunggu yang sedang diucapkan selesai dulu.
     */
    fun bicara(vararg potong: String, antre: Boolean = false) {
        if (!Store.suara) return
        sesuaikan()
        val isi = potong.toList()
        // jangan menimpa bunyi bip panjang
        val tunda = (bipSampai - SystemClock.uptimeMillis()).coerceIn(0L, 600L)
        if (rekaman?.putar(isi, antre, tunda) == true) return
        val m = mesin ?: MesinHp(app).also { mesin = it }
        m.bicara(isi.joinToString(" "), antre)
    }

    /** Lama mengucapkan satu kalimat (milidetik); 0 kalau tidak diketahui atau suaranya dimatikan. */
    fun lama(teks: String): Int = if (Store.suara) rekaman?.lama(teks) ?: 0 else 0

    /** Hitung mundur tiga detik terakhir: disebutkan oleh Naya, atau bunyi bip kalau memakai suara HP. */
    fun hitung(n: Int) {
        if (Store.bip) {
            val disebut = Store.suara && ANGKA.getOrNull(n - 1)?.let { rekaman?.hitung(it) } == true
            if (!disebut) nada(ToneGenerator.TONE_PROP_BEEP, 160)
        }
        if (Store.getar) getar(60L)
    }

    /** Tanda mulai, ganti sisi, dan selesai. */
    fun bip() {
        if (Store.bip) {
            nada(ToneGenerator.TONE_PROP_BEEP2, 450)
            bipSampai = SystemClock.uptimeMillis() + 420
        }
        if (Store.getar) getar(220L)
    }

    private fun nada(jenis: Int, ms: Int) {
        try {
            nada?.startTone(jenis, ms)
        } catch (_: Exception) {
        }
    }

    private fun getar(ms: Long) {
        try {
            @Suppress("DEPRECATION")
            val v = app.getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator ?: return
            if (Build.VERSION.SDK_INT >= 26) {
                v.vibrate(VibrationEffect.createOneShot(ms, VibrationEffect.DEFAULT_AMPLITUDE))
            } else {
                @Suppress("DEPRECATION")
                v.vibrate(ms)
            }
        } catch (_: Exception) {
        }
    }

    fun diam() {
        rekaman?.diam()
        mesin?.diam()
    }

    fun tutup() {
        rekaman?.tutup()
        mesin?.tutup()
        try {
            nada?.release()
        } catch (_: Exception) {
        }
        rekaman = null
        mesin = null
        nada = null
    }

    private companion object {
        val ANGKA = listOf("Satu", "Dua", "Tiga")
    }
}

/** Text-to-Speech bawaan HP. Kalimat yang datang sebelum mesinnya siap diucapkan begitu siap. */
private class MesinHp(context: Context) : TextToSpeech.OnInitListener {
    private var siap = false
    private var tertunda: String? = null
    private var tts: TextToSpeech? = try {
        TextToSpeech(context.applicationContext, this)
    } catch (_: Exception) {
        null
    }

    override fun onInit(status: Int) {
        val t = tts ?: return
        if (status != TextToSpeech.SUCCESS) return
        val hasil = try {
            t.setLanguage(Locale.forLanguageTag("id-ID"))
        } catch (_: Exception) {
            TextToSpeech.LANG_NOT_SUPPORTED
        }
        siap = hasil != TextToSpeech.LANG_MISSING_DATA && hasil != TextToSpeech.LANG_NOT_SUPPORTED
        if (!siap) return
        t.setSpeechRate(1.0f)
        tertunda?.let { bicara(it, false) }
        tertunda = null
    }

    fun bicara(teks: String, antre: Boolean) {
        if (!siap) {
            tertunda = teks
            return
        }
        try {
            tts?.speak(teks, if (antre) TextToSpeech.QUEUE_ADD else TextToSpeech.QUEUE_FLUSH, null, "bugarku")
        } catch (_: Exception) {
        }
    }

    fun diam() {
        tertunda = null
        try {
            tts?.stop()
        } catch (_: Exception) {
        }
    }

    fun tutup() {
        try {
            tts?.stop()
            tts?.shutdown()
        } catch (_: Exception) {
        }
        tts = null
    }
}

/** Pemandu untuk layar biasa: baru disiapkan saat pertama kali dipakai, dan ditutup bersama layarnya. */
@Composable
fun rememberPemandu(): () -> Pemandu {
    val app = LocalContext.current.applicationContext
    val wadah = remember { arrayOfNulls<Pemandu>(1) }
    DisposableEffect(Unit) {
        onDispose {
            wadah[0]?.tutup()
            wadah[0] = null
        }
    }
    return remember { { wadah[0] ?: Pemandu(app).also { wadah[0] = it } } }
}
