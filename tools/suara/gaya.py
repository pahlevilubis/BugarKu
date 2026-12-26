"""Karakter suara Naya. Semuanya buatan mesin (tidak meniru orang tertentu) dan semuanya suara perempuan dewasa.

warna    = campuran gaya bawaan Supertonic yang menentukan siapa yang bicara
intonasi = gaya yang dipinjam untuk naik-turun nadanya, dipakai di bagian awal pembentukan suara sebesar batas
ucap     = cara membaca teks dari naskah.py
olah     = polesan akhir; sengaja tipis, karena olahan yang tebal terdengar seperti robot
dari     = memakai rekaman mentah karakter lain, hanya polesannya yang berbeda"""
from olah import bisikkan, dekat, lembutkan, nada, serakkan


def tenang(t):
    """Seruan dibaca sebagai kalimat biasa, penekanannya tetap."""
    return t.replace("!", ".")


# kalimat yang diberi tawa kecil di suara yang riang
TAWA = {
    "HAI! Kangen olahraga, ya?": "HAI! Kangen olahraga, ya? Hihi.",
    "Aku SUKA semangatmu hari ini!": "Hihi, aku SUKA semangatmu hari ini!",
    "Makin berkeringat, kamu makin KEREN!": "Makin berkeringat, kamu makin KEREN! Hihi.",
    "Istirahat dulu. Keringatmu KEREN, lho!": "Istirahat dulu. Hihi, keringatmu KEREN, lho!",
    "YEAY, beres! Aku BANGGA sama kamu!": "YEAY, beres! Hihi, aku BANGGA sama kamu!",
    "Keringatan begini... kamu malah makin GANTENG!": "Hihi, keringatan begini... kamu malah makin GANTENG!",
}


def riang(t):
    return TAWA.get(t, t)


GAYA = {
    "lembut": dict(
        nama="Lembut", warna={"F5": 1.25, "F2": -.25}, intonasi={"F4": 1}, batas=.25, laju=.94, ucap=tenang,
        olah=lambda x, sr: dekat(lembutkan(nada(x, sr, -1.2, 1.0, 1.25), sr, -17, 0, 1300), sr, 2.5, 1.0, 2.5, 2.2, .035)),
    "bisik": dict(
        nama="Bisikan", dari="lembut", olah=lambda x, sr: dekat(bisikkan(x, sr, -16, 430), sr, 0, 0, 0, 2.2, .015)),
    "serak": dict(
        nama="Serak basah", warna={"F5": 1.3, "F3": .15, "F4": -.45}, intonasi={"F2": 1}, batas=.2, laju=.95, ucap=tenang,
        olah=lambda x, sr: dekat(serakkan(lembutkan(nada(x, sr, -.8, 1.0, 1.35), sr, -8.5, 0, 700), sr, .07), sr, 3.5, 1.0, 2.0, 2.3, .035)),
    "dalam": dict(
        nama="Serak dalam", dari="serak",
        olah=lambda x, sr: dekat(serakkan(lembutkan(nada(x, sr, -1.9, 1.0, 1.4), sr, -12, 0, 750), sr, .04), sr, 4.0, 1.0, 2.0, 2.3, .035)),
    "manis": dict(
        nama="Manja lembut", warna={"F2": .75, "F1": .25, "F5": .25, "F3": -.25}, intonasi={"F2": 1}, batas=.25, laju=1.0, ucap=riang,
        olah=lambda x, sr: dekat(x, sr, 1.5, 1.0, 2.5, 2.0, .035)),
    "ceria": dict(
        nama="Ceria", warna={"F2": .55, "F1": .15, "F5": .30}, intonasi={"F2": 1}, batas=.45, laju=1.0, ucap=riang,
        olah=lambda x, sr: dekat(x, sr, 1.5, 1.0, 2.5, 2.0, .035)),
    "pelatih": dict(
        nama="Pelatih", warna={"F4": .60, "F5": .40}, intonasi={"F2": 1}, batas=.45, laju=1.0, ucap=lambda t: t,
        olah=lambda x, sr: dekat(x, sr, 2.5, 1.5, 1.5, 2.5, .035)),
}
