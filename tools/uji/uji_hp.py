#!/usr/bin/env python3
"""Uji BugarKu di emulator: buka halaman utama, putar peraga 3D, ubah sesi, jalankan latihan, simpan tangkapan layar.

uji_hp.py folder_hasil baru.apk [lama.apk]: kalau lama.apk diberikan, versi lama dipasang dan diisi data dulu,
lalu ditimpa dengan versi baru (keduanya harus bertanda tangan sama)."""
import io, os, re, subprocess, warnings, sys, time, xml.etree.ElementTree as ET

warnings.simplefilter('ignore')
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
PKG = 'com.bugarku.app'
salah = 0


def adb(*a, raw=False):
    r = subprocess.run(['adb', *a], capture_output=True)
    return r.stdout if raw else r.stdout.decode(errors='replace')


def sh(c): return adb('shell', c)


def cek(apa, ok, info=''):
    global salah
    print(('  ok    ' if ok else '  SALAH ') + apa, '' if ok else str(info)[:1500], flush=True)
    if not ok: salah += 1


def layar_png(): return adb('exec-out', 'screencap', '-p', raw=True)


def foto(nama, tunggu=1.5):
    time.sleep(tunggu)
    open(f'{OUT}/{nama}.png', 'wb').write(layar_png())


def layar():
    for _ in range(5):
        sh('uiautomator dump /data/local/tmp/ui.xml')
        x = adb('exec-out', 'cat', '/data/local/tmp/ui.xml', raw=True)
        try: akar = ET.fromstring(x)
        except ET.ParseError: time.sleep(0.7); continue
        # dialog "Pixel Launcher isn't responding" milik emulator, bukan app ini
        macet = [n for n in akar.iter('node') if (n.get('text') or '') == 'Wait']
        if not macet: return akar
        a = list(map(int, re.findall(r'\d+', macet[0].get('bounds')))); sh('input tap %d %d' % ((a[0] + a[2]) // 2, (a[1] + a[3]) // 2)); time.sleep(1.5)
    return ET.Element('kosong')


def teks(): return [n.get('text') or n.get('content-desc') or '' for n in layar().iter('node')]


def cari(pola, tunggu=15, ke=0):
    akhir = time.time() + tunggu
    while time.time() < akhir:
        ada = []
        for n in layar().iter('node'):
            for t in (n.get('text'), n.get('content-desc')):
                if t and re.search(pola, t):
                    a = list(map(int, re.findall(r'-?\d+', n.get('bounds'))))
                    if a[3] > a[1]: ada.append((t, ((a[0] + a[2]) // 2, (a[1] + a[3]) // 2)))
        if len(ada) > ke: return ada[ke]
        time.sleep(0.7)
    return None


def ketuk(pola, tunggu=15, ke=0):
    c = cari(pola, tunggu, ke)
    if not c:
        cek('ketemu tombol ' + pola, False, [t for t in teks() if t][:50]); return False
    sh('input tap %d %d' % c[1]); time.sleep(0.9); return True


def geser(x1, y1, x2, y2, ms=400): sh(f'input swipe {x1} {y1} {x2} {y2} {ms}'); time.sleep(0.8)


def kembali(): sh('input keyevent BACK'); time.sleep(0.9)


def rekaman():
    """catatan pemutar suara Naya: [(detik, karakter, kunci, lama sebenarnya, lama di daftar)]"""
    r = []
    for m in re.finditer(r'(\d+):(\d+):([\d.]+) .*?SuaraNaya: (\w+): (.+?) \((-?\d+)/(\d+) ms\)', sh('logcat -d -s SuaraNaya')):
        r.append((int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]), m[4], m[5], int(m[6]), int(m[7])))
    return r


def cek_rekaman(apa, harap, r):
    """semua kunci di [harap] terdengar berurutan"""
    k = [x[2] for x in r]; i = 0
    for h in harap:
        while i < len(k) and not re.fullmatch(h, k[i]): i += 1
        if i == len(k): cek(apa + ': ' + h, False, k); return
        i += 1
    cek(apa, True)


def warna(png):
    """banyak warna berbeda di bagian tengah-atas layar (peraga tampil atau kosong)"""
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert('RGB'); w, h = im.size
    im = im.crop((int(w * .1), int(h * .12), int(w * .9), int(h * .42))).resize((120, 80))
    return len({(r // 12, g // 12, b // 12) for r, g, b in im.getdata()}), im


print(sh('getprop ro.build.version.release').strip(), 'android', sh('getprop ro.hardware.egl').strip())
sh('settings put global hide_error_dialogs 1'); sh('wm size 720x1600'); sh('wm density 300'); time.sleep(3)
def isi_versi_lama(apk):
    """Pasang versi lama, isi lewat layarnya sendiri, tambah satu riwayat latihan, dan pastikan versi lama menampilkannya."""
    print('versi lama:', adb('install', '-r', apk).strip(), sh(f'dumpsys package {PKG} | grep versionName').strip())
    sh(f'pm grant {PKG} android.permission.POST_NOTIFICATIONS'); sh(f'am start -W -n {PKG}/.MainActivity')
    cek('versi lama terbuka', cari('Ayo bergerak hari ini', 60) is not None, teks()); foto('00a-lama-beranda', 2)
    ketuk('^Progres$'); ketuk('^Catat$')
    if ketuk('^Lingkar perut', ke=0): sh('input text 96.5')
    ketuk('^Simpan$'); time.sleep(1)
    ketuk('^Beranda$'); ketuk('^Latihan$'); ketuk('^Program$'); ketuk('Kecilkan Perut Buncit'); ketuk('Mulai Program', ke=0); foto('00b-lama-program', 2)
    kembali(); kembali(); foto('00b-lama-sesudah'); sh(f'am force-stop {PKG}'); time.sleep(1)
    print(adb('root').strip()); time.sleep(4); subprocess.run(['adb', 'wait-for-device'])
    f = f'/data/data/{PKG}/shared_prefs/bugarku.xml'; x = sh('cat ' + f)
    r = '[{"w":1764979200000,"t":"%s","j":"Latihan Versi Lama","s":"regang_pagi","d":420,"k":35,"g":6}]' % sh('date +%Y-%m-%d').strip()
    x = x.replace('</map>', '    <string name="riwayat">' + r.replace('"', '&quot;') + '</string>\n</map>')
    open('/tmp/lama.xml', 'w').write(x); adb('push', '/tmp/lama.xml', '/data/local/tmp/lama.xml'); sh(f'cat /data/local/tmp/lama.xml > {f}')
    print('data lama:', re.sub(r'\s+', ' ', sh('cat ' + f))[:1500])
    sh(f'am start -W -n {PKG}/.MainActivity'); cari('Ayo bergerak hari ini', 60); ketuk('^Progres$'); geser(360, 1200, 360, 600)
    cek('versi lama membaca riwayatnya', cari('Latihan Versi Lama') is not None, teks()); foto('00c-lama-progres')


if len(sys.argv) > 3: isi_versi_lama(sys.argv[3])
hasil = adb('install', '-r', sys.argv[2]).strip()
print('versi baru:', hasil, sh(f'dumpsys package {PKG} | grep versionName').strip()); cek('terpasang', 'Success' in hasil, hasil)
sh(f'pm grant {PKG} android.permission.POST_NOTIFICATIONS')
sh('logcat -c')
sh(f'am start -W -n {PKG}/.MainActivity')
W, H = 720, 1600
if len(sys.argv) > 3:
    cek('data lama: program aktif', cari('Program aktif', 60) is not None, teks()); foto('00d-baru-beranda', 4)
    ketuk('^Progres$'); t = teks()
    cek('data lama: lingkar perut', any('96,5' in a for a in t), t); foto('00e-baru-progres')
    geser(360, 1200, 360, 600); cek('data lama: riwayat latihan', cari('Latihan Versi Lama') is not None, teks()); foto('00f-baru-riwayat')
    ketuk('^Beranda$')
cek('beranda terbuka', cari('Ayo bergerak hari ini', 60) is not None, teks())
if cari('Ayo bergerak hari ini', 5) is None: foto('00-gagal'); print('GAGAL'); sys.exit(1)
foto('01-beranda', 4)
cek('kartu sapa', cari('^Hari ini: ') is not None, teks())
# gambar Naya di Beranda harus benar-benar hidup: rambutnya bergerak walaupun layar tidak disentuh
def beda_gambar(a, b, kotak):
    from PIL import Image, ImageChops
    a, b = (Image.open(io.BytesIO(x)).convert('RGB').crop(kotak) for x in (a, b))
    return sum(1 for p in ImageChops.difference(a, b).getdata() if sum(p) > 45)
b1 = layar_png(); time.sleep(1.3); b2 = layar_png(); n = beda_gambar(b1, b2, (40, 300, 680, 740)); cek('gambar Naya di Beranda bergerak', n > 300, n)
print('  mesin gambar:', [l.split(': ', 1)[-1] for l in sh('logcat -d -s Peraga3D').splitlines() if 'Peraga3D' in l])
sh('input tap 560 560')
sh('for i in 1 2 3 4 5 6; do screencap -p /data/local/tmp/b$i.png; done')
for i in range(1, 7): open(f'{OUT}/01b-bicara-{i}.png', 'wb').write(adb('exec-out', 'cat', f'/data/local/tmp/b{i}.png', raw=True))
time.sleep(2); r = rekaman(); print('  suara:', r)
cek('Naya bicara saat diketuk', [x[1:3] for x in r] == [('manis', 'hai aku naya keringatan bareng yuk')], r)
print('  fokus suara:', re.findall(r'pack: (\S+).*?gain: (\S+)', sh('dumpsys audio'))[:4])
geser(360, 1200, 360, 500); foto('02-beranda-bawah')

# ── daftar latihan ──
ketuk('^Latihan$'); cek('tab latihan', cari('Buat latihan sendiri') is not None); foto('03-sesi')
ketuk('^Gerakan$'); foto('04-gerakan')
ketuk('^Push Up$'); foto('05-detail', 5)
n1, a = warna(layar_png()); time.sleep(0.8); n2, b = warna(layar_png())
cek('peraga 3D tergambar', n1 > 40, n1)
beda = sum(1 for p, q in zip(a.getdata(), b.getdata()) if abs(p[0] - q[0]) + abs(p[1] - q[1]) + abs(p[2] - q[2]) > 30)
cek('peraga bergerak', beda > 40, beda)
print('\n'.join(l[31:] for l in sh('logcat -d -s Peraga3D').splitlines() if 'Peraga3D' in l))
geser(500, 400, 200, 400); foto('06-diputar', 2)
ketuk('^Otot$'); foto('07-otot', 2)
ketuk('^Lambat$'); foto('08-lambat', 1)
geser(360, 1300, 360, 800); foto('09-detail-bawah')
geser(360, 1300, 360, 700); foto('10-detail-akhir')
# selesaikan satu gerakan: peraga bersorak, kertas warna-warni
geser(360, 700, 360, 1300); ketuk('^Coba gerakan ini$'); time.sleep(2); sh('input tap 630 1510'); foto('10b-semangat', 9)
sh('input tap 360 1510'); foto('10c-selesai', 1.6); foto('10d-selesai', 1.2); time.sleep(5)
cek('layar selesai', cari('Latihan selesai!') is not None, teks()); geser(360, 1200, 360, 500); ketuk('^Selesai$'); time.sleep(1)
kembali()

# ── peta otot ──
ketuk('^Otot$'); foto('11-peta-perut', 4)
ketuk('^Bokong$'); foto('12-peta-bokong', 3)
ketuk('^Dada$'); foto('13-peta-dada', 3)

# ── sesi: ubah susunan ──
ketuk('^Sesi$'); ketuk('^Full Body Menengah$|^Dada & Bahu Pemula$'); foto('14-sesi')
ketuk('^Ubah$'); foto('15-ubah')
awal = [t for t in teks() if t]
ketuk('^Tambah$', ke=0); ketuk('^Tambah$', ke=0)
geser(360, 1200, 360, 800)
ketuk('^Ganti$', ke=0); cek('halaman pengganti', cari('Pengganti untuk') is not None); foto('16-pengganti')
geser(360, 1300, 360, 900); foto('17-pengganti-bawah')
ketuk('Pilih Tinju di Tempat'); foto('18-sesudah-ganti')
ketuk('Selesai mengubah'); foto('19-sesi-baru')
c = cari('^Mulai$'); cek('tombol mulai', c is not None)
geser(360, 1000, 360, 600)
ketuk('tiap sisi|^x\\d+|^00:', ke=0); foto('20-detail-dalam-sesi', 4)
ketuk('Gerakan berikutnya'); foto('21-berikutnya', 3)
kembali()

# ── latihan ──
n0 = len(rekaman())
ketuk('^Mulai$'); foto('22-bersiap', 3)
foto('23-kerja', 9)       # persiapan 10 detik berjalan sampai habis
foto('24-kerja-2', 9)
sh('input tap 630 1510'); foto('25-istirahat', 3); foto('25b-istirahat-2', 5)
time.sleep(14); r = rekaman()[n0:]
print('  suara latihan:', [(round(b[0] - a[0], 2), *a[2:]) for a, b in zip(r, r[1:])])
cek_rekaman('suara persiapan, mulai, dan penyemangat', ['siapsiap ya kita mulai dengan .*', r'\d+ (kali|detik)( tiap sisi)?', 'tiga', 'dua', 'satu', '(oke mulai|ayo mulai|yuk kita mulai|.*sisi kanan.*)', '.{12,}'], r)
cek_rekaman('suara istirahat', ['istirahat dulu 20 detik', 'habis ini .* ya', r'\d+ (kali|detik)( tiap sisi)?', '.{12,}', 'tiga', 'dua', 'satu', '(oke mulai|ayo mulai|yuk kita mulai|.*sisi kanan.*)'], r)
kembali(); ketuk('^Keluar$'); kembali()

# ── latihan sendiri ──
ketuk('Buat latihan sendiri'); foto('26-latihanku')
ketuk('^Tambah gerakan$'); ketuk('Pilih Push Up$'); ketuk('Pilih Push Up Dinding'); foto('27-tambah')
ketuk('Selesai · 2'); foto('28-latihanku-isi')
kembali()

# ── pengaturan ──
# tujuh karakter suara Naya + suara HP: mengetuknya langsung memutar contoh
ketuk('^Atur$')
for _ in range(12):
    if cari('^Suara HP$', 1): break
    geser(360, 1200, 360, 700)
foto('28b-atur-suara'); n0 = len(rekaman())
contoh = {'Serak basah': 'serak', 'Lembut': 'lembut', 'Bisikan': 'bisik', 'Ceria': 'ceria', 'Pelatih': 'pelatih', 'Serak dalam': 'dalam', 'Manja lembut': 'manis'}
for nama in contoh: ketuk('^' + nama + '$'); time.sleep(3.2)
r = rekaman()[n0:]; print('  suara contoh:', r)
cek('tujuh contoh suara diputar', [x[1] for x in r] == list(contoh.values()), r)
ketuk('^Suara HP$'); foto('28c-atur-suara-hp', 1); cek('keterangan suara HP', cari('Kalau tidak terdengar') is not None, teks())
ketuk('^Serak dalam$'); foto('28d-atur-serak', 1)
for _ in range(12): geser(360, 300, 360, 1300, 150)
geser(360, 1200, 360, 700); foto('29-atur')
foto('29b-atur-peraga'); p = cari('^Pria$', ke=1)
if p: sh('input tap %d %d' % p[1]); time.sleep(1)
foto('30-atur-pria')
ketuk('^Latihan$'); ketuk('^Gerakan$'); ketuk('^Push Up Kursi'); foto('31-pria', 5)
kembali()
sh('cmd uimode night yes')
ketuk('^Atur$')
for _ in range(8): geser(360, 1300, 360, 300, 200)
foto('32-atur-bawah')
ketuk('^Gelap$'); ketuk('^Latihan$'); ketuk('^Otot$'); foto('33-gelap-otot', 4)
ketuk('^Gerakan$'); foto('34-gelap-daftar', 2)
ketuk('^Beranda$'); foto('34b-gelap-beranda', 4); ketuk('^Atur$')
for _ in range(8): geser(360, 300, 360, 1300, 200)
cari('^Naya$'); geser(360, 1000, 360, 700); ketuk('^Naya$'); foto('34c-pilih-naya', 1)
ketuk('^Atur$')
for _ in range(8): geser(360, 1300, 360, 300, 200)
ketuk('Tentang BugarKu'); foto('35-tentang')
kembali(); ketuk('^Latihan$'); ketuk('^Gerakan$'); ketuk('^Push Up$'); foto('36-gelap-detail', 4)
kembali(); ketuk('^Beranda$'); foto('36b-gelap-beranda-naya', 4); ketuk('^Latihan$')

# ── gerakan dua sisi: peraga harus berganti sisi di tengah waktu ──
sh(f'am start -n {PKG}/.MainActivity --es buka regang_pagi'); time.sleep(2); foto('37-sesi-regang')
ketuk('^Mulai$')
# selama hitungan berjalan layar tidak pernah "diam", jadi pakai koordinat dan jeda waktu saja
time.sleep(1.5); sh('input tap 630 1510')          # lewati persiapan -> leher
time.sleep(1.5); sh('input tap 630 1510')          # lewati leher -> istirahat
time.sleep(1.5); sh('input tap 160 1021')          # lewati istirahat -> bahu (15 detik tiap sisi)
foto('38-bahu-kanan', 4)
foto('39-bahu-kanan-2', 2)
foto('40-bahu-kiri', 12)
# memutar HP tidak boleh menghentikan latihan
sh('wm size 1600x720'); foto('41-latihan-mendatar', 3)
sh('input tap 1475 575'); foto('42-istirahat-mendatar', 2)
sh('wm size 720x1600'); foto('43-tegak-lagi', 3)
kembali(); cek('latihan masih berjalan setelah HP diputar', cari('Akhiri latihan', 40) is not None, teks()); ketuk('^Keluar$')
ketuk('^Peregangan Bahu Silang$'); sh('wm size 1600x720'); foto('44-detail-mendatar', 5); sh('wm size 720x1600'); time.sleep(3)
cek('halaman detail tetap terbuka setelah HP diputar', cari('Peregangan Bahu Silang') is not None and cari('Ganti gerakan') is not None, teks())

# ── suara: tiap rekaman lamanya sesuai daftar, tidak ada yang gagal dibuka ──
r = rekaman(); print(f'  {len(r)} rekaman diputar, karakter terakhir {r[-1][1] if r else "-"}')
cek('lama rekaman sesuai', len(r) > 25 and all(abs(a - b) < 150 for *_, a, b in r), [x for x in r if abs(x[3] - x[4]) >= 150][:10])
cek('pilihan suara terpakai saat latihan', r[-1][1] == 'dalam', r[-3:])
cek('tidak ada rekaman yang gagal', 'gagal' not in sh('logcat -d -s SuaraNaya:W'), sh('logcat -d -s SuaraNaya:W')[-1500:])

log = sh('logcat -d')
open(f'{OUT}/logcat.txt', 'w').write('\n'.join(l for l in log.splitlines() if re.search(r'Peraga3D|SuaraNaya|AndroidRuntime|bugarku|OpenGL|EGL|FATAL|ANR', l))[-60000:])
mati = sh('logcat -d -b crash')
cek('tidak ada crash', PKG not in mati, mati[-3000:])
cek('mesin 3D tanpa galat', not re.search(r' [EW] Peraga3D', log), [l for l in log.splitlines() if 'Peraga3D' in l][:12])
print(sh(f'dumpsys meminfo {PKG} | grep -E "TOTAL|Graphics|Native Heap|Java Heap"'))
print('GAGAL' if salah else 'SEMUA LULUS'); sys.exit(1 if salah else 0)
