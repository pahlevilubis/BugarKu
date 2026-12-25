#!/bin/sh
# bangun ulang Naya dari awal: bentuk, tekstur, peta otot, kemasan, gerakan
set -e; cd "$(dirname "$0")"
python3 naya_bentuk.py; python3 naya_warna.py; python3 naya_otot.py; python3 kemas_naya.py; PERAGA=n python3 gerak3d.py semua
