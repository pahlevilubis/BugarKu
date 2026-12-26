"""Ulangi polesan akhir dari rekaman mentah, tanpa merekam lagi. Dipakai setelah mengubah "olah" di gaya.py.

    python3 poles.py KERJA lembut serak dalam ..."""
import glob
import os
import sys

import soundfile as sf

from gaya import GAYA
from olah import keras, pangkas

for g in sys.argv[2:]:
    asal = os.path.join(sys.argv[1], "mentah-" + GAYA[g].get("dari", g))
    os.makedirs(os.path.join(sys.argv[1], g), exist_ok=True)
    for f in sorted(glob.glob(asal + "/*.wav")):
        x, sr = sf.read(f, dtype="float32")
        sf.write(os.path.join(sys.argv[1], g, os.path.basename(f)), keras(pangkas(GAYA[g]["olah"](x, sr), sr, .01, .10), sr), sr, subtype="PCM_16")
    print(g, "selesai", flush=True)
