"""Rekam semua kalimat (naskah.py) dalam karakter-karakter suara (gaya.py).

    python3 rekam.py MODEL KERJA lembut serak manis ceria pelatih

MODEL = map berisi model pembuat suara dan pengenal suara (lihat README.md).
KERJA = map hasil; yang sudah ada tidak diulang, jadi aman dihentikan dan dilanjutkan.
Tiap kalimat direkam beberapa kali lalu diambil yang intonasinya paling hidup dan bunyinya paling bersih. Setelah itu semuanya
didengarkan ulang oleh pengenal suara; yang salah ucap direkam lagi. Karakter yang meminjam rekaman ("dari") ikut dibuat."""
import json
import os
import re
import sys
import warnings

os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.filterwarnings("ignore")
import jiwer
import librosa
import numpy as np
import parselmouth
import sherpa_onnx
import soundfile as sf
from speechmos import dnsmos

import naskah
from gaya import GAYA
from mesin import Mesin
from olah import keras, pangkas

SR = 44100
CEPAT = {"hitung": 1.15}
CUKUP = {"ajakan": .16}      # nama gerakan berbahasa Inggris sering salah ditulis pengenal suara, padahal ucapannya benar
ULANG = {"kalimat": 3, "aba": 3, "hitung": 3, "ajakan": 1, "jumlah": 1}

# ejaan lain yang bunyinya sama menurut pengenal suara
EJAAN = (("nafas", "napas"), ("yeay", "yay"), ("setiap", "tiap"), ("relax", "rileks"), ("selamatpagi", "goodmorning"), ("gudmorning", "goodmorning"),
         ("tricep", "trisep"), ("squad", "squat"), ("skuat", "squat"), ("squatz", "squat"), ("cobra", "kobra"), ("birddock", "birddog"), ("berddog", "birddog"),
         ("bungkok", "bungkuk"), ("prega", "perega"), ("pereka", "perega"), ("berpi", "burpee"), ("borpi", "burpee"), ("borpee", "burpee"), ("berpee", "burpee"),
         ("plenk", "plank"), ("pleng", "plank"), ("kranch", "crunch"), ("baisikel", "bicycle"), ("dedbag", "deadbug"), ("saidlanj", "sidelunge"),
         ("lanj", "lunge"), ("flaterkik", "flutterkick"), ("dongkikik", "donkeykick"), ("wolsit", "wallsit"), ("stepjek", "stepjack"), ("paik", "pike"),
         ("kerl", "curl"), ("caildpous", "childspose"), ("tau", "tahu"), ("lho", "lo"), ("loh", "lo"))


def samakan(t):
    t = re.sub(r"\d+", lambda m: " " + naskah.terbilang(m.group()) + " ", t.lower())
    t = re.sub(r"[^a-z]", "", t)
    for a, b in EJAAN:
        t = t.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", t)


class Studio:
    def __init__(self, model, utas=1):
        self.mesin = Mesin(model, utas)
        w = os.path.join(model, "sherpa-onnx-whisper-small", "small-")
        self.telinga = sherpa_onnx.OfflineRecognizer.from_whisper(
            encoder=w + "encoder.int8.onnx", decoder=w + "decoder.int8.onnx", tokens=w + "tokens.txt",
            language="id", task="transcribe", num_threads=utas)

    def dengar(self, x):
        y = librosa.resample(np.r_[np.zeros(int(.35 * SR), np.float32), x, np.zeros(int(.4 * SR), np.float32)], orig_sr=SR, target_sr=16000)
        s = self.telinga.create_stream()
        s.accept_waveform(16000, y / max(1e-6, abs(y).max()) * .7)
        self.telinga.decode_stream(s)
        return s.result.text.strip()

    def mentah(self, teks, g, jenis, ulang=1):
        """Beberapa kali rekam, ambil yang bunyinya bersih dan nadanya paling hidup."""
        a, calon = GAYA[g], []
        for _ in range(ulang):
            x = pangkas(self.mesin.ucap(a["ucap"](teks), a["warna"], a["intonasi"], a["batas"], a["laju"] * CEPAT.get(jenis, 1)), SR)
            calon.append((self.nilai(x) if ulang > 1 else 0, x))
        return max(calon, key=lambda c: c[0])[1]

    @staticmethod
    def nilai(x):
        z = librosa.resample(x, orig_sr=SR, target_sr=16000)
        z = np.tile(np.r_[z, np.zeros(3200, np.float32)], int(np.ceil(9.2 * 16000 / (len(z) + 3200))))
        m = dnsmos.run((z / max(1e-6, abs(z).max()) * .9).astype(np.float32), 16000)
        f = parselmouth.Sound(x.astype(np.float64), SR).to_pitch(.01, 90, 550).selected_array["frequency"]
        f = f[f > 0]
        rentang = 12 * np.log2(np.percentile(f, 95) / np.percentile(f, 5)) if len(f) > 8 else 0
        return m["p808_mos"] + .5 * m["ovrl_mos"] + .06 * min(rentang, 14) - .1 * max(0, rentang - 18)


def main():
    model, kerja, daftar = sys.argv[1], sys.argv[2], sys.argv[3:]
    s, isi = Studio(model), naskah.semua()
    jeda = np.zeros(int(.25 * SR), np.float32)
    for g in daftar:
        keluarga = [g] + [k for k, a in GAYA.items() if a.get("dari") == g]
        # yang polesannya paling tebal yang didengarkan ulang; kalau itu jelas, yang lain juga jelas
        uji = keluarga[-1] if g == "lembut" else g
        map_mentah = os.path.join(kerja, "mentah-" + g)
        for d in [map_mentah] + [os.path.join(kerja, k) for k in keluarga]:
            os.makedirs(d, exist_ok=True)
        berkas = lambda k, d: os.path.join(kerja, d, k.replace(" ", "_") + ".wav")
        catatan = os.path.join(map_mentah, "lulus.json")
        lulus = json.load(open(catatan)) if os.path.exists(catatan) else {}
        ucap = GAYA[g]["ucap"]

        def poles(x, k):
            return keras(pangkas(GAYA[k]["olah"](x, SR), SR, .01, .10), SR)

        def simpan(k, x):
            for d in keluarga:
                sf.write(berkas(k, d), poles(x, d), SR, subtype="PCM_16")
            sf.write(berkas(k, "mentah-" + g), x, SR, subtype="PCM_16")

        baru = [q for q in isi if not os.path.exists(berkas(q[0], "mentah-" + g))]
        print(f"== {g}: merekam {len(baru)} dari {len(isi)}", flush=True)
        for k, pilihan, j in baru:
            lulus.pop(k, None)
            simpan(k, s.mentah(pilihan[0], g, j, ULANG[j]))
        baca = lambda k: sf.read(berkas(k, uji), dtype="float32")[0]
        teks = {k: ucap(p[0]) for k, p, _ in isi}

        def salah(k, j, x):
            """Seberapa salah ucapannya (0 = tepat). Jumlah didengarkan sesudah ajakannya, seperti nanti di aplikasi."""
            depan = "habis ini push up ya" if j == "jumlah" else None
            d = s.dengar(np.concatenate([baca(depan), jeda, x]) if depan else x)
            harap = samakan((teks[depan] if depan else "") + teks[k])
            return jiwer.cer(harap, samakan(d) or "-") * len(harap) / max(1, len(samakan(teks[k]))), d

        sisa = [q for q in isi if q[0] not in lulus]
        sisa = sisa[::7] + [q for i, q in enumerate(sisa) if i % 7]      # selang-seling supaya tidak seragam
        kelompok, lama = [[]], 0
        for q in sisa:
            d = len(baca(q[0])) / SR + .6
            if lama + d > 24:
                kelompok.append([])
                lama = 0
            kelompok[-1].append(q)
            lama += d
        print(f"== {g}: {len(sisa)} rekaman didengarkan ulang", flush=True)
        for kel in filter(None, kelompok):
            gab = np.concatenate([y for k, _, _ in kel for y in (baca(k), jeda, jeda)])
            if samakan("".join(teks[k] for k, _, _ in kel)) == samakan(s.dengar(gab)):
                lulus.update({k: 0 for k, _, _ in kel})
            else:
                for k, pilihan, j in kel:
                    nilai, dengar = salah(k, j, baca(k))
                    terbaik = (nilai, dengar, None)
                    for n in range(6):
                        if terbaik[0] <= CUKUP.get(j, .04):
                            break
                        x = s.mentah(pilihan[(n + 1) % len(pilihan)], g, j)
                        nilai, dengar = salah(k, j, poles(x, uji))
                        if nilai < terbaik[0]:
                            terbaik = (nilai, dengar, x)
                    if terbaik[2] is not None:
                        simpan(k, terbaik[2])
                    lulus[k] = round(terbaik[0], 2)
                    if terbaik[0] > CUKUP.get(j, .04):
                        print(f"   {g} | {k} | {terbaik[0]:.2f} | {terbaik[1]}", flush=True)
            json.dump(lulus, open(catatan, "w"))
        print(f"== {g} selesai", flush=True)


if __name__ == "__main__":
    main()
