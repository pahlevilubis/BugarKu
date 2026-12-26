# Suara Naya

Semua yang diucapkan Naya direkam lebih dulu, lalu dikemas ke `app/src/main/assets/suara`. Aplikasinya hanya memutar rekaman,
jadi tidak perlu internet dan tidak bergantung pada mesin suara HP.

| Berkas | Isi |
| --- | --- |
| `naskah.py` | daftar semua kalimat: aba-aba, jumlah, ajakan untuk tiap gerakan (`assets/bugarku.json`), kata penyemangat (`Penyemangat.kt`), dan arah penekanannya |
| `gaya.py` | tujuh karakter: lembut, bisik, serak, dalam, manis, ceria, pelatih |
| `mesin.py` | pembuat suara; intonasi dan warna suara bisa diatur terpisah |
| `olah.py` | polesan: embusan napas, bisikan, rasa dekat ke mikrofon, kekerasan |
| `rekam.py` | merekam beberapa kali, memilih yang paling hidup, mendengarkan ulang dengan pengenal suara, mengulang yang salah ucap |
| `poles.py` | mengulang polesan akhir dari rekaman mentah, tanpa merekam lagi (setelah mengubah `olah` di `gaya.py`) |
| `kemas.py` | menyambung rekaman jadi satu berkas per karakter, ditambah pola gerak bibir |

## Supaya terdengar seperti orang

- Kalimat utuh lebih baik daripada potongan kata yang disambung. Karena itu nama gerakan direkam di dalam kalimat ("Habis ini, push up, ya.").
- Kata yang ditekan ditulis dengan huruf besar di `ARAH` (`naskah.py`). Kata yang tampil di aplikasi tidak berubah.
- Gaya yang ekspresif dipinjam di awal pembentukan suara (`intonasi`), warna suaranya dari `warna`.
- Polesan harus tipis. Geseran nada dan napas tambahan yang tebal membuat suaranya seperti robot.
- Jangan memperlambat semuanya lewat `laju`; lebih baik beri jeda dengan titik atau koma.
- Tanda `<breath>` dan `<laugh>` dari Supertonic tidak dipakai: kadang dibaca sebagai kata.

## Menambah atau mengubah kalimat

1. Ubah kalimatnya di `Penyemangat.kt`, atau tambah gerakan di data. `cek_data.py` memberi tahu kalimat mana yang belum direkam.
2. Unduh dua model ini ke satu map `MODEL` (dari rilis GitHub `k2-fsa/sherpa-onnx`) dan buka arsipnya:
   - `tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2` (pembuat suara)
   - `asr-models/sherpa-onnx-whisper-small.tar.bz2` (pengenal suara, untuk memeriksa ucapan)
3. `pip install onnxruntime sherpa-onnx soundfile librosa jiwer pyworld praat-parselmouth pedalboard pyloudnorm speechmos`, dan pasang `ffmpeg`.
4. `python3 rekam.py MODEL KERJA lembut serak manis ceria pelatih` (bisik dan dalam ikut dibuat), lalu `python3 kemas.py KERJA`.

## Lisensi

Suaranya dibuat dengan Supertonic 3 (© 2026 Supertone Inc., OpenRAIL-M). Lisensinya tidak mengklaim hak atas suara yang dihasilkan, tetapi
meminta agar suara buatan mesin disebutkan sebagai buatan mesin. Keterangan itu ada di menu Atur dan halaman Tentang. Modelnya sendiri tidak ikut
di dalam aplikasi.
