package com.bugarku.app.ui

import android.content.Context
import android.graphics.BitmapFactory
import android.graphics.SurfaceTexture
import android.util.LruCache
import android.view.TextureView
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.calculatePan
import androidx.compose.foundation.gestures.calculateZoom
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.positionChange
import androidx.compose.ui.input.pointer.util.VelocityTracker
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import com.bugarku.app.data.Gerakan
import com.bugarku.app.data.Store
import com.bugarku.app.peraga.Mesin
import com.bugarku.app.peraga.Tampilan
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlin.math.abs
import kotlin.math.round

/** Pose berdiri santai, dipakai di pilihan peraga dan peta otot. */
const val GERAK_DIAM = "diam"

/** Latar studio, sama dengan latar di dalam gambar 3D. */
@Composable
fun latarPeraga(): Brush =
    if (LocalGelap.current) Brush.verticalGradient(listOf(Color(0xFF30353E), Color(0xFF1E2126)))
    else Brush.verticalGradient(listOf(Color(0xFFF6F7F9), Color(0xFFE3E7EC)))

/** Sudut pandang peraga 3D: diputar dengan jari atau lewat tombol. */
@Stable
class KendaliPeraga {
    internal val tampilan = Tampilan()

    /** true kalau sudut pandang sudah diubah dari bawaannya. */
    var berubah by mutableStateOf(false)
        private set

    /** [dx], [dy] = geseran jari dibagi lebar layar peraga. */
    fun putar(dx: Float, dy: Float) {
        val t = tampilan
        t.yaw -= dx * 200f
        t.pitch = (t.pitch + dy * 90f).coerceIn(-14f, 60f)
        berubah = true
        Mesin.bangunkan(t)
    }

    fun perbesar(f: Float) {
        val t = tampilan
        t.zoom = (t.zoom * f).coerceIn(0.8f, 3f)
        berubah = true
        Mesin.bangunkan(t)
    }

    /** Putar ke sudut tertentu (derajat dari sudut bawaan) lewat jalan terdekat. */
    fun arahkan(yaw: Float) {
        val t = tampilan
        t.yaw = yaw + 360f * round((t.yaw - yaw) / 360f)
        t.pitch = 0f
        t.zoom = 1f
        Mesin.bangunkan(t)
    }

    fun kembalikan() {
        arahkan(0f)
        berubah = false
    }
}

@Composable
fun rememberKendali(): KendaliPeraga = remember { KendaliPeraga() }

/** Peraga 3D untuk satu gerakan. */
@Composable
fun Peraga3D(
    g: Gerakan,
    modifier: Modifier = Modifier,
    kendali: KendaliPeraga = rememberKendali(),
    jalan: Boolean = true,
    kecepatan: Float = 1f,
    modeOtot: Boolean = false,
    /** 0 = kedua sisi, 1 = kanan, 2 = kiri */
    sisi: Int = 0,
    bisaDiputar: Boolean = true,
    /** true = geser ke atas/bawah juga memutar (jangan dipakai di dalam halaman yang digulir). */
    geserTegak: Boolean = false,
    sudut: Dp = 20.dp,
) = Peraga3D(
    id = g.id, otot = g.nilaiOtot, modifier = modifier, kendali = kendali, jalan = jalan, kecepatan = kecepatan,
    modeOtot = modeOtot, sisi = sisi, gantian = g.gantian, bisaDiputar = bisaDiputar,
    geserTegak = geserTegak, sudut = sudut,
)

/**
 * Orang 3D yang bergerak. Selama model dimuat (atau kalau HP tidak mendukung OpenGL ES 3.0)
 * yang terlihat adalah gambar diamnya.
 */
@Composable
fun Peraga3D(
    id: String,
    otot: FloatArray,
    modifier: Modifier = Modifier,
    kendali: KendaliPeraga = rememberKendali(),
    jalan: Boolean = true,
    kecepatan: Float = 1f,
    modeOtot: Boolean = false,
    sisi: Int = 0,
    gantian: Boolean = false,
    bisaDiputar: Boolean = true,
    geserTegak: Boolean = false,
    sudut: Dp = 20.dp,
) {
    val gelap = LocalGelap.current
    val wanita = Store.peragaWanita
    val t = kendali.tampilan
    var tampil by remember { mutableStateOf(false) }
    val pudar by animateFloatAsState(if (tampil) 0f else 1f, tween(220), label = "pudar")

    SideEffect {
        t.gerak = id
        t.model = if (wanita) "wanita" else "pria"
        t.otot = otot
        t.gelap = gelap
        t.jalan = jalan
        t.kecepatan = kecepatan
        t.modeOtot = modeOtot
        t.sisi = sisi
        t.gantian = gantian
        Mesin.bangunkan(t)
    }

    Box(modifier.clip(RoundedCornerShape(sudut)).background(latarPeraga())) {
        AndroidView(
            factory = { ctx ->
                TextureView(ctx).apply {
                    isOpaque = true
                    surfaceTextureListener = object : TextureView.SurfaceTextureListener {
                        override fun onSurfaceTextureAvailable(st: SurfaceTexture, w: Int, h: Int) {
                            Mesin.pasang(ctx, t, st)
                        }

                        override fun onSurfaceTextureSizeChanged(st: SurfaceTexture, w: Int, h: Int) {
                            Mesin.bangunkan(t, paksa = true)
                        }

                        override fun onSurfaceTextureDestroyed(st: SurfaceTexture): Boolean {
                            Mesin.lepas(ctx, t, st)
                            tampil = false
                            return false // dibebaskan oleh utas GL setelah selesai dipakai
                        }

                        override fun onSurfaceTextureUpdated(st: SurfaceTexture) {
                            if (!tampil) tampil = true
                        }
                    }
                }
            },
            modifier = Modifier.fillMaxSize(),
        )
        if (pudar > 0.01f) {
            GambarGerakan(id, Modifier.fillMaxSize().alpha(pudar), sudut = 0.dp)
        }
        if (bisaDiputar) {
            Box(
                Modifier
                    .fillMaxSize()
                    .pointerInput(kendali) { detectTapGestures(onDoubleTap = { kendali.kembalikan() }) }
                    .pointerInput(kendali, geserTegak) { putarDenganJari(kendali, geserTegak) }
            )
        }
    }
}

/**
 * Geser = putar, cubit = perbesar. Tanpa [geserTegak], geser ke atas/bawah dibiarkan supaya halaman tetap bisa digulir.
 */
private suspend fun androidx.compose.ui.input.pointer.PointerInputScope.putarDenganJari(k: KendaliPeraga, geserTegak: Boolean) {
    awaitEachGesture {
        awaitFirstDown(requireUnconsumed = false)
        val lebar = size.width.coerceAtLeast(1).toFloat()
        val ambang = viewConfiguration.touchSlop
        val lacak = VelocityTracker()
        var terkunci = false
        var total = Offset.Zero
        while (true) {
            val e = awaitPointerEvent()
            val jari = e.changes.filter { it.pressed }
            if (jari.isEmpty()) break
            if (jari.size >= 2) {
                terkunci = true
                lacak.resetTracking()
                val f = e.calculateZoom()
                val p = e.calculatePan()
                if (f != 1f) k.perbesar(f)
                k.putar(p.x / lebar, p.y / lebar)
                e.changes.forEach { it.consume() }
                continue
            }
            val c = jari[0]
            if (!terkunci && c.isConsumed) return@awaitEachGesture // halaman sedang digulir
            val d = c.positionChange()
            if (!terkunci) {
                total += d
                if (geserTegak && total.getDistance() > ambang) terkunci = true
                else if (abs(total.x) > ambang && abs(total.x) > abs(total.y)) terkunci = true
                else if (abs(total.y) > ambang) return@awaitEachGesture
            }
            if (terkunci) {
                k.putar(d.x / lebar, d.y / lebar)
                lacak.addPosition(c.uptimeMillis, c.position)
                c.consume()
            }
        }
        if (terkunci) {
            val v = lacak.calculateVelocity().x / lebar
            if (abs(v) > 0.4f) k.putar((v * 0.16f).coerceIn(-0.7f, 0.7f), 0f)
        }
    }
}

/** Gambar diam tiap gerakan (assets/peraga/mini), disimpan sementara di memori. */
private object Mini {
    private val simpan = object : LruCache<String, ImageBitmap>(20 * 1024) {
        override fun sizeOf(key: String, value: ImageBitmap): Int = value.width * value.height * 4 / 1024
    }

    fun ada(kunci: String): ImageBitmap? = simpan.get(kunci)

    fun muat(context: Context, kunci: String): ImageBitmap? = simpan.get(kunci) ?: try {
        context.assets.open("peraga/mini/$kunci.webp").use { BitmapFactory.decodeStream(it) }
            ?.asImageBitmap()?.also { simpan.put(kunci, it) }
    } catch (_: Exception) {
        null
    }
}

/** Gambar diam peraga untuk daftar dan kartu. */
@Composable
fun GambarGerakan(
    id: String,
    modifier: Modifier = Modifier,
    sudut: Dp = 20.dp,
    latar: Boolean = true,
    /** Paksa peraga tertentu (pilihan di pengaturan); null = ikut pengaturan. */
    wanita: Boolean? = null,
) {
    val context = LocalContext.current
    val kunci = (if (wanita ?: Store.peragaWanita) "w_" else "p_") + id
    val gambar by produceState(Mini.ada(kunci), kunci) {
        value = Mini.ada(kunci) ?: withContext(Dispatchers.IO) { Mini.muat(context, kunci) }
    }
    val dasar = if (latar) modifier.clip(RoundedCornerShape(sudut)).background(latarPeraga()) else modifier
    Box(dasar) {
        gambar?.let {
            Image(it, null, Modifier.fillMaxSize().padding(4.dp), contentScale = ContentScale.Fit)
        }
    }
}

/** Peraga berdiri untuk pilihan Wanita/Pria. */
@Composable
fun GambarPeraga(wanita: Boolean, modifier: Modifier = Modifier) =
    GambarGerakan(GERAK_DIAM, modifier, sudut = 14.dp, wanita = wanita)
