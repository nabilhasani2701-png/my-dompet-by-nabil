"""Menjalankan semua tes tampilan: python tes/jalankan_semua.py"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for berkas in ("uji_alur.py", "uji_akhir.py"):
    print("==", berkas)
    hasil = subprocess.run([sys.executable, os.path.join(ROOT, "tes", berkas)], cwd=ROOT)
    if hasil.returncode:
        sys.exit(hasil.returncode)
print("SEMUA TES TAMPILAN SELESAI")
