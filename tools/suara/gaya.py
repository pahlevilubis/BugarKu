"""Karakter suara Naya. Tiap karakter = campuran gaya bawaan Supertonic + tempo + cara ucap + pengolahan akhir.

Semua suaranya buatan mesin (tidak meniru orang tertentu) dan semuanya suara perempuan dewasa."""
import re

from olah import bisikkan, dekat, lembutkan, nada, serakkan


def pelan(t):
    """Cara ucap pelan dan dekat: seruan jadi lembut, akhir ajakan dipanjangkan sedikit."""
    t = t.replace("!", ".")
    t = re.sub(r"\bya([.?])", r"yaa\1", t)
    t = re.sub(r"\byuk([.?])", r"yuuk\1", t)
    return re.sub(r"^Hai\b", "Haai", t)


TAWA = ("Hai! Kangen olahraga, ya?", "Aku suka semangatmu hari ini!", "Makin berkeringat, kamu makin keren.",
        "Istirahat dulu. Keringatmu keren, lho.", "Nah, gitu dong. Kuat banget kamu!", "Yeay, beres! Aku bangga sama kamu.")


def riang(t):
    """Riang: beberapa kalimat diawali tawa kecil."""
    return "Hihi, " + t[0].lower() + t[1:] if t in TAWA else t


def biasa(t):
    return t


GAYA = {
    "lembut": dict(
        nama="Lembut", ket="Rendah dan hangat, bicaranya pelan", campur={"F5": 1.25, "F2": -.25}, laju=.86, ucap=pelan,
        olah=lambda x, sr: dekat(lembutkan(x, sr, -13, 0, 1100), sr, 3.0, 1.0, 3.0, 2.5)),
    "serak": dict(
        nama="Serak basah", ket="Lebih dalam, terdengar napasnya", campur={"F3": .55, "F5": .75, "F2": -.30}, laju=.86, ucap=pelan,
        olah=lambda x, sr: dekat(serakkan(lembutkan(nada(x, sr, -1.2, .985), sr, -6.5, -1, 650), sr), sr, 4.0, 1.0, 2.0, 3.0)),
    "bisik": dict(
        nama="Bisikan", ket="Seperti dibisikkan di telinga", campur={"F5": 1.0}, laju=.84, ucap=pelan,
        olah=lambda x, sr: dekat(bisikkan(x, sr), sr, 0, 0, 0, 2.2, .02)),
    "ceria": dict(
        nama="Ceria", ket="Riang, ada tawa kecilnya", campur={"F2": .55, "F1": .15, "F5": .30}, laju=.98, ucap=riang,
        olah=lambda x, sr: dekat(lembutkan(x, sr, -17, 0, 1500), sr, 2.0, 1.5, 3.0, 2.5)),
    "pelatih": dict(
        nama="Pelatih", ket="Percaya diri, lebih cepat", campur={"F4": .60, "F5": .40}, laju=1.0, ucap=biasa,
        olah=lambda x, sr: dekat(lembutkan(x, sr, -18, 0, 1500), sr, 3.0, 2.0, 2.0, 3.0)),
}
