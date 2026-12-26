"""Pembuat suara: menjalankan Supertonic 3 (ONNX) langsung, supaya intonasi dan warna suara bisa diatur terpisah.

Model ini membentuk suara sedikit demi sedikit. Langkah-langkah awal menentukan irama dan naik-turun nada, langkah akhir
menentukan warna suaranya. Dengan memakai gaya yang lebih ekspresif di awal, bicaranya hidup tanpa mengubah siapa yang bicara."""
import json
import os
import re
import unicodedata

import numpy as np
import onnxruntime as ort

MODEL = "sherpa-onnx-supertonic-3-tts-int8-2026-05-11"
NAMA = {"F1": 0, "F2": 1, "F3": 2, "F4": 3, "F5": 4}


class Mesin:
    def __init__(self, model, utas=1):
        d = os.path.join(model, MODEL, "")
        o = ort.SessionOptions()
        o.intra_op_num_threads, o.log_severity_level = utas, 3
        buka = lambda n: ort.InferenceSession(d + n + ".int8.onnx", o, providers=["CPUExecutionProvider"])
        self.lama, self.baca, self.bentuk, self.bunyi = map(buka, ("duration_predictor", "text_encoder", "vector_estimator", "vocoder"))
        c = json.load(open(d + "tts.json"))
        self.sr, self.kotak = c["ae"]["sample_rate"], c["ae"]["base_chunk_size"] * c["ttl"]["chunk_compress_factor"]
        self.dim = c["ttl"]["latent_dim"] * c["ttl"]["chunk_compress_factor"]
        f = np.frombuffer(open(d + "voice.bin", "rb").read()[48:], dtype="<f4")
        self.T, self.P = f[:10 * 50 * 256].reshape(10, 50, 256), f[10 * 50 * 256:].reshape(10, 8, 16)
        self.huruf = np.frombuffer(open(d + "unicode_indexer.bin", "rb").read(), dtype="<i4")
        self.acak = np.random.default_rng()

    def gaya(self, campuran):
        return [sum(w * a[NAMA[k]] for k, w in campuran.items()).astype(np.float32)[None] for a in (self.T, self.P)]

    def ucap(self, teks, warna, intonasi=None, batas=.25, laju=1.0, suhu=1.1, langkah=10):
        """batas = bagian awal yang memakai gaya intonasi (0-1); suhu > 1 = lebih bervariasi."""
        t = re.sub(r"\s+", " ", unicodedata.normalize("NFKD", teks)).strip()
        i = np.array([[self.huruf[ord(c)] for c in f"<id>{t}</id>"]], dtype=np.int64)
        m = np.ones((1, 1, i.shape[1]), dtype=np.float32)
        g = [self.gaya(intonasi or warna), self.gaya(warna)]
        d = float(self.lama.run(None, {"text_ids": i, "style_dp": g[0][1], "text_mask": m})[0].reshape(-1)[0]) / laju
        e = [self.baca.run(None, {"text_ids": i, "style_ttl": a[0], "text_mask": m})[0] for a in g]
        n = int(np.ceil(d * self.sr / self.kotak))
        x = (self.acak.standard_normal((1, self.dim, n)) * suhu).astype(np.float32)
        lm, semua = np.ones((1, 1, n), dtype=np.float32), np.array([langkah], dtype=np.float32)
        for k in range(langkah):
            q = 0 if k < batas * langkah else 1
            x = self.bentuk.run(None, {"noisy_latent": x, "text_emb": e[q], "style_ttl": g[q][0], "text_mask": m, "latent_mask": lm,
                                       "current_step": np.array([k], dtype=np.float32), "total_step": semua})[0]
        return self.bunyi.run(None, {"latent": x})[0].reshape(-1)[:int(d * self.sr)].astype(np.float32)
