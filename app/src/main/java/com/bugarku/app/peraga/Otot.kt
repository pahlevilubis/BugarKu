package com.bugarku.app.peraga

/** Kelompok otot yang bisa disorot. Urutan = nomor di peta otot (tools/peraga3d/otot.py). */
enum class Otot(val kunci: String, val nama: String, val belakang: Boolean) {
    DADA("dada", "Dada", false),
    BAHU("bahu", "Bahu", false),
    BISEP("bisep", "Bisep (lengan depan)", false),
    TRISEP("trisep", "Trisep (lengan belakang)", true),
    LENGAN_BAWAH("lengan_bawah", "Lengan bawah", false),
    PERUT("perut", "Perut", false),
    OBLIK("oblik", "Perut samping", false),
    PUNGGUNG_ATAS("punggung_atas", "Punggung atas", true),
    PUNGGUNG_BAWAH("punggung_bawah", "Punggung bawah", true),
    BOKONG("bokong", "Bokong", true),
    PAHA_DEPAN("paha_depan", "Paha depan", false),
    PAHA_BELAKANG("paha_belakang", "Paha belakang", true),
    BETIS("betis", "Betis", true),
    LEHER("leher", "Leher", true),
    PAHA_DALAM("paha_dalam", "Paha dalam", false),
    ;

    companion object {
        /** Kuat sorotan: utama merah, pendukung kuning. */
        const val UTAMA = 1f
        const val PENDUKUNG = 0.45f

        fun dari(kunci: String): Otot? = entries.firstOrNull { it.kunci == kunci }

        /** Susun nilai 16 kelompok untuk mesin (indeks 0 = bukan otot). */
        fun nilai(utama: List<Otot>, pendukung: List<Otot>): FloatArray {
            val a = FloatArray(16)
            pendukung.forEach { a[it.ordinal + 1] = PENDUKUNG }
            utama.forEach { a[it.ordinal + 1] = UTAMA }
            return a
        }
    }
}
