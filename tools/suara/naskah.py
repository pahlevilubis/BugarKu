"""Semua yang diucapkan Naya: aba-aba, jumlah, nama gerakan, dan kata penyemangat.

Kunci tiap rekaman = teks di app yang disederhanakan (huruf kecil, tanpa tanda baca), sama dengan Rekaman.kunci() di Kotlin."""
import json
import os
import re

AKAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(AKAR, "app/src/main/assets/bugarku.json")
KATA = os.path.join(AKAR, "app/src/main/java/com/bugarku/app/ui/Penyemangat.kt")

SATUAN = "nol satu dua tiga empat lima enam tujuh delapan sembilan sepuluh sebelas".split()


def terbilang(n):
    n = int(n)
    if n < 12:
        return SATUAN[n]
    if n < 20:
        return terbilang(n - 10) + " belas"
    if n < 100:
        return terbilang(n // 10) + " puluh" + (" " + terbilang(n % 10) if n % 10 else "")
    if n < 200:
        return "seratus" + (" " + terbilang(n - 100) if n > 100 else "")
    return terbilang(n // 100) + " ratus" + (" " + terbilang(n % 100) if n % 100 else "")


def kunci(t):
    return re.sub(r" +", " ", re.sub(r"[^a-z0-9 ]", "", t.lower())).strip()


# Cara menyebut nama gerakan: potongan (bahasa, teks). Kata Inggris dibaca dengan lafal Inggris, sisanya lafal Indonesia.
def en(t): return [("en", t)]
def cam(a, b): return [("en", a), ("id", b)]


SEBUT = {
    "push_up": en("Push up."), "push_up_lutut": cam("Push up,", "lutut."), "push_up_dinding": cam("Push up,", "dinding."),
    "incline_push_up": cam("Push up,", "kursi."), "pike_push_up": en("Pike push up."), "dips_kursi": cam("Dips,", "kursi."),
    "push_up_diamond": en("Push up diamond."), "plank_naik_turun": cam("Plank,", "naik turun."), "curl_botol": cam("Curl,", "botol air."),
    "superman": en("Superman."), "bird_dog": en("Bird dog."), "good_morning": en("Good morning."), "crunch": en("Crunch."),
    "plank": en("Plank."), "mountain_climber": en("Mountain climber."), "leg_raise": [("id", "Angkat kaki.")],
    "bicycle_crunch": en("Bicycle crunch."), "dead_bug": en("Dead bug."), "plank_samping": cam("Plank,", "samping."),
    "flutter_kick": en("Flutter kick."), "side_crunch_berdiri": cam("Crunch,", "samping berdiri."), "squat": en("Squat."),
    "lunge": cam("Lunge,", "di tempat."), "glute_bridge": en("Glute bridge."), "wall_sit": en("Wall sit."),
    "jinjit": [("id", "Jinjit.")], "side_lunge": en("Side lunge."), "donkey_kick": en("Donkey kick."),
    "squat_jump": cam("Squat,", "lompat."), "jumping_jack": en("Jumping jack."), "step_jack": en("Step jack."),
    "burpee": [("id", "Berpi.")], "child_pose": en("Child's pose."),
}

ABA = ["Bersiap.", "Mulai.", "Mulai, sisi kanan.", "Ganti sisi.", "Sepuluh detik lagi.", "Istirahat", "Selanjutnya,", "tiap sisi",
       "Latihan selesai.", "Kerja bagus!", "Lanjut, yuk!"]
HITUNG = ["Tiga", "Dua", "Satu"]      # tepat tiap detik, jadi harus lebih pendek dari satu detik


def ucapan_app():
    """Semua kalimat di dalam objek Ucapan (Penyemangat.kt) yang diucapkan."""
    s = open(KATA, encoding="utf-8").read()
    s = s[s.index("object Ucapan"):s.index("fun latihan(")]
    return [t for t in re.findall(r'"([^"]+)"', s) if " " in t]


def semua():
    """[(kunci, potongan [(bahasa, teks)], jenis)] tanpa kembar, urutannya tetap."""
    hasil = {}

    def tambah(teks, baca=None, jenis="kalimat"):
        hasil.setdefault(kunci(teks), (baca if isinstance(baca, list) else [("id", baca or teks)], jenis))

    for t in ABA:
        tambah(t, t if t[-1] in ".,!?" else t + ".", jenis="aba")
    for t in HITUNG:
        tambah(t, t + ".", jenis="hitung")
    for g in json.load(open(DATA, encoding="utf-8"))["gerakan"]:
        tambah(g["nama"], SEBUT.get(g["id"], g["nama"].capitalize() + "."), "nama")
    for n in range(1, 51):
        tambah(f"{n} kali", terbilang(n).capitalize() + " kali.", jenis="jumlah")
    for n in range(60, 101, 10):
        tambah(f"{n} kali", terbilang(n).capitalize() + " kali.", jenis="jumlah")
    for n in range(50, 100, 10):
        tambah(f"{n}", terbilang(n).capitalize() + ",", jenis="jumlah")
    for n in range(5, 60, 5):
        tambah(f"{n} detik", terbilang(n).capitalize() + " detik.", jenis="jumlah")
    for n in range(1, 11):
        tambah(f"{n} menit", terbilang(n).capitalize() + " menit.", jenis="jumlah")
    for n in range(3, 21):
        tambah(f"{n} kali tiap sisi", terbilang(n).capitalize() + " kali tiap sisi.", jenis="jumlah")
    for n in range(10, 50, 5):
        tambah(f"{n} detik tiap sisi", terbilang(n).capitalize() + " detik tiap sisi.", jenis="jumlah")
    for t in ucapan_app():
        tambah(t)
    return [(k, *v) for k, v in hasil.items()]


if __name__ == "__main__":
    s = semua()
    for j in ("aba", "hitung", "nama", "jumlah", "kalimat"):
        a = [x for x in s if x[2] == j]
        print(j, len(a), a[:3])
    print("semua", len(s))
