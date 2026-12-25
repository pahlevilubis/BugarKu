# BugarKu

Aplikasi Android latihan di rumah **tanpa alat**, by Pahlevi Lubis.

- **47 gerakan dengan orang 3D** (wanita atau pria) yang bisa diputar dengan jari, diperbesar, dan diperlambat.
- **Mode otot**: otot utama menyala merah, otot pendukung kuning. Ada juga **peta otot**: pilih otot, muncul gerakan yang melatihnya.
- **14 sesi latihan siap pakai** dengan level Pemula / Menengah / Lanjut. Jumlah, urutan, dan gerakannya bisa diubah, atau **buat latihan sendiri**.
- **Program 28 hari**: *Kecilkan Perut Buncit*, *Mulai dari Nol*, *Badan Atas & Lengan*.
- **Mode latihan** dengan hitung mundur, istirahat otomatis, suara pemandu bahasa Indonesia, bip, dan getar.
- **Pengingat**: jadwal olahraga (hari & jam), gerak/peregangan saat kerja, dan minum air.
- **Panduan**: cara mengecilkan perut buncit, mitos, Isi Piringku & batas gula-garam-lemak, anjuran WHO, keamanan.
- **Progres**: riwayat latihan, target 150 menit/minggu, catatan berat & lingkar perut dengan grafik, IMT.
- Semua data tersimpan di HP saja. Tidak perlu internet (kecuali tombol "Lihat contoh video" yang membuka YouTube).

## Pasang APK

Buka tab **Releases** di repo ini → build terbaru → unduh `BugarKu.apk` dari HP → pasang
(izinkan "pasang dari sumber tidak dikenal" bila diminta). Update cukup dipasang menimpa versi lama.

## Untuk pengembang

- Kode app: Kotlin + Jetpack Compose (`app/`). APK dibangun otomatis oleh GitHub Actions setiap push ke `main`.
- Teks gerakan, sesi, program, dan artikel ada di `tools/`:
  ```
  python3 tools/buat_data.py        # tulis app/src/main/assets/bugarku.json
  python3 tools/cek_data.py         # cek data, animasi 3D, dan gambar kecilnya
  ```
- Peraga 3D: mesin gambar OpenGL ES 3.0 di `app/src/main/java/com/bugarku/app/peraga/`, alat pembuat gerakan di
  [`tools/peraga3d/`](tools/peraga3d/README.md).
- Uji di emulator: push ke cabang `peraga3d` (atau jalankan workflow *Uji di HP tiruan*); tangkapan layarnya masuk ke cabang `hasil-uji`.

## Lisensi pihak ketiga

Model orang 3D berasal dari [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox),
Copyright (c) 2020 Microsoft, lisensi MIT. Teks lengkapnya di `tools/peraga3d/LISENSI-ROCKETBOX.txt` dan di menu Tentang.
