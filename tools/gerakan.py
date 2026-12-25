"""
Isi 47 gerakan: teks, jumlah, dan otot yang bekerja. Animasinya ada di tools/peraga3d/gerak3d.py (id harus sama).

tipe      : "rep" (repetisi) atau "detik"
n         : jumlah dasar (disesuaikan dengan level di app)
sisi      : dikerjakan bergantian kanan-kiri
gantian   : animasinya sudah memperlihatkan kedua sisi (paruh pertama kanan, paruh kedua kiri)
met       : perkiraan intensitas untuk menghitung kalori
utama     : otot utama (sorot merah), pendukung : otot pendukung (sorot kuning); nama lihat OTOT
"""

KATEGORI = [
    ("atas", "Dada & Bahu"),
    ("lengan", "Lengan"),
    ("punggung", "Punggung"),
    ("perut", "Perut"),
    ("kaki", "Kaki & Bokong"),
    ("kardio", "Kardio"),
    ("regang", "Peregangan"),
]

OTOT = ["dada", "bahu", "bisep", "trisep", "lengan_bawah", "perut", "oblik", "punggung_atas", "punggung_bawah",
        "bokong", "paha_depan", "paha_belakang", "betis", "leher", "paha_dalam"]

G = []


def gerakan(**k):
    G.append(k)


# ───────────────────────── DADA & BAHU ─────────────────────────

gerakan(
    id="push_up", nama="Push Up", kat="atas",
    otot="Dada, bahu, lengan belakang (trisep), perut",
    utama=["dada", "trisep"], pendukung=["bahu", "perut"],
    level=2, tipe="rep", n=10, met=8.0,
    langkah=[
        "Posisi plank tinggi: telapak tangan di lantai sedikit lebih lebar dari bahu, kaki lurus ke belakang bertumpu pada ujung jari kaki.",
        "Kencangkan perut dan bokong supaya badan lurus dari kepala sampai tumit.",
        "Tekuk siku perlahan, turunkan dada sampai hampir menyentuh lantai. Siku mengarah serong ke belakang, bukan melebar ke samping.",
        "Dorong lantai kuat-kuat sampai lengan lurus kembali.",
    ],
    tips=[
        "Tarik napas saat turun, buang napas saat mendorong naik.",
        "Lebih baik 5 kali dengan bentuk benar daripada 15 kali asal-asalan.",
    ],
    salah=[
        "Pinggul turun (melengkung) atau terlalu tinggi.",
        "Kepala menunduk/mendongak; pandangan ke lantai sedikit di depan tangan.",
    ],
    mudah="Push up lutut atau push up dinding.",
)

gerakan(
    id="push_up_lutut", nama="Push Up Lutut", kat="atas",
    otot="Dada, bahu, trisep",
    utama=["dada", "trisep"], pendukung=["bahu", "perut"],
    level=1, tipe="rep", n=12, met=5.0,
    langkah=[
        "Mulai dari posisi merangkak, lalu jalankan tangan ke depan sampai badan lurus dari kepala sampai lutut.",
        "Silangkan atau angkat sedikit telapak kaki, tangan sedikit lebih lebar dari bahu.",
        "Turunkan dada perlahan dengan menekuk siku, lalu dorong kembali ke atas.",
    ],
    tips=[
        "Pakai alas (matras/handuk terlipat) di bawah lutut supaya tidak sakit.",
        "Kalau sudah bisa 3 set × 15, coba push up biasa.",
    ],
    salah=["Bokong menungging ke atas — badan harus tetap lurus dari kepala ke lutut."],
    mudah="Push up dinding.",
)

gerakan(
    id="push_up_dinding", nama="Push Up Dinding", kat="atas",
    otot="Dada, bahu, trisep",
    utama=["dada"], pendukung=["trisep", "bahu"],
    level=1, tipe="rep", n=15, met=3.8, ringan=True,
    langkah=[
        "Berdiri menghadap dinding sejauh kira-kira satu lengan.",
        "Letakkan telapak tangan di dinding setinggi bahu, sedikit lebih lebar dari bahu.",
        "Tekuk siku dan condongkan badan ke dinding sampai dada mendekat, badan tetap lurus.",
        "Dorong dinding sampai lengan lurus kembali.",
    ],
    tips=[
        "Makin jauh kaki dari dinding, makin berat latihannya.",
        "Cocok untuk pemula, berat badan berlebih, atau yang lututnya sakit.",
    ],
    salah=["Pinggul maju duluan — dorong dengan dada, bukan pinggul."],
    mudah="Berdiri lebih dekat ke dinding.",
)

gerakan(
    id="incline_push_up", nama="Push Up Kursi (Incline)", kat="atas",
    otot="Dada bagian bawah, bahu, trisep",
    utama=["dada", "trisep"], pendukung=["bahu", "perut"],
    level=1, tipe="rep", n=12, met=4.5,
    langkah=[
        "Letakkan tangan di tepi bangku atau kursi yang kokoh, meja, atau anak tangga. Pastikan tidak bisa bergeser (sandarkan ke dinding).",
        "Langkahkan kaki ke belakang sampai badan lurus.",
        "Turunkan dada ke tepi bangku dengan menekuk siku, lalu dorong kembali.",
    ],
    tips=[
        "Ini jembatan dari push up dinding ke push up lantai.",
        "Makin rendah tumpuan tangan, makin berat.",
    ],
    salah=["Memakai kursi beroda atau yang mudah tergelincir."],
    mudah="Push up dinding.",
)

gerakan(
    id="pike_push_up", nama="Pike Push Up", kat="atas",
    otot="Bahu, trisep, dada atas",
    utama=["bahu", "trisep"], pendukung=["dada", "punggung_atas"],
    level=3, tipe="rep", n=8, met=8.0,
    langkah=[
        "Mulai dari posisi push up, lalu angkat pinggul tinggi-tinggi sampai badan membentuk huruf V terbalik.",
        "Tekuk siku dan turunkan kepala ke arah lantai di antara kedua tangan.",
        "Dorong kembali sampai lengan lurus. Pinggul tetap tinggi.",
    ],
    tips=["Makin dekat kaki ke tangan, makin berat untuk bahu."],
    salah=[
        "Siku melebar terlalu jauh ke samping.",
        "Menjatuhkan kepala dengan cepat — turun perlahan.",
    ],
    mudah="Tahan posisi V terbalik saja tanpa menekuk siku, atau ganti dengan push up lutut.",
)

gerakan(
    id="putar_lengan", nama="Putar Lengan", kat="atas",
    otot="Bahu, lengan atas",
    utama=["bahu"], pendukung=["punggung_atas"],
    level=1, tipe="detik", n=30, met=3.0, ringan=True,
    langkah=[
        "Berdiri tegak, kaki selebar bahu, lengan lurus.",
        "Putar kedua lengan membentuk lingkaran besar ke depan dengan tenang.",
        "Setelah setengah waktu, ganti putaran ke arah belakang. Peraga memperlihatkan keduanya bergantian.",
    ],
    tips=[
        "Bagus sebagai pemanasan sebelum latihan badan atas.",
        "Bahu tetap rileks, jangan diangkat ke telinga.",
    ],
    salah=["Memutar terlalu cepat sampai badan ikut bergoyang."],
    mudah="Buat lingkaran lebih kecil.",
)

# ───────────────────────── LENGAN ─────────────────────────

gerakan(
    id="dips_kursi", nama="Dips Kursi", kat="lengan",
    otot="Lengan belakang (trisep), bahu, dada",
    utama=["trisep"], pendukung=["bahu", "dada"],
    level=2, tipe="rep", n=10, met=5.0,
    langkah=[
        "Duduk di tepi kursi yang kokoh (sandarkan ke dinding). Pegang tepi kursi di samping pinggul, jari menghadap ke depan.",
        "Geser pinggul ke depan sampai lepas dari kursi, lutut ditekuk, telapak kaki rata di lantai.",
        "Tekuk siku ke belakang dan turunkan pinggul sampai lengan atas hampir sejajar lantai.",
        "Dorong dengan telapak tangan sampai lengan lurus kembali.",
    ],
    tips=[
        "Punggung tetap dekat dengan kursi.",
        "Kaki diluruskan = lebih berat; kaki makin dekat = lebih ringan.",
    ],
    salah=[
        "Turun terlalu dalam sampai bahu terasa nyeri.",
        "Siku membuka ke samping.",
    ],
    mudah="Turun setengah saja, atau tekuk lutut lebih banyak.",
)

gerakan(
    id="push_up_diamond", nama="Push Up Diamond", kat="lengan",
    otot="Trisep, dada tengah, bahu",
    utama=["trisep", "dada"], pendukung=["bahu", "perut"],
    level=3, tipe="rep", n=8, met=8.0,
    langkah=[
        "Posisi push up, tetapi kedua tangan berdekatan di bawah dada sampai ibu jari dan telunjuk membentuk segitiga/berlian.",
        "Badan lurus, perut kencang.",
        "Turunkan dada ke arah tangan dengan siku tetap dekat badan, lalu dorong kembali.",
    ],
    tips=["Gerakan ini berat — kalau belum kuat, lakukan dengan bertumpu pada lutut."],
    salah=["Siku melebar ke samping; harus menyusuri sisi badan."],
    mudah="Push up diamond dengan lutut di lantai.",
)

gerakan(
    id="plank_naik_turun", nama="Plank Naik Turun", kat="lengan",
    otot="Trisep, bahu, perut",
    utama=["trisep", "perut"], pendukung=["bahu", "dada", "oblik"],
    level=2, tipe="rep", n=10, met=6.0,
    langkah=[
        "Mulai dari plank siku: lengan bawah di lantai, siku di bawah bahu, badan lurus.",
        "Letakkan satu telapak tangan di lantai lalu dorong sampai lengan lurus, susul tangan lainnya hingga posisi plank tinggi.",
        "Turun kembali ke siku satu per satu. Hitung 1 kali setiap naik-turun.",
        "Gantian tangan yang memulai.",
    ],
    tips=["Buka kaki sedikit lebih lebar supaya pinggul tidak bergoyang."],
    salah=["Pinggul berayun kiri-kanan."],
    mudah="Lakukan dengan lutut di lantai.",
)

gerakan(
    id="curl_botol", nama="Curl Botol Air", kat="lengan",
    otot="Lengan depan (bisep), lengan bawah",
    utama=["bisep"], pendukung=["lengan_bawah"],
    level=1, tipe="rep", n=15, met=3.5, ringan=True,
    langkah=[
        "Berdiri tegak, pegang botol air (misalnya 1,5 liter) di masing-masing tangan, telapak menghadap ke depan.",
        "Siku menempel di samping badan. Tekuk siku dan angkat botol ke arah bahu.",
        "Turunkan perlahan sampai lengan hampir lurus.",
    ],
    tips=[
        "Turunkan lebih lambat daripada saat mengangkat — ototnya bekerja lebih keras.",
        "Bisa juga pakai tas berisi buku.",
    ],
    salah=["Badan mengayun ke belakang untuk membantu mengangkat."],
    mudah="Pakai botol yang lebih kecil.",
)

gerakan(
    id="tinju", nama="Tinju di Tempat", kat="lengan",
    otot="Bahu, lengan, perut samping; juga kardio",
    utama=["bahu"], pendukung=["oblik", "trisep", "dada"],
    level=1, tipe="detik", n=30, met=6.0, ringan=True,
    langkah=[
        "Berdiri dengan satu kaki sedikit di depan, lutut agak ditekuk, kepalan tangan di depan dagu.",
        "Pukul lurus ke depan bergantian kiri-kanan, putar sedikit pinggang setiap pukulan.",
        "Tarik tangan kembali ke depan dagu setelah setiap pukulan.",
    ],
    tips=[
        "Jangan mengunci siku saat lengan lurus.",
        "Tambah kecepatan untuk kardio, perlambat untuk pemanasan.",
    ],
    salah=["Bahu tegang terangkat ke telinga."],
    mudah="Pukul pelan sambil tetap bernapas teratur.",
)

# ───────────────────────── PUNGGUNG ─────────────────────────

gerakan(
    id="superman", nama="Superman", kat="punggung",
    otot="Punggung bawah, bokong, bahu",
    utama=["punggung_bawah", "bokong"], pendukung=["punggung_atas", "bahu", "paha_belakang"],
    level=1, tipe="rep", n=12, met=3.5, ringan=True,
    langkah=[
        "Tengkurap di matras, lengan lurus ke depan di atas kepala.",
        "Kencangkan bokong, lalu angkat lengan, dada, dan kaki sedikit dari lantai bersamaan.",
        "Tahan 2 detik, pandangan tetap ke lantai, lalu turunkan perlahan.",
    ],
    tips=[
        "Angkat secukupnya saja — tidak perlu tinggi.",
        "Bagus untuk yang sering duduk lama.",
    ],
    salah=["Mendongakkan kepala terlalu tinggi sehingga leher tegang."],
    mudah="Angkat lengan saja, lalu kaki saja, bergantian.",
)

gerakan(
    id="bird_dog", nama="Bird Dog", kat="punggung",
    otot="Punggung bawah, perut, bokong, bahu",
    utama=["punggung_bawah", "perut"], pendukung=["bokong", "bahu"],
    level=1, tipe="rep", n=10, met=3.0, sisi=True, gantian=True, ringan=True,
    langkah=[
        "Posisi merangkak: tangan di bawah bahu, lutut di bawah pinggul, punggung datar.",
        "Luruskan tangan kanan ke depan dan kaki kiri ke belakang bersamaan sampai sejajar lantai.",
        "Tahan 2 detik tanpa memutar pinggul, lalu kembali. Ganti tangan kiri dan kaki kanan.",
    ],
    tips=[
        "Bayangkan ada gelas air di punggung — jangan sampai tumpah.",
        "Sangat aman untuk punggung yang sering pegal.",
    ],
    salah=["Mengangkat kaki terlalu tinggi sampai punggung melengkung."],
    mudah="Angkat tangan saja atau kaki saja.",
)

gerakan(
    id="good_morning", nama="Good Morning", kat="punggung",
    otot="Punggung bawah, paha belakang, bokong",
    utama=["punggung_bawah", "paha_belakang"], pendukung=["bokong"],
    level=1, tipe="rep", n=12, met=3.5, ringan=True,
    langkah=[
        "Berdiri, kaki selebar pinggul, tangan di belakang kepala (atau disilangkan di dada).",
        "Lutut sedikit ditekuk. Dorong pinggul ke belakang dan bungkukkan badan dengan punggung tetap lurus.",
        "Turun sampai badan hampir sejajar lantai atau sampai paha belakang terasa tertarik.",
        "Kencangkan bokong dan kembali berdiri tegak.",
    ],
    tips=["Gerak dari engsel pinggul, bukan dengan membungkukkan punggung."],
    salah=["Punggung membulat seperti kucing."],
    mudah="Bungkuk setengah saja.",
)

# ───────────────────────── PERUT ─────────────────────────

gerakan(
    id="crunch", nama="Crunch", kat="perut",
    otot="Perut depan",
    utama=["perut"], pendukung=["oblik"],
    level=1, tipe="rep", n=15, met=3.8,
    langkah=[
        "Berbaring telentang, lutut ditekuk, telapak kaki rata di lantai.",
        "Letakkan tangan di samping kepala atau lurus menunjuk lutut.",
        "Buang napas, kencangkan perut, dan angkat bahu dari lantai (punggung bawah tetap menempel).",
        "Tahan sebentar, lalu turun perlahan.",
    ],
    tips=[
        "Gerakannya kecil saja — yang penting perut terasa mengencang.",
        "Ada ruang sekepalan tangan antara dagu dan dada.",
    ],
    salah=[
        "Menarik leher/kepala dengan tangan.",
        "Naik terlalu tinggi sampai jadi sit-up dengan sentakan.",
    ],
    mudah="Tangan lurus ke arah lutut dan naik sedikit saja.",
)

gerakan(
    id="plank", nama="Plank", kat="perut",
    otot="Seluruh otot perut, punggung, bahu",
    utama=["perut"], pendukung=["oblik", "punggung_bawah", "bahu", "bokong"],
    level=1, tipe="detik", n=30, met=3.8,
    langkah=[
        "Tumpukan lengan bawah di lantai, siku tepat di bawah bahu.",
        "Luruskan kaki ke belakang, bertumpu pada ujung jari kaki.",
        "Kencangkan perut dan bokong sehingga badan lurus seperti papan. Tahan.",
    ],
    tips=[
        "Bernapas biasa — jangan menahan napas.",
        "Kalau gemetar, itu wajar; berhenti kalau bentuk badan sudah rusak.",
    ],
    salah=[
        "Pinggul turun ke lantai.",
        "Bokong terlalu tinggi.",
    ],
    mudah="Plank dengan lutut di lantai.",
)

gerakan(
    id="mountain_climber", nama="Mountain Climber", kat="perut",
    otot="Perut, bahu, kaki; juga kardio",
    utama=["perut"], pendukung=["bahu", "paha_depan", "oblik"],
    level=2, tipe="detik", n=30, met=8.0,
    langkah=[
        "Posisi plank tinggi: tangan di bawah bahu, badan lurus.",
        "Tarik satu lutut ke arah dada, lalu kembalikan sambil menarik lutut lainnya.",
        "Lakukan bergantian dengan cepat seperti berlari di tempat.",
    ],
    tips=[
        "Bahu tetap di atas tangan.",
        "Pemula: lakukan perlahan, satu kaki bergantian.",
    ],
    salah=["Pinggul naik-turun terlalu banyak."],
    mudah="Lakukan lambat dengan tangan di kursi.",
)

gerakan(
    id="leg_raise", nama="Angkat Kaki (Leg Raise)", kat="perut",
    otot="Perut bagian bawah",
    utama=["perut"], pendukung=["paha_depan"],
    level=2, tipe="rep", n=12, met=3.8,
    langkah=[
        "Berbaring telentang, kaki lurus, tangan di samping badan (atau di bawah bokong).",
        "Tekan punggung bawah ke lantai dan angkat kedua kaki sampai tegak lurus.",
        "Turunkan perlahan sampai kaki hampir menyentuh lantai, lalu angkat lagi.",
    ],
    tips=["Semakin pelan saat turun, semakin terasa di perut bawah."],
    salah=["Punggung bawah terangkat melengkung dari lantai."],
    mudah="Tekuk lutut saat mengangkat kaki.",
)

gerakan(
    id="bicycle_crunch", nama="Bicycle Crunch", kat="perut",
    otot="Perut depan & samping",
    utama=["perut", "oblik"], pendukung=["paha_depan"],
    level=2, tipe="rep", n=20, met=5.0,
    langkah=[
        "Berbaring telentang, tangan di belakang kepala, angkat bahu sedikit dari lantai.",
        "Tarik lutut kanan ke dada sambil memutar badan sehingga siku kiri mendekati lutut kanan; kaki kiri lurus.",
        "Ganti sisi seperti mengayuh sepeda. Hitung setiap sisi sebagai 1 kali.",
    ],
    tips=[
        "Putar dari perut, bukan dari siku.",
        "Pelan dan terkontrol lebih efektif daripada cepat.",
    ],
    salah=["Menarik kepala dengan tangan."],
    mudah="Kaki yang lurus diangkat lebih tinggi.",
)

gerakan(
    id="dead_bug", nama="Dead Bug", kat="perut",
    otot="Perut dalam, punggung bawah",
    utama=["perut"], pendukung=["oblik", "punggung_bawah"],
    level=1, tipe="rep", n=10, met=3.0, sisi=True, gantian=True, ringan=True,
    langkah=[
        "Berbaring telentang, kedua lengan lurus ke langit-langit, lutut ditekuk 90° di atas pinggul.",
        "Tekan punggung bawah ke lantai. Turunkan lengan kanan ke belakang kepala dan luruskan kaki kiri mendekati lantai.",
        "Kembali ke tengah, lalu ganti lengan kiri dan kaki kanan.",
    ],
    tips=[
        "Buang napas panjang saat meluruskan.",
        "Aman untuk punggung — pilihan bagus pengganti sit-up.",
    ],
    salah=["Punggung bawah terangkat dari lantai."],
    mudah="Gerakkan kaki saja, lengan tetap di atas.",
)

gerakan(
    id="plank_samping", nama="Plank Samping", kat="perut",
    otot="Perut samping (oblik), pinggang, bahu",
    utama=["oblik"], pendukung=["bahu", "perut", "bokong"],
    level=2, tipe="detik", n=20, met=3.8, sisi=True,
    langkah=[
        "Berbaring miring, bertumpu pada satu siku (atau telapak tangan) tepat di bawah bahu.",
        "Tumpuk kedua kaki lurus, lalu angkat pinggul sampai badan lurus dari kepala ke kaki.",
        "Tahan. Tangan atas boleh di pinggang atau lurus ke atas. Ganti sisi.",
    ],
    tips=[
        "Jangan biarkan pinggul turun ke lantai.",
        "Versi di animasi: turun-naikkan pinggul pelan untuk melatih pinggang.",
    ],
    salah=["Badan condong ke depan atau belakang."],
    mudah="Tekuk kedua lutut dan bertumpu pada lutut.",
)

gerakan(
    id="flutter_kick", nama="Flutter Kick", kat="perut",
    otot="Perut bawah, paha depan",
    utama=["perut"], pendukung=["paha_depan"],
    level=2, tipe="detik", n=30, met=4.0,
    langkah=[
        "Berbaring telentang, tangan di samping atau di bawah bokong.",
        "Angkat kedua kaki lurus sedikit dari lantai, kepala dan bahu boleh sedikit terangkat.",
        "Ayunkan kaki naik-turun bergantian dengan gerakan kecil seperti berenang.",
    ],
    tips=["Jaga punggung bawah tetap menempel di lantai."],
    salah=["Kaki terlalu rendah sehingga punggung melengkung."],
    mudah="Angkat kaki lebih tinggi atau tekuk sedikit lutut.",
)

gerakan(
    id="side_crunch_berdiri", nama="Crunch Samping Berdiri", kat="perut",
    otot="Perut samping, pinggang",
    utama=["oblik"], pendukung=["perut", "paha_depan"],
    level=1, tipe="rep", n=12, met=4.0, sisi=True, gantian=True, ringan=True,
    langkah=[
        "Berdiri tegak, kaki selebar bahu, tangan di belakang kepala dengan siku membuka.",
        "Angkat lutut kanan ke samping sambil membengkokkan badan ke kanan sehingga siku kanan mendekati lutut.",
        "Kembali berdiri, lalu ulangi ke sisi kiri.",
    ],
    tips=[
        "Pilihan tepat untuk yang belum nyaman latihan di lantai.",
        "Kencangkan perut setiap kali siku turun.",
    ],
    salah=["Membungkuk ke depan — gerakan ke samping, bukan ke depan."],
    mudah="Angkat lutut lebih rendah, pegang kursi untuk keseimbangan.",
)

# ───────────────────────── KAKI & BOKONG ─────────────────────────

gerakan(
    id="squat", nama="Squat", kat="kaki",
    otot="Paha depan, bokong, paha belakang",
    utama=["paha_depan", "bokong"], pendukung=["paha_belakang", "punggung_bawah"],
    level=1, tipe="rep", n=15, met=5.0,
    langkah=[
        "Berdiri, kaki selebar bahu, ujung jari kaki sedikit menghadap keluar.",
        "Dorong pinggul ke belakang seperti mau duduk di kursi, tekuk lutut, lengan lurus ke depan untuk keseimbangan.",
        "Turun sampai paha hampir sejajar lantai (atau senyamannya), dada tetap tegak.",
        "Dorong lantai dengan tumit untuk berdiri kembali.",
    ],
    tips=[
        "Lutut searah dengan ujung jari kaki.",
        "Berat badan di tumit dan tengah telapak kaki.",
    ],
    salah=[
        "Tumit terangkat.",
        "Lutut masuk ke dalam saat naik.",
    ],
    mudah="Squat ke kursi: duduk sebentar lalu berdiri.",
)

gerakan(
    id="lunge", nama="Lunge di Tempat", kat="kaki",
    otot="Paha depan, bokong, keseimbangan",
    utama=["paha_depan", "bokong"], pendukung=["paha_belakang", "betis"],
    level=2, tipe="rep", n=10, met=5.0, sisi=True,
    langkah=[
        "Berdiri dengan satu kaki melangkah lebar ke depan dan kaki lainnya di belakang (bertumpu ujung jari).",
        "Turunkan badan lurus ke bawah sampai kedua lutut membentuk sudut sekitar 90°.",
        "Dorong dengan kaki depan untuk naik kembali. Setelah selesai, ganti kaki depan.",
    ],
    tips=[
        "Badan tetap tegak, tangan di pinggang.",
        "Pegang sandaran kursi kalau sulit menjaga keseimbangan.",
    ],
    salah=[
        "Lutut depan maju jauh melewati ujung jari kaki.",
        "Lutut belakang membentur lantai.",
    ],
    mudah="Turun setengah saja sambil berpegangan.",
)

gerakan(
    id="glute_bridge", nama="Glute Bridge", kat="kaki",
    otot="Bokong, paha belakang, punggung bawah",
    utama=["bokong"], pendukung=["paha_belakang", "punggung_bawah"],
    level=1, tipe="rep", n=15, met=3.5, ringan=True,
    langkah=[
        "Berbaring telentang, lutut ditekuk, telapak kaki rata di lantai selebar pinggul.",
        "Kencangkan bokong lalu angkat pinggul sampai badan lurus dari bahu ke lutut.",
        "Tahan 2 detik di atas, lalu turunkan perlahan.",
    ],
    tips=[
        "Dorong dengan tumit.",
        "Bagus untuk yang banyak duduk dan sering pegal punggung bawah.",
    ],
    salah=["Mengangkat pinggul terlalu tinggi sampai punggung melengkung."],
    mudah="Angkat setengah saja.",
)

gerakan(
    id="wall_sit", nama="Wall Sit", kat="kaki",
    otot="Paha depan, bokong",
    utama=["paha_depan"], pendukung=["bokong"],
    level=2, tipe="detik", n=30, met=3.5, ringan=True,
    langkah=[
        "Sandarkan punggung ke dinding, kaki melangkah sekitar dua telapak ke depan.",
        "Geser badan turun sampai paha sejajar lantai seperti duduk di kursi tak terlihat.",
        "Lutut tepat di atas pergelangan kaki. Tahan selama waktu yang ditentukan.",
    ],
    tips=["Tidak ada lompatan — aman untuk lutut bila sudutnya benar."],
    salah=["Lutut maju melewati ujung jari kaki."],
    mudah="Jangan turun terlalu dalam (sudut lutut lebih besar).",
)

gerakan(
    id="jinjit", nama="Jinjit (Calf Raise)", kat="kaki",
    otot="Betis",
    utama=["betis"], pendukung=[],
    level=1, tipe="rep", n=20, met=3.0, ringan=True,
    langkah=[
        "Berdiri tegak, kaki selebar pinggul. Boleh berpegangan ke dinding atau sandaran kursi.",
        "Angkat tumit setinggi mungkin sampai bertumpu pada ujung telapak kaki.",
        "Tahan sebentar, lalu turunkan tumit perlahan.",
    ],
    tips=["Bisa dilakukan sambil menunggu atau di sela kerja."],
    salah=["Turun terlalu cepat."],
    mudah="Pegangan lebih kuat dan angkat lebih rendah.",
)

gerakan(
    id="side_lunge", nama="Side Lunge", kat="kaki",
    otot="Paha dalam & luar, bokong",
    utama=["paha_depan", "paha_dalam"], pendukung=["bokong"],
    level=2, tipe="rep", n=10, met=5.0, sisi=True, gantian=True,
    langkah=[
        "Berdiri dengan kaki dibuka lebar, ujung jari kaki menghadap depan, tangan di depan dada.",
        "Geser berat badan ke kanan sambil menekuk lutut kanan dan mendorong pinggul ke belakang; kaki kiri tetap lurus.",
        "Dorong kembali ke tengah, lalu ulangi ke kiri.",
    ],
    tips=[
        "Telapak kaki tetap rata di lantai.",
        "Dada tetap tegak menghadap depan.",
    ],
    salah=["Lutut yang ditekuk masuk ke dalam."],
    mudah="Geser lebih sedikit, jangan turun terlalu dalam.",
)

gerakan(
    id="donkey_kick", nama="Donkey Kick", kat="kaki",
    otot="Bokong",
    utama=["bokong"], pendukung=["paha_belakang", "punggung_bawah"],
    level=1, tipe="rep", n=12, met=3.5, sisi=True, ringan=True,
    langkah=[
        "Posisi merangkak, tangan di bawah bahu, lutut di bawah pinggul.",
        "Dengan lutut tetap ditekuk 90°, angkat satu kaki ke belakang-atas sampai telapak kaki menghadap langit-langit.",
        "Kencangkan bokong di atas, lalu turunkan tanpa menyentuh lantai. Selesaikan satu sisi lalu ganti.",
    ],
    tips=["Perut tetap kencang supaya punggung tidak melengkung."],
    salah=["Mengayun kaki dengan cepat memakai momentum."],
    mudah="Angkat lebih rendah.",
)

gerakan(
    id="squat_jump", nama="Squat Lompat", kat="kaki",
    otot="Kaki, bokong; kardio intens",
    utama=["paha_depan", "bokong"], pendukung=["betis", "paha_belakang"],
    level=3, tipe="rep", n=10, met=8.0,
    langkah=[
        "Mulai dari posisi squat, lengan di belakang.",
        "Lompat ke atas dengan kuat sambil mengayunkan lengan ke atas.",
        "Mendarat dengan lembut di ujung telapak lalu tumit, langsung turun ke squat berikutnya.",
    ],
    tips=["Mendarat pelan dengan lutut sedikit ditekuk untuk melindungi sendi."],
    salah=["Mendarat dengan kaki lurus dan berbunyi keras."],
    mudah="Squat biasa lalu jinjit di atas (tanpa lompat).",
)

# ───────────────────────── KARDIO ─────────────────────────

gerakan(
    id="jumping_jack", nama="Jumping Jack", kat="kardio",
    otot="Seluruh tubuh; jantung & paru",
    utama=["betis", "bahu"], pendukung=["paha_depan", "paha_dalam"],
    level=2, tipe="detik", n=30, met=8.0,
    langkah=[
        "Berdiri tegak, kaki rapat, tangan di samping badan.",
        "Lompat sambil membuka kaki selebar bahu lebih dan mengangkat kedua tangan ke atas kepala.",
        "Lompat lagi kembali ke posisi awal. Ulangi dengan ritme stabil.",
    ],
    tips=["Mendarat di ujung telapak kaki, lutut sedikit lentur."],
    salah=["Mendarat dengan tumit keras."],
    mudah="Step jack (tanpa lompat).",
)

gerakan(
    id="step_jack", nama="Step Jack (Tanpa Lompat)", kat="kardio",
    otot="Seluruh tubuh; aman untuk lutut",
    utama=["bahu", "paha_depan"], pendukung=["betis", "bokong"],
    level=1, tipe="detik", n=30, met=4.5, gantian=True, ringan=True,
    langkah=[
        "Berdiri tegak, tangan di samping.",
        "Langkahkan kaki kanan ke samping sambil mengangkat kedua tangan ke atas kepala.",
        "Kembali ke tengah, lalu langkahkan kaki kiri ke samping. Lakukan bergantian dengan cepat.",
    ],
    tips=["Pilihan kardio untuk pemula, berat badan berlebih, atau tinggal di lantai atas (tidak berisik)."],
    salah=["Lengan setengah-setengah — angkat penuh supaya jantung bekerja."],
    mudah="Angkat tangan setinggi bahu saja.",
)

gerakan(
    id="jalan_di_tempat", nama="Jalan di Tempat", kat="kardio",
    otot="Kaki, jantung; pemanasan",
    utama=["paha_depan"], pendukung=["betis", "bokong", "perut"],
    level=1, tipe="detik", n=45, met=3.5, ringan=True,
    langkah=[
        "Berdiri tegak dan mulai berjalan di tempat.",
        "Angkat lutut setinggi pinggang kalau sanggup, ayunkan lengan berlawanan dengan kaki.",
        "Atur napas teratur. Percepat untuk menaikkan detak jantung.",
    ],
    tips=[
        "Pemanasan terbaik sebelum semua latihan.",
        "Bisa sambil menonton TV.",
    ],
    salah=["Badan membungkuk."],
    mudah="Angkat lutut lebih rendah.",
)

gerakan(
    id="high_knees", nama="Lari Angkat Lutut", kat="kardio",
    otot="Kaki, perut; kardio intens",
    utama=["paha_depan", "perut"], pendukung=["betis", "bokong"],
    level=2, tipe="detik", n=30, met=8.0,
    langkah=[
        "Berlari di tempat sambil mengangkat lutut setinggi pinggang.",
        "Ayunkan lengan dengan siku ditekuk 90°.",
        "Mendarat di ujung telapak kaki dengan ringan.",
    ],
    tips=["Badan tegak, perut kencang."],
    salah=["Badan condong ke belakang."],
    mudah="Jalan di tempat dengan lutut tinggi.",
)

gerakan(
    id="butt_kicks", nama="Lari Tendang Bokong", kat="kardio",
    otot="Paha belakang, kardio",
    utama=["paha_belakang"], pendukung=["betis", "paha_depan"],
    level=2, tipe="detik", n=30, met=7.0,
    langkah=[
        "Berlari di tempat sambil menendang tumit ke arah bokong.",
        "Paha tetap mengarah ke bawah, yang bergerak hanya lutut ke bawah.",
        "Ayunkan lengan mengikuti ritme.",
    ],
    tips=["Pendaratan ringan di ujung telapak kaki."],
    salah=["Badan membungkuk ke depan."],
    mudah="Lakukan sambil berjalan di tempat.",
)

gerakan(
    id="burpee", nama="Burpee", kat="kardio",
    otot="Seluruh tubuh; kardio paling intens",
    utama=["paha_depan", "dada"], pendukung=["bahu", "trisep", "perut", "bokong"],
    level=3, tipe="rep", n=8, met=8.0,
    langkah=[
        "Berdiri, lalu jongkok dan letakkan tangan di lantai di depan kaki.",
        "Lompatkan (atau langkahkan) kedua kaki ke belakang ke posisi plank.",
        "Lompatkan kaki kembali ke dekat tangan.",
        "Berdiri dan lompat ke atas dengan tangan di atas kepala.",
    ],
    tips=[
        "Kualitas lebih penting daripada kecepatan.",
        "Boleh tanpa lompatan di akhir.",
    ],
    salah=["Pinggul jatuh saat posisi plank."],
    mudah="Langkahkan kaki satu per satu ke belakang dan ke depan, tanpa lompat.",
)

# ───────────────────────── PEREGANGAN ─────────────────────────

gerakan(
    id="regang_leher", nama="Peregangan Leher", kat="regang",
    otot="Leher, bahu atas",
    utama=["leher"], pendukung=[],
    level=1, tipe="detik", n=30, met=2.3, gantian=True, ringan=True,
    langkah=[
        "Duduk atau berdiri tegak, bahu rileks turun.",
        "Miringkan kepala perlahan ke kanan (telinga ke arah bahu). Tangan kanan boleh menekan ringan.",
        "Tahan 10–15 detik sambil bernapas, lalu ganti ke kiri.",
    ],
    tips=["Sangat cocok di sela kerja di depan komputer."],
    salah=["Memutar kepala dengan cepat atau menyentak."],
    mudah="Miringkan sedikit saja tanpa bantuan tangan.",
)

gerakan(
    id="regang_bahu", nama="Peregangan Bahu Silang", kat="regang",
    otot="Bahu belakang, punggung atas",
    utama=["bahu"], pendukung=["punggung_atas"],
    level=1, tipe="detik", n=20, met=2.3, sisi=True, gantian=True, ringan=True,
    langkah=[
        "Berdiri atau duduk tegak.",
        "Bawa lengan kanan lurus menyilang di depan dada.",
        "Tahan dengan lengan kiri di atas siku, tarik pelan. Tahan, lalu ganti sisi.",
    ],
    tips=["Bahu tetap turun, jangan diangkat."],
    salah=["Memutar badan mengikuti tarikan."],
    mudah="Tarik lebih ringan.",
)

gerakan(
    id="regang_trisep", nama="Peregangan Trisep", kat="regang",
    otot="Lengan belakang, bahu",
    utama=["trisep"], pendukung=["bahu"],
    level=1, tipe="detik", n=20, met=2.3, sisi=True, gantian=True, ringan=True,
    langkah=[
        "Angkat lengan kanan ke atas, lalu tekuk siku sehingga telapak tangan jatuh di belakang kepala.",
        "Pegang siku kanan dengan tangan kiri dan dorong pelan ke arah kepala.",
        "Tahan, lalu ganti sisi.",
    ],
    tips=["Kepala tetap tegak, jangan menunduk."],
    salah=["Punggung melengkung ke belakang."],
    mudah="Tanpa dorongan tangan lainnya.",
)

gerakan(
    id="cobra", nama="Peregangan Cobra", kat="regang",
    otot="Perut, punggung bawah, dada",
    utama=["perut"], pendukung=["punggung_bawah", "dada"],
    level=1, tipe="detik", n=20, met=2.3, ringan=True,
    langkah=[
        "Tengkurap, telapak tangan di samping dada, kaki lurus ke belakang.",
        "Dorong lantai perlahan dan angkat dada; pinggul tetap menempel di lantai.",
        "Siku boleh sedikit ditekuk. Tahan sambil bernapas, lalu turun perlahan.",
    ],
    tips=["Angkat hanya sampai terasa nyaman di punggung bawah."],
    salah=["Bahu naik ke telinga."],
    mudah="Bertumpu pada lengan bawah (sphinx).",
)

gerakan(
    id="child_pose", nama="Child's Pose", kat="regang",
    otot="Punggung, pinggul, bahu",
    utama=["punggung_bawah"], pendukung=["punggung_atas", "bokong"],
    level=1, tipe="detik", n=30, met=2.3, ringan=True,
    langkah=[
        "Berlutut, lalu duduk di atas tumit.",
        "Bungkukkan badan ke depan sampai dahi menyentuh lantai, lengan lurus ke depan.",
        "Rilekskan bahu dan bernapas dalam ke arah punggung. Tahan.",
    ],
    tips=["Buka lutut sedikit lebih lebar kalau perut terasa terhimpit."],
    salah=["Menahan napas."],
    mudah="Letakkan bantal di bawah dahi atau di antara betis dan paha.",
)

gerakan(
    id="regang_bungkuk", nama="Bungkuk Sentuh Kaki", kat="regang",
    otot="Paha belakang, punggung bawah, betis",
    utama=["paha_belakang"], pendukung=["punggung_bawah", "betis"],
    level=1, tipe="detik", n=20, met=2.3, ringan=True,
    langkah=[
        "Berdiri, kaki selebar pinggul, lutut sedikit lentur.",
        "Bungkukkan badan dari pinggul, biarkan tangan turun ke arah tulang kering atau ujung kaki.",
        "Biarkan kepala menggantung rileks. Tahan, lalu naik perlahan sambil meluruskan punggung.",
    ],
    tips=["Tidak harus menyentuh lantai — cukup sampai terasa tertarik."],
    salah=["Memantul-mantulkan badan."],
    mudah="Tangan di lutut atau di kursi.",
)

gerakan(
    id="regang_paha", nama="Peregangan Paha Depan", kat="regang",
    otot="Paha depan, pinggul depan",
    utama=["paha_depan"], pendukung=[],
    level=1, tipe="detik", n=20, met=2.3, sisi=True, ringan=True,
    langkah=[
        "Berdiri dengan satu tangan berpegangan pada dinding atau kursi.",
        "Tekuk lutut kanan dan pegang pergelangan kaki kanan, tarik tumit ke arah bokong.",
        "Lutut menunjuk ke lantai, badan tegak. Tahan, lalu ganti sisi.",
    ],
    tips=["Kencangkan bokong supaya peregangan lebih terasa."],
    salah=["Badan membungkuk ke depan."],
    mudah="Gunakan handuk untuk membantu menarik kaki.",
)

gerakan(
    id="regang_samping", nama="Peregangan Samping", kat="regang",
    otot="Pinggang, perut samping, punggung",
    utama=["oblik"], pendukung=["punggung_atas"],
    level=1, tipe="detik", n=20, met=2.3, sisi=True, gantian=True, ringan=True,
    langkah=[
        "Berdiri tegak, kaki selebar bahu.",
        "Angkat tangan kanan ke atas kepala lalu condongkan badan ke kiri.",
        "Rasakan tarikan di pinggang kanan. Tahan, lalu ganti sisi.",
    ],
    tips=["Bernapas panjang dan rileks."],
    salah=["Badan condong ke depan; tetap lurus ke samping."],
    mudah="Tangan di pinggang, condong sedikit saja.",
)

gerakan(
    id="peluk_lutut", nama="Peluk Lutut", kat="regang",
    otot="Punggung bawah, bokong, pinggul",
    utama=["bokong"], pendukung=["punggung_bawah"],
    level=1, tipe="detik", n=20, met=2.3, sisi=True, gantian=True, ringan=True,
    langkah=[
        "Berbaring telentang, kaki lurus.",
        "Tarik lutut kanan ke arah dada dan peluk dengan kedua tangan.",
        "Kaki kiri tetap lurus di lantai. Tahan, lalu ganti sisi. Boleh juga kedua lutut sekaligus.",
    ],
    tips=["Bagus sebelum tidur atau setelah duduk lama."],
    salah=["Mengangkat kepala sampai leher tegang."],
    mudah="Pegang paha belakang, bukan lutut.",
)

gerakan(
    id="regang_dada", nama="Peregangan Dada", kat="regang",
    otot="Dada, bahu depan",
    utama=["dada"], pendukung=["bahu"],
    level=1, tipe="detik", n=20, met=2.3, ringan=True,
    langkah=[
        "Berdiri tegak, kaitkan kedua tangan di belakang punggung.",
        "Luruskan lengan dan angkat sedikit menjauh dari badan sambil membusungkan dada.",
        "Tarik bahu ke belakang-bawah. Tahan sambil bernapas.",
    ],
    tips=["Kebalikan dari posisi membungkuk di depan layar — lakukan sering."],
    salah=["Mendongak terlalu jauh."],
    mudah="Pegang handuk di belakang punggung kalau tangan tidak sampai.",
)
