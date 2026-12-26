"""Cek data sebelum build: JSON valid, semua rujukan ada, dan tiap gerakan punya animasi 3D + gambar kecil."""
import json
import os
import struct
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "app/src/main/assets/bugarku.json"
with open(path, encoding="utf-8") as f:
    d = json.load(f)
aset = os.path.join(os.path.dirname(path), "peraga")
OTOT = {"dada", "bahu", "bisep", "trisep", "lengan_bawah", "perut", "oblik", "punggung_atas", "punggung_bawah",
        "bokong", "paha_depan", "paha_belakang", "betis", "leher", "paha_dalam"}


def baca_gerak(nama):
    """id gerakan -> banyak frame, sambil memastikan ukuran berkas pas"""
    b = open(os.path.join(aset, nama), "rb").read()
    assert b[:4] == b"BPG1", nama
    n, tulang = struct.unpack_from("<II", b, 4)
    o, hasil = 12, {}
    genap = lambda x: (x + 3) & ~3
    for _ in range(n):
        pj = b[o]
        gid = b[o + 1:o + 1 + pj].decode()
        o = genap(o + 1 + pj)
        nf, fps, nb, na = struct.unpack_from("<HHHH", b, o)
        o += 8 + 32 + nb * 52 + genap(tulang) + genap(nf * 6) + (tulang - na) * 8 + nf * na * 8
        assert nf >= 2 and fps > 0, gid
        hasil[gid] = nf
    assert o == len(b), f"{nama}: ukuran tidak pas {o} != {len(b)}"
    return hasil


PERAGA = (("naya", "n"), ("wanita", "w"), ("pria", "p"))
GAYA = ("diam", "sapa", "semangat", "minum", "sorak")      # bukan latihan: berdiri, menyapa, menyemangati, minum, bersorak
animasi = {k: baca_gerak(f"gerak_{k}.bin") for k, _ in PERAGA}
for k, awal in PERAGA:
    tanda = open(os.path.join(aset, f"{k}.bin"), "rb").read(4)
    assert tanda == (b"BPM3" if k == "naya" else b"BPM2"), k
    for gaya in GAYA:
        assert gaya in animasi[k], f"animasi {k} tidak ada: {gaya}"
        assert os.path.getsize(os.path.join(aset, "mini", f"{awal}_{gaya}.webp")) > 500, gaya
for t in ("badan", "baju", "lain", "muka", "rambut", "badan_o"):
    assert os.path.getsize(os.path.join(aset, "tex", f"n_{t}.webp")) > 500, t

kat = {k["id"] for k in d["kategori"]}
gid = set()
for g in d["gerakan"]:
    for kunci in ("id", "nama", "kat", "otot", "tipe", "n", "langkah", "utama", "pendukung"):
        assert kunci in g, f"{g.get('id')}: kunci {kunci} tidak ada"
    assert g["kat"] in kat, g["id"]
    assert g["utama"] and set(g["utama"] + g["pendukung"]) <= OTOT, g["id"]
    assert not set(g["utama"]) & set(g["pendukung"]), g["id"]
    for k, awal in PERAGA:
        assert g["id"] in animasi[k], f"animasi {k} tidak ada: {g['id']}"
        assert os.path.getsize(os.path.join(aset, "mini", f"{awal}_{g['id']}.webp")) > 500, g["id"]
    if g["gantian"]:
        assert all(a[g["id"]] % 2 == 0 for a in animasi.values()), f"{g['id']}: frame harus genap supaya bisa dibagi kanan/kiri"
    gid.add(g["id"])

sid = set()
for s in d["sesi"]:
    for it in s["item"]:
        assert it["g"] in gid, f"sesi {s['id']}: {it['g']}"
    sid.add(s["id"])

for p in d["program"]:
    assert len(p["hari"]) == 28, p["id"]
    for h in p["hari"]:
        assert h["sesi"] == "" or h["sesi"] in sid, f"program {p['id']}: {h['sesi']}"

for a in d["artikel"]:
    for b in a["isi"]:
        assert b["t"] in ("h", "p", "d", "c"), a["id"]

# ── suara Naya: semua kalimat sudah direkam di setiap karakter, dan berkasnya utuh ──
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "suara"))
import naskah  # noqa: E402

SUARA = ("lembut", "bisik", "serak", "dalam", "manis", "ceria", "pelatih")
perlu = {k for k, _, _ in naskah.semua()}
kotlin = open(os.path.join(naskah.AKAR, "app/src/main/java/com/bugarku/app/latihan/Rekaman.kt"), encoding="utf-8").read()
for v in SUARA:
    assert f'PilihanSuara("{v}"' in kotlin, f"suara {v} tidak ada di PILIHAN_SUARA"
    isi = json.load(open(os.path.join(os.path.dirname(aset), "suara", f"{v}.json")))
    b = open(os.path.join(os.path.dirname(aset), "suara", f"{v}.ogg"), "rb").read()
    assert not perlu - set(isi), f"suara {v} belum merekam: {sorted(perlu - set(isi))}"
    o = 0
    for k, (awal, panjang, ms, mulut, bentuk) in isi.items():
        assert awal == o and b[awal:awal + 4] == b"OggS" and 200 < ms < 8000 and abs(len(mulut) * 40 - ms) <= 40, f"{v}: {k}"
        assert len(bentuk) == len(mulut) and set(bentuk) <= set("012"), f"{v}: {k}: bentuk bibir"
        o += panjang
    assert o == len(b), f"suara {v}: ukuran tidak pas"

# ── gambar Naya yang hidup di Beranda (tools/naya2d) ──
naya = os.path.join(os.path.dirname(aset), "naya")
su = json.load(open(os.path.join(naya, "susunan.json")))


def ukuran_webp(nama):
    b = open(os.path.join(naya, nama), "rb").read(40)
    assert b[:4] == b"RIFF" and b[8:12] == b"WEBP", nama
    if b[12:16] == b"VP8X":
        return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    assert b[12:16] == b"VP8 ", nama
    return struct.unpack_from("<H", b, 26)[0] & 0x3FFF, struct.unpack_from("<H", b, 28)[0] & 0x3FFF


assert ukuran_webp("badan.webp") == tuple(su["badan"][2:]) and ukuran_webp("wajah.webp") == tuple(su["wajah"])
assert os.path.getsize(os.path.join(naya, "peta.bin")) == su["peta"][0] * su["peta"][1] * 8
assert su["barisMulut"] + su["mulut"][3] * -(-27 // su["kolomMulut"]) == su["wajah"][1]
lukisan = open(os.path.join(naskah.AKAR, "app/src/main/java/com/bugarku/app/peraga/Lukisan.kt"), encoding="utf-8").read()
assert f"UKURAN_X = {su['lebar']}f" in lukisan and f"UKURAN_Y = {su['tinggi']}f" in lukisan
for f in ("latar.webp", "diam.webp", "muka.webp", "naya.vert", "naya.frag"):
    assert os.path.getsize(os.path.join(naya, f)) > 300, f

print("OK: gambar hidup Naya")
print(f"OK: {len(SUARA)} suara, masing-masing {len(perlu)} rekaman")
print(f"OK: {len(gid)} gerakan (animasi 3D lengkap, 3 peraga), {len(sid)} sesi, {len(d['program'])} program, "
      f"{len(d['artikel'])} artikel, {len(d['tips'])} tips")
