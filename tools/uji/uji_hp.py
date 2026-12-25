#!/usr/bin/env python3
"""Uji BugarKu di emulator: buka halaman utama, putar peraga 3D, ubah sesi, jalankan latihan, simpan tangkapan layar."""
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


def warna(png):
    """banyak warna berbeda di bagian tengah-atas layar (peraga tampil atau kosong)"""
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert('RGB'); w, h = im.size
    im = im.crop((int(w * .1), int(h * .12), int(w * .9), int(h * .42))).resize((120, 80))
    return len({(r // 12, g // 12, b // 12) for r, g, b in im.getdata()}), im


print(sh('getprop ro.build.version.release').strip(), 'android', sh('getprop ro.hardware.egl').strip())
sh('settings put global hide_error_dialogs 1'); sh('wm size 720x1600'); sh('wm density 300'); time.sleep(3)
print(adb('install', '-r', sys.argv[2]).strip())
sh(f'pm grant {PKG} android.permission.POST_NOTIFICATIONS')
sh('logcat -c')
sh(f'am start -W -n {PKG}/.MainActivity')
W, H = 720, 1600
cek('beranda terbuka', cari('Ayo bergerak hari ini', 60) is not None, teks())
if salah: foto('00-gagal'); print('GAGAL'); sys.exit(1)
foto('01-beranda', 3)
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
ketuk('^Mulai$'); foto('22-bersiap', 3)
sh('input tap 630 1510'); foto('23-kerja', 3)       # lewati persiapan
foto('24-kerja-2', 1)
sh('input tap 630 1510'); foto('25-istirahat', 3)
kembali(); ketuk('^Keluar$'); kembali()

# ── latihan sendiri ──
ketuk('Buat latihan sendiri'); foto('26-latihanku')
ketuk('^Tambah gerakan$'); ketuk('Pilih Push Up$'); ketuk('Pilih Push Up Dinding'); foto('27-tambah')
ketuk('Selesai · 2'); foto('28-latihanku-isi')
kembali()

# ── pengaturan ──
ketuk('^Atur$'); geser(360, 1200, 360, 700); foto('29-atur')
p = cari('^Pria$', ke=1)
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
ketuk('^Atur$')
for _ in range(8): geser(360, 1300, 360, 300, 200)
ketuk('Tentang BugarKu'); foto('35-tentang')
kembali(); ketuk('^Latihan$'); ketuk('^Gerakan$'); ketuk('^Push Up$'); foto('36-gelap-detail', 4)
kembali()

# ── gerakan dua sisi: peraga harus berganti sisi di tengah waktu ──
sh(f'am start -n {PKG}/.MainActivity --es buka regang_pagi'); time.sleep(2); foto('37-sesi-regang')
ketuk('^Mulai$')
# selama hitungan berjalan layar tidak pernah "diam", jadi pakai koordinat dan jeda waktu saja
time.sleep(1.5); sh('input tap 630 1510')          # lewati persiapan -> leher
time.sleep(1.5); sh('input tap 630 1510')          # lewati leher -> istirahat
time.sleep(1.5); sh('input tap 480 835')           # lewati istirahat -> bahu (15 detik tiap sisi)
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

log = sh('logcat -d')
open(f'{OUT}/logcat.txt', 'w').write('\n'.join(l for l in log.splitlines() if re.search(r'Peraga3D|AndroidRuntime|bugarku|OpenGL|EGL|FATAL|ANR', l))[-60000:])
mati = sh('logcat -d -b crash')
cek('tidak ada crash', PKG not in mati, mati[-3000:])
cek('mesin 3D tanpa galat', not re.search(r' [EW] Peraga3D', log), [l for l in log.splitlines() if 'Peraga3D' in l][:12])
print(sh(f'dumpsys meminfo {PKG} | grep -E "TOTAL|Graphics|Native Heap|Java Heap"'))
print('GAGAL' if salah else 'SEMUA LULUS'); sys.exit(1 if salah else 0)
