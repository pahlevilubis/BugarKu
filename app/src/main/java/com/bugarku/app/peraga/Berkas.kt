package com.bugarku.app.peraga

import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.floor
import kotlin.math.sqrt

/*
 * Pembaca berkas peraga 3D (dibuat oleh tools/peraga3d):
 *  - BPM2: model orang (titik, tulang, segitiga)
 *  - BPM3: sama, ditambah tebal garis tepi, jenis tiap kelompok, dan ekspresi muka (Naya)
 *  - BPB1: benda (matras, kursi, dinding, botol, bangku)
 *  - BPG1: 47 gerakan (rotasi tulang per frame)
 * Koordinat: +X depan, +Y kiri badan, +Z atas, cm, lantai di z = 0.
 */

private fun buka(b: ByteArray, vararg tanda: String): ByteBuffer {
    val bb = ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN)
    val t = String(b, 0, 4, Charsets.US_ASCII)
    require(t in tanda) { "Berkas peraga tidak dikenal: $t" }
    bb.position(4)
    return bb
}

private fun ByteBuffer.lompatGenap() {
    position((position() + 3) and 3.inv())
}

private fun ByteBuffer.potong(byte: Int): ByteBuffer {
    val asal = ByteArray(byte)
    get(asal)
    val d = ByteBuffer.allocateDirect(byte).order(ByteOrder.nativeOrder())
    d.put(asal)
    d.position(0)
    return d
}

private fun ByteBuffer.shorts(n: Int): ShortArray {
    val a = ShortArray(n)
    asShortBuffer().get(a)
    position(position() + n * 2)
    return a
}

private fun ByteBuffer.floats(n: Int): FloatArray {
    val a = FloatArray(n)
    asFloatBuffer().get(a)
    position(position() + n * 4)
    return a
}

/** Model orang: 24 byte per titik, dipisah jadi posisi, UV, dan atribut lain untuk OpenGL. */
internal class ModelData(isi: ByteArray) {
    val nTitik: Int
    val nIndeks: Int
    val nTulang: Int

    /** Banyak indeks tiap bagian: badan, kepala, (kuncir, helai rambut lain). */
    val grup: IntArray
    val kepala: FloatArray
    val induk: IntArray
    val posisi: ByteBuffer
    val uv: ByteBuffer
    val atribut: ByteBuffer
    val indeks: ByteBuffer

    /** Jenis tiap kelompok (lihat Naya.kt); null untuk peraga biasa. */
    val jenis: IntArray?

    /** Ekspresi muka: geseran 4 byte per titik untuk [nTitikMuka] titik pertama. */
    val nMorf: Int
    val nTitikMuka: Int
    val skalaMorf: FloatArray
    val morf: ByteArray

    init {
        val b = buka(isi, "BPM2", "BPM3")
        val naya = isi[3] == '3'.code.toByte()
        nTitik = b.int
        nIndeks = b.int
        nTulang = b.int
        val nGrup = b.int
        val kt = b.floats(10)
        val jns = IntArray(nGrup)
        grup = IntArray(nGrup) { i -> b.int.also { if (naya) jns[i] = b.int } }
        jenis = if (naya) jns else null
        kepala = b.floats(nTulang * 3)
        induk = IntArray(nTulang) { b.get().toInt() }
        b.lompatGenap()
        val awal = b.position()
        val p = ByteBuffer.allocateDirect(nTitik * 12).order(ByteOrder.nativeOrder())
        val t = ByteBuffer.allocateDirect(nTitik * 8).order(ByteOrder.nativeOrder())
        for (i in 0 until nTitik) {
            val o = awal + i * LANGKAH
            for (k in 0..2) p.putFloat(kt[k] + (b.getShort(o + k * 2).toInt() and 0xFFFF) / 65535f * kt[3 + k])
            for (k in 0..1) t.putFloat(kt[6 + k] + (b.getShort(o + 12 + k * 2).toInt() and 0xFFFF) / 65535f * kt[8 + k])
        }
        p.position(0)
        t.position(0)
        posisi = p
        uv = t
        atribut = b.potong(nTitik * LANGKAH)
        indeks = b.potong(nIndeks * 2)
        if (naya) {
            b.lompatGenap()
            nMorf = b.int
            nTitikMuka = b.int
            skalaMorf = b.floats(nMorf)
            morf = ByteArray(nMorf * nTitikMuka * 4)
            b.get(morf)
        } else {
            nMorf = 0
            nTitikMuka = 0
            skalaMorf = FloatArray(0)
            morf = ByteArray(0)
        }
    }

    companion object {
        const val LANGKAH = 24
    }
}

internal class BendaData(val nIndeks: Int, val titik: ByteBuffer, val indeks: ByteBuffer) {
    companion object {
        const val LANGKAH = 20

        fun baca(isi: ByteArray): List<BendaData> {
            val b = buka(isi, "BPB1")
            val n = b.int
            return List(n) {
                val nTitik = b.int
                val nIndeks = b.int
                val titik = b.potong(nTitik * LANGKAH)
                val indeks = b.potong(nIndeks * 2)
                b.lompatGenap()
                BendaData(nIndeks, titik, indeks)
            }
        }
    }
}

/** Benda di suatu gerakan: diam di dunia (tulang = -1) atau ikut tulang tertentu. m = matriks 3x4. */
internal class BendaGerak(val mesh: Int, val tulang: Int, val m: FloatArray)

internal class GerakData(
    val id: String,
    val nf: Int,
    val fps: Int,
    /** yaw°, pitch°, pusat xyz, setengah ukuran xyz */
    val kam: FloatArray,
    val benda: List<BendaGerak>,
    val bergerak: ByteArray,
    val akar: ShortArray,
    val diam: ShortArray,
    val gerak: ShortArray,
    val nGerak: Int,
) {
    val detik: Float get() = nf.toFloat() / fps

    companion object {
        fun baca(isi: ByteArray): Map<String, GerakData> {
            val b = buka(isi, "BPG1")
            val n = b.int
            val nTulang = b.int
            val hasil = HashMap<String, GerakData>(n * 2)
            repeat(n) {
                val nama = ByteArray(b.get().toInt() and 0xFF)
                b.get(nama)
                b.lompatGenap()
                val nf = b.short.toInt() and 0xFFFF
                val fps = b.short.toInt() and 0xFFFF
                val nBenda = b.short.toInt() and 0xFFFF
                val nGerak = b.short.toInt() and 0xFFFF
                val kam = b.floats(8)
                val benda = List(nBenda) { BendaGerak(b.short.toInt(), b.short.toInt(), b.floats(12)) }
                val bergerak = ByteArray(nTulang)
                b.get(bergerak)
                b.lompatGenap()
                val akar = b.shorts(nf * 3)
                b.lompatGenap()
                val diam = b.shorts((nTulang - nGerak) * 4)
                val gerak = b.shorts(nf * nGerak * 4)
                val id = String(nama, Charsets.US_ASCII)
                hasil[id] = GerakData(id, nf, fps, kam, benda, bergerak, akar, diam, gerak, nGerak)
            }
            return hasil
        }
    }
}

/** Menghitung matriks 3x4 tiap tulang untuk posisi frame pecahan (dihaluskan di antara dua frame). */
internal class Pose(nTulangMaks: Int = 128) {
    private val q = FloatArray(nTulangMaks * 4)
    private val t = FloatArray(nTulangMaks * 3)

    fun hitung(m: ModelData, g: GerakData, pos: Float, hasil: FloatArray) {
        val nf = g.nf
        val dasar = floor(pos)
        val i0 = ((dasar.toInt() % nf) + nf) % nf
        val i1 = (i0 + 1) % nf
        val a = pos - dasar
        val k = m.kepala
        val s = g.gerak
        var di = 0
        var ai = 0
        for (b in 0 until m.nTulang) {
            var x: Float
            var y: Float
            var z: Float
            var w: Float
            if (g.bergerak[b].toInt() != 0) {
                val p = (i0 * g.nGerak + ai) * 4
                val r = (i1 * g.nGerak + ai) * 4
                ai++
                val ax = s[p].toFloat(); val ay = s[p + 1].toFloat(); val az = s[p + 2].toFloat(); val aw = s[p + 3].toFloat()
                var bx = s[r].toFloat(); var by = s[r + 1].toFloat(); var bz = s[r + 2].toFloat(); var bw = s[r + 3].toFloat()
                if (ax * bx + ay * by + az * bz + aw * bw < 0f) { bx = -bx; by = -by; bz = -bz; bw = -bw }
                x = ax + (bx - ax) * a
                y = ay + (by - ay) * a
                z = az + (bz - az) * a
                w = aw + (bw - aw) * a
            } else {
                val p = di * 4
                di++
                x = g.diam[p].toFloat(); y = g.diam[p + 1].toFloat(); z = g.diam[p + 2].toFloat(); w = g.diam[p + 3].toFloat()
            }
            val l = 1f / sqrt(x * x + y * y + z * z + w * w)
            x *= l; y *= l; z *= l; w *= l
            val par = m.induk[b]
            var gx = x; var gy = y; var gz = z; var gw = w
            val tx: Float
            val ty: Float
            val tz: Float
            if (par < 0) {
                val o = g.akar
                tx = (o[i0 * 3] + (o[i1 * 3] - o[i0 * 3]) * a) * 0.01f
                ty = (o[i0 * 3 + 1] + (o[i1 * 3 + 1] - o[i0 * 3 + 1]) * a) * 0.01f
                tz = (o[i0 * 3 + 2] + (o[i1 * 3 + 2] - o[i0 * 3 + 2]) * a) * 0.01f
            } else {
                val px = q[par * 4]; val py = q[par * 4 + 1]; val pz = q[par * 4 + 2]; val pw = q[par * 4 + 3]
                gx = pw * x + px * w + py * z - pz * y
                gy = pw * y - px * z + py * w + pz * x
                gz = pw * z + px * y - py * x + pz * w
                gw = pw * w - px * x - py * y - pz * z
                val ox = k[b * 3] - k[par * 3]
                val oy = k[b * 3 + 1] - k[par * 3 + 1]
                val oz = k[b * 3 + 2] - k[par * 3 + 2]
                val cx = py * oz - pz * oy
                val cy = pz * ox - px * oz
                val cz = px * oy - py * ox
                tx = t[par * 3] + ox + 2f * (pw * cx + py * cz - pz * cy)
                ty = t[par * 3 + 1] + oy + 2f * (pw * cy + pz * cx - px * cz)
                tz = t[par * 3 + 2] + oz + 2f * (pw * cz + px * cy - py * cx)
            }
            q[b * 4] = gx; q[b * 4 + 1] = gy; q[b * 4 + 2] = gz; q[b * 4 + 3] = gw
            t[b * 3] = tx; t[b * 3 + 1] = ty; t[b * 3 + 2] = tz

            val o = b * 12
            val xx = gx * gx; val yy = gy * gy; val zz = gz * gz
            val xy = gx * gy; val xz = gx * gz; val yz = gy * gz
            val wx = gw * gx; val wy = gw * gy; val wz = gw * gz
            hasil[o] = 1f - 2f * (yy + zz); hasil[o + 1] = 2f * (xy - wz); hasil[o + 2] = 2f * (xz + wy)
            hasil[o + 4] = 2f * (xy + wz); hasil[o + 5] = 1f - 2f * (xx + zz); hasil[o + 6] = 2f * (yz - wx)
            hasil[o + 8] = 2f * (xz - wy); hasil[o + 9] = 2f * (yz + wx); hasil[o + 10] = 1f - 2f * (xx + yy)
            val hx = k[b * 3]; val hy = k[b * 3 + 1]; val hz = k[b * 3 + 2]
            hasil[o + 3] = tx - (hasil[o] * hx + hasil[o + 1] * hy + hasil[o + 2] * hz)
            hasil[o + 7] = ty - (hasil[o + 4] * hx + hasil[o + 5] * hy + hasil[o + 6] * hz)
            hasil[o + 11] = tz - (hasil[o + 8] * hx + hasil[o + 9] * hy + hasil[o + 10] * hz)
        }
    }
}
