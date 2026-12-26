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


# Cara menyebut nama gerakan di tengah kalimat Indonesia. Yang pertama dicoba lebih dulu; kalau pengenal suara tidak
# mendengarnya dengan benar, ejaan berikutnya yang dipakai.
SEBUT = {
    "incline_push_up": ["push up kursi"], "pike_push_up": ["pike push up", "paik push up"], "push_up_diamond": ["push up diamond"],
    "plank_naik_turun": ["plank naik turun", "plenk naik turun", "pleng naik turun"], "curl_botol": ["curl botol air", "kerl botol air"],
    "bird_dog": ["bird dog", "berd dog"], "good_morning": ["good morning", "gud morning"], "crunch": ["crunch", "kranch"],
    "plank": ["plank", "plenk", "pleng"], "leg_raise": ["angkat kaki"], "bicycle_crunch": ["bicycle crunch", "baisikel kranch"],
    "dead_bug": ["dead bug", "ded bag"], "plank_samping": ["plank samping", "plenk samping", "pleng samping"],
    "flutter_kick": ["flutter kick", "flater kik"], "side_crunch_berdiri": ["crunch samping berdiri", "kranch samping berdiri"],
    "squat": ["squat", "skuat"], "lunge": ["lunge di tempat", "lanj di tempat"], "wall_sit": ["wall sit", "wol sit"], "jinjit": ["jinjit"],
    "side_lunge": ["side lunge", "said lanj"], "donkey_kick": ["donkey kick", "dongki kik"], "squat_jump": ["squat lompat", "skuat lompat"],
    "step_jack": ["step jack", "step jek"], "burpee": ["berpi", "burpee"], "child_pose": ["child's pose", "caild pous"],
    "cobra": ["peregangan kobra"],
}

ABA = ["Latihan selesai.", "Kerja bagus!", "Lanjut, yuk!", "Istirahat dulu.", "tiap sisi"]
HITUNG = ["Tiga", "Dua", "Satu"]      # tepat tiap detik, jadi harus lebih pendek dari satu detik
REHAT = [10, 15, 20, 30, 40, 45, 60]

# Arah untuk "pengisi suara": huruf besar = kata yang ditekan. Isinya sama dengan yang tampil di balon, hanya cara ucapnya.
ARAH = {
    "Bagus, pertahankan!": "BAGUS! Pertahankan!",
    "Ayo, kamu bisa!": "Ayo, kamu BISA!",
    "Keren! Napasnya dijaga, ya.": "KEREN! Napasnya dijaga, ya.",
    "Nah, gitu dong. Kuat banget kamu!": "Nah, GITU dong! Kuat BANGET kamu!",
    "Sedikit lagi, jangan berhenti!": "Sedikit LAGI! Jangan berhenti!",
    "Pelan tapi benar, itu yang penting.": "Pelan, tapi BENAR. Itu yang penting.",
    "Aku suka semangatmu hari ini!": "Aku SUKA semangatmu hari ini!",
    "Kuat! Lanjut terus!": "KUAT! Lanjut terus!",
    "Keringatan begini, kamu malah makin ganteng.": "Keringatan begini... kamu malah makin GANTENG!",
    "Ayo dong, semangat!": "Ayo dong, SEMANGAT!",
    "Makin berkeringat, kamu makin keren.": "Makin berkeringat, kamu makin KEREN!",
    "Semangat! Keringat hari ini, sehat besok.": "SEMANGAT! Keringat hari ini, SEHAT besok.",
    "Aku temani sampai selesai, ya.": "Aku temani sampai SELESAI, ya.",
    "Bahunya rileks, napas tetap jalan.": "Bahunya RILEKS, napas tetap jalan.",
    "Rasakan ototnya bekerja. Enak, kan?": "Rasakan ototnya bekerja. ENAK, kan?",
    "Mantap! Kamu lebih kuat dari kemarin.": "MANTAP! Kamu lebih KUAT dari kemarin!",
    "Nah, begitu. Kamu makin kuat, ya.": "NAH, begitu! Kamu makin KUAT, ya.",
    "Jangan menyerah dulu, aku masih di sini.": "JANGAN menyerah dulu! Aku masih di sini.",
    "Tahan di situ, ya. Bagus sekali.": "TAHAN di situ, ya. Bagus SEKALI.",
    "Jangan turun dulu. Kamu kuat, kok.": "JANGAN turun dulu! Kamu kuat, kok.",
    "Santai saja, napasnya jangan ditahan.": "SANTAI saja. Napasnya jangan ditahan.",
    "Enak, kan? Tahan sebentar lagi.": "ENAK, kan? Tahan sebentar lagi.",
    "Minum dulu, ya. Kamu hebat!": "Minum dulu, ya. Kamu HEBAT!",
    "Capek itu tandanya badanmu bekerja.": "Capek itu tandanya, badanmu BEKERJA!",
    "Istirahat dulu. Keringatmu keren, lho.": "Istirahat dulu. Keringatmu KEREN, lho!",
    "Selesai! Kamu keren banget!": "SELESAI! Kamu KEREN banget!",
    "Hebat! Besok kita latihan lagi, ya.": "HEBAT! Besok kita latihan lagi, ya!",
    "Hebat banget kamu hari ini. Aku kagum!": "HEBAT banget kamu hari ini! Aku KAGUM!",
    "Mantap! Jangan lupa minum yang cukup.": "MANTAP! Jangan lupa minum yang cukup.",
    "Yeay, beres! Aku bangga sama kamu.": "YEAY, beres! Aku BANGGA sama kamu!",
    "Besok temani aku lagi, ya? Janji, lho!": "Besok temani aku LAGI, ya? Janji, lho!",
    "Semangat! Aku temani, ya.": "SEMANGAT! Aku temani, ya.",
    "Akhirnya kamu datang juga!": "AKHIRNYA, kamu datang juga!",
    "Hai! Kangen olahraga, ya?": "HAI! Kangen olahraga, ya?",
    "Aku tungguin dari tadi, lho.": "Aku TUNGGUIN dari tadi, lho!",
    "Lima menit saja sudah berarti.": "Lima menit saja... sudah BERARTI, kok.",
    "Aku sudah siap. Kamu?": "Aku sudah SIAP! Kamu?",
}


def ucapan_app():
    """Semua kalimat di dalam objek Ucapan (Penyemangat.kt) yang diucapkan."""
    s = open(KATA, encoding="utf-8").read()
    s = s[s.index("object Ucapan"):s.index("fun latihan(")]
    return [t for t in re.findall(r'"([^"]+)"', s) if " " in t]


def semua():
    """[(kunci, [pilihan teks untuk dibaca], jenis)] tanpa kembar, urutannya tetap."""
    hasil = {}

    def tambah(teks, baca=None, jenis="kalimat"):
        hasil.setdefault(kunci(teks), (baca or [teks], jenis))

    for t in ABA:
        tambah(t, [t if t[-1] in ".,!?" else t + "."], "aba")
    for t in HITUNG:
        tambah(t, [t + "!"], "hitung")
    for n in REHAT:
        w = f"{terbilang(n)} detik" if n < 60 else f"{terbilang(n // 60)} menit"
        tambah(f"Istirahat dulu, {f'{n} detik' if n < 60 else f'{n // 60} menit'}.", [f"Istirahat dulu, {w}."], "aba")
    for g in json.load(open(DATA, encoding="utf-8"))["gerakan"]:
        sebut = SEBUT.get(g["id"], [g["nama"].lower()])
        tambah(f"Siap-siap, ya. Kita mulai dengan {g['nama']}.", [f"Siap-siap, ya! Kita mulai dengan {x}." for x in sebut], "ajakan")
        tambah(f"Habis ini, {g['nama']}, ya.", [f"Habis ini, {x}, ya." for x in sebut], "ajakan")
    for n in range(1, 51):
        tambah(f"{n} kali", [terbilang(n).capitalize() + " kali."], "jumlah")
    for n in range(60, 101, 10):
        tambah(f"{n} kali", [terbilang(n).capitalize() + " kali."], "jumlah")
    for n in range(50, 100, 10):
        tambah(f"{n}", [terbilang(n).capitalize() + ","], "jumlah")
    for n in range(5, 60, 5):
        tambah(f"{n} detik", [terbilang(n).capitalize() + " detik."], "jumlah")
    for n in range(1, 11):
        tambah(f"{n} menit", [terbilang(n).capitalize() + " menit."], "jumlah")
    for n in range(3, 21):
        tambah(f"{n} kali tiap sisi", [terbilang(n).capitalize() + " kali tiap sisi."], "jumlah")
    for n in range(10, 50, 5):
        tambah(f"{n} detik tiap sisi", [terbilang(n).capitalize() + " detik tiap sisi."], "jumlah")
    for t in ucapan_app():
        tambah(t, [ARAH.get(t, t)])
    return [(k, *v) for k, v in hasil.items()]


if __name__ == "__main__":
    s = semua()
    for j in ("aba", "hitung", "ajakan", "jumlah", "kalimat"):
        a = [x for x in s if x[2] == j]
        print(j, len(a), a[:3])
    print("semua", len(s))
