"""Rekam semua kalimat (naskah.py) dalam satu karakter suara (gaya.py).

    python3 rekam.py MODEL KERJA lembut [serak ...]

MODEL = map berisi sherpa-onnx-supertonic-3-tts-int8-2026-05-11 dan sherpa-onnx-whisper-small (lihat README.md).
KERJA = map hasil; rekaman yang sudah ada tidak diulang, jadi aman dihentikan dan dilanjutkan.
Tiap kalimat didengarkan ulang oleh pengenal suara; yang salah ucap direkam lagi, lalu diambil yang paling jelas."""
import json
import os
import re
import struct
import sys
import warnings

os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.filterwarnings("ignore")
import jiwer
import librosa
import numpy as np
import sherpa_onnx
import soundfile as sf

import naskah
from gaya import GAYA
from olah import keras, pangkas

SR = 44100
CEPAT = {"hitung": 1.18}
F = dict(F1=0, F2=1, F3=2, F4=3, F5=4)


class Studio:
    def __init__(self, model, kerja, utas=1):
        d = os.path.join(model, "sherpa-onnx-supertonic-3-tts-int8-2026-05-11", "")
        b = open(d + "voice.bin", "rb").read()
        n = np.frombuffer(b[48:], dtype="<f4")
        T, P = n[:10 * 50 * 256].reshape(10, 50, 256), n[10 * 50 * 256:].reshape(10, 8, 16)
        self.urut = list(GAYA)
        t = np.stack([sum(w * T[F[k]] for k, w in GAYA[g]["campur"].items()) for g in self.urut]).astype("<f4")
        p = np.stack([sum(w * P[F[k]] for k, w in GAYA[g]["campur"].items()) for g in self.urut]).astype("<f4")
        gaya = os.path.join(kerja, f"gaya-{os.getpid()}.bin")
        open(gaya, "wb").write(struct.pack("<6q", len(t), 50, 256, len(t), 8, 16) + t.tobytes() + p.tobytes())
        self.tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
            supertonic=sherpa_onnx.OfflineTtsSupertonicModelConfig(
                duration_predictor=d + "duration_predictor.int8.onnx", text_encoder=d + "text_encoder.int8.onnx",
                vector_estimator=d + "vector_estimator.int8.onnx", vocoder=d + "vocoder.int8.onnx",
                tts_json=d + "tts.json", unicode_indexer=d + "unicode_indexer.bin", voice_style=gaya), num_threads=utas)))
        os.remove(gaya)
        w = os.path.join(model, "sherpa-onnx-whisper-small", "small-")
        self.telinga = sherpa_onnx.OfflineRecognizer.from_whisper(
            encoder=w + "encoder.int8.onnx", decoder=w + "decoder.int8.onnx", tokens=w + "tokens.txt",
            language="id", task="transcribe", num_threads=utas)

    def ucap(self, potongan, karakter, laju=1.0):
        """Bacakan potongan [(bahasa, teks)] dan sambung rapat."""
        g = GAYA[karakter]
        hasil = []
        for i, (bahasa, teks) in enumerate(potongan):
            c = sherpa_onnx.GenerationConfig()
            c.sid, c.speed, c.num_steps, c.extra = self.urut.index(karakter), g["laju"] * laju, 14, {"lang": bahasa}
            a = self.tts.generate(g["ucap"](teks) if bahasa == "id" else teks, c)
            hasil.append(pangkas(np.array(a.samples, dtype=np.float32), a.sample_rate, .03 if i == 0 else .0, .08 if i == len(potongan) - 1 else .015))
        return np.concatenate(hasil)

    def dengar(self, x):
        y = librosa.resample(np.r_[np.zeros(int(.35 * SR), np.float32), x, np.zeros(int(.4 * SR), np.float32)], orig_sr=SR, target_sr=16000)
        s = self.telinga.create_stream()
        s.accept_waveform(16000, y / max(1e-6, abs(y).max()) * .7)
        self.telinga.decode_stream(s)
        return s.result.text.strip()


# ejaan lain yang bunyinya sama menurut pengenal suara
EJAAN = (("nafas", "napas"), ("setiap", "tiap"), ("relax", "rileks"), ("selamatpagi", "goodmorning"), ("tricep", "trisep"), ("squad", "squat"),
         ("squatz", "squat"), ("cobra", "kobra"), ("birddock", "birddog"), ("bungkok", "bungkuk"), ("prega", "perega"), ("pereka", "perega"))


def samakan(t):
    t = re.sub(r"\d+", lambda m: " " + naskah.terbilang(m.group()) + " ", t.lower())
    t = re.sub(r"[^a-z]", "", t)
    for a, b in EJAAN:
        t = t.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", t)


def diucapkan(potongan, karakter):
    """Teks yang seharusnya terdengar."""
    return " ".join(GAYA[karakter]["ucap"](t) if b == "id" else t for b, t in potongan)


def main():
    model, kerja, daftar = sys.argv[1], sys.argv[2], sys.argv[3:]
    s = Studio(model, kerja)
    isi = naskah.semua()
    for g in daftar:
        out = os.path.join(kerja, g)
        os.makedirs(out, exist_ok=True)
        berkas = {k: os.path.join(out, k.replace(" ", "_") + ".wav") for k, _, _ in isi}
        catatan = os.path.join(out, "lulus.json")
        lulus = json.load(open(catatan)) if os.path.exists(catatan) else {}

        def rekam(p, j):
            x = s.ucap(p, g, CEPAT.get(j, 1))
            return keras(pangkas(GAYA[g]["olah"](x, SR), SR, .01, .10), SR)

        for k, p, j in isi:
            if not os.path.exists(berkas[k]):
                sf.write(berkas[k], rekam(p, j), SR, subtype="PCM_16")
                lulus.pop(k, None)
        baca = lambda k: sf.read(berkas[k], dtype="float32")[0]
        teks = {k: diucapkan(p, g) for k, p, _ in isi}
        jeda = np.zeros(int(.25 * SR), np.float32)

        def nilai(k, j, x):
            """Seberapa salah ucapannya (0 = tepat). Potongan pendek didengarkan di dalam kalimat, seperti nanti di aplikasi."""
            depan, belakang = {"nama": (["selanjutnya"], ["12 kali"]), "jumlah": (["selanjutnya", "push up"], []),
                               "hitung": ([], [])}.get(j, ([], []))
            suara = np.concatenate([y for a in [*map(baca, depan), x, *map(baca, belakang)] for y in (a, jeda)])
            harap = samakan(" ".join([teks[a] for a in depan] + [teks[k]] + [teks[a] for a in belakang]))
            dengar = s.dengar(suara)
            return jiwer.cer(harap, samakan(dengar) or "-") * len(harap) / len(samakan(teks[k])), dengar

        # kelompok 24 detik diperiksa sekaligus; hanya kelompok yang tidak tepat yang diperiksa satu per satu
        sisa = [x for x in isi if x[0] not in lulus]
        sisa = sisa[::7] + [x for i, x in enumerate(sisa) if i % 7]
        kelompok, lama = [[]], 0
        for x in sisa:
            d = len(baca(x[0])) / SR + .6
            if lama + d > 24:
                kelompok.append([])
                lama = 0
            kelompok[-1].append(x)
            lama += d
        print(f"== {g}: {len(sisa)} rekaman diperiksa", flush=True)
        for kel in filter(None, kelompok):
            gab = np.concatenate([y for k, _, _ in kel for y in (baca(k), jeda, jeda)])
            if samakan(" ".join(teks[k] for k, _, _ in kel)) == samakan(s.dengar(gab)):
                lulus.update({k: 0 for k, _, _ in kel})
            else:
                for k, p, j in kel:
                    x = baca(k)
                    terbaik = (*nilai(k, j, x), x)
                    for _ in range(7):
                        if terbaik[0] <= .001:
                            break
                        x = rekam(p, j)
                        terbaik = min(terbaik, (*nilai(k, j, x), x), key=lambda c: c[0])
                    sf.write(berkas[k], terbaik[2], SR, subtype="PCM_16")
                    lulus[k] = round(terbaik[0], 2)
                    if terbaik[0] > .001:
                        print(f"   {g} | {k} | {terbaik[0]:.2f} | {terbaik[1]}", flush=True)
            json.dump(lulus, open(catatan, "w"))
        print(f"== {g} selesai", flush=True)


if __name__ == "__main__":
    main()
