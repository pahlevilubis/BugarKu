# Peraga 3D BugarKu

Alat pembuat orang 3D dan 47 gerakannya. Hasilnya disalin ke `app/src/main/assets/peraga/`.

## Asal model

Dua avatar dari [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox) (lisensi MIT, lihat `LISENSI-ROCKETBOX.txt`):
`Sports_Female_02` dan `Sports_Male_04`. Warna baju, celana, dan sepatu diubah di `olah_tekstur.py`.
Gerakan, benda (matras, kursi, bangku, dinding, botol), peta otot, dan penggambarnya dibuat sendiri untuk BugarKu.

## Urutan kerja

| Langkah | Perintah | Hasil |
|---|---|---|
| Ambil mesh & tulang dari FBX (butuh `pip install bpy`) | `ROCKETBOX=folder python3 ekstrak.py` | `f_mentah.npz`, `m_mentah.npz` |
| Rapikan mesh, tambah tulang puntir & kuncir | `python3 olah_mesh.py && python3 otot.py` | `f.npz`, `m.npz` |
| Warnai tekstur | `ROCKETBOX=folder python3 olah_tekstur.py` | `web/tex/*.webp` |
| Peta otot | `python3 masker.py` | `web/tex/*_o.webp` |
| Kemas model & benda | `python3 kemas_model.py && python3 benda.py` | `web/*.bin` |
| **Hitung semua gerakan** | `python3 gerak3d.py semua` | `web/gerak_*.bin` |
| Gambar kecil untuk daftar | `python3 mini.py` | `web/mini/*.webp` |
| Salin ke app | `python3 salin.py` | `app/src/main/assets/peraga/` |

Mengubah satu gerakan cukup dari langkah yang ditebalkan (`f.npz` dan `m.npz` sudah ada di sini).

## Memeriksa hasil

`python3 rapat.py w keluar.jpg 4 470 360 squat:0,.25,.5,.75 push_up:.5` menggambar gerakan pada beberapa saat
(w = wanita, p = pria). Butuh `pip install playwright pillow` dan Chromium. Penggambar web (`web/peraga.js`)
memakai shader yang sama dengan app.

## Koordinat

+X depan, +Y kiri badan, +Z atas, satuan sentimeter, lantai di z = 0.
