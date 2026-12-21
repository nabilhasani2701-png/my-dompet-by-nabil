# 👛 PANDUAN LENGKAP — Dompetku (Keuangan Pribadi) v1.0

Panduan ini ditulis untuk **pemula total**. Ikuti urutan nomornya, jangan melompati langkah.
Bila ada kendala, buka **Bagian 11 (Masalah Umum)** dan **Bagian 12 (Tanya Jawab)**.

## Daftar Isi
1. Apa itu Dompetku & daftar fitur
2. Peta jalan: pilih jalur Anda
3. Menyiapkan komputer (Python + VS Code)
4. Membuka proyek & menjalankan di VS Code
5. Menjalankan tes otomatis (opsional, untuk memastikan semuanya benar)
6. Membuat aplikasi HP (APK): Cara A (komputer) & Cara B (GitHub, paling mudah)
7. Membagikan APK & memasangnya di HP
8. Panduan penggunaan tiap layar (langkah demi langkah)
9. Memahami angka-angka: skor, level, lencana, wawasan
10. Alur kebiasaan harian/mingguan/bulanan yang disarankan
11. Masalah umum dan solusinya
12. Tanya jawab (FAQ)
13. Struktur proyek & cara mengubah aplikasi

---

## 1. Apa itu Dompetku?

Dompetku adalah aplikasi **keuangan pribadi** berbahasa Indonesia, dibuat dengan **Python + Flet**.
Semua data tersimpan **offline** di perangkat Anda — tanpa akun, tanpa internet, tanpa iklan.

| Area | Fitur |
|---|---|
| 🏠 **Beranda** | Kekayaan bersih (angka menghitung naik), ringkasan bulan, aksi cepat, **streak pencatatan 7 hari**, level & XP, daftar langkah awal, **wawasan otomatis**, tagihan segera jatuh tempo, **skor kesehatan keuangan**, kartu akun, peringatan anggaran, grafik donat pengeluaran, grafik arus kas & saldo 6 bulan, tips harian, transaksi terakhir |
| 🧾 **Transaksi** | Pemasukan, pengeluaran, transfer antar akun; kategori bergambar emoji; tombol jumlah cepat (+10 rb dst.); dikelompokkan per tanggal dengan total harian; cari & filter |
| 🎯 **Rencana → Anggaran** | Batas belanja per kategori, bar warna hijau → oranye → merah, **analisis 50/30/20** |
| 🐷 **Rencana → Target** | Target tabungan dengan ikon, cincin kemajuan, setor/tarik, saran tabungan per bulan, kalkulator dana darurat |
| 🔁 **Rencana → Berulang** | Gaji, langganan, cicilan dicatat **otomatis** tiap jatuh tempo (harian/mingguan/bulanan/tahunan) |
| 👛 **Aset → Akun** | Tunai, bank, e-wallet, **kartu kredit (dengan limit)**, tabungan/deposito |
| 📈 **Aset → Investasi** | Emas, saham, reksa dana, kripto, SBN, deposito, properti; untung/rugi, top up, cairkan, grafik mini |
| 🤝 **Aset → Hutang** | Hutang & piutang, bayar sebagian, jatuh tempo |
| ✨ **Aset → Ringkasan** | Aset vs liabilitas, **kekayaan bersih**, rasio utang, donat alokasi aset, saldo akhir bulan |
| 🧮 **Menu → Kalkulator** | 10 alat: cicilan/KPR, proyeksi investasi, setoran untuk target, lama capai target, dana darurat, zakat, inflasi, dana pensiun, kemampuan cicilan, alokasi 50/30/20 |
| 📊 **Menu → Laporan** | Ringkasan bulanan & tahunan, salin ke WhatsApp, ekspor CSV (Excel) |
| 🏅 **Menu → Lencana & Level** | 12 lencana, 7 level, animasi perayaan |
| 🏷️ **Menu → Kategori** | Tambah kategori sendiri dengan emoji pilihan Anda |
| 💾 **Menu → Cadangan** | Salin/pulihkan seluruh data, ekspor CSV, reset |
| 🔐 **Keamanan & tampilan** | Kunci PIN (keypad), sembunyikan saldo, mode gelap |
| ✨ **Animasi** | Layar pembuka (splash), kartu muncul berurutan, angka/bar/cincin tumbuh, tombol memantul, dialog perayaan lencana |

---

## 2. Peta jalan — pilih jalur Anda

```
Mau COBA dulu di komputer?               → Bagian 3 → 4                 (±20 menit)
Mau aplikasi di HP Android?              → Bagian 3 → 4 → 6 → 7         (±1–2 jam, sebagian besar menunggu)
Tidak mau memasang Android SDK?          → pilih Bagian 6 CARA B (GitHub)
Pakai iPhone?                            → lihat Bagian 7.4
```
Yang dibutuhkan: komputer (Windows 10/11, Mac, atau Linux), internet saat memasang, dan HP Android untuk jalur HP.

---

## 3. Menyiapkan komputer (sekali saja)

### 3.1 Memasang Python
1. Buka https://www.python.org/downloads/ → klik **Download Python 3.x** (gunakan versi **3.10 – 3.13**).
2. Jalankan file unduhan.
3. ⚠️ **Windows:** pada layar pertama **centang "Add python.exe to PATH"** lalu klik **Install Now**.
4. Tunggu "Setup was successful" → **Close**.
5. Cek: buka **Command Prompt** (tombol Windows → ketik `cmd` → Enter), ketik:
   ```
   python --version
   ```
   Harus muncul `Python 3.x.x`. (Mac/Linux: `python3 --version`.)
   Jika "not recognized": pasang ulang Python dan pastikan langkah 3.

### 3.2 Memasang VS Code
1. https://code.visualstudio.com/ → **Download** → jalankan → Next terus → Install.
2. Buka VS Code → ikon **Extensions** (empat kotak) atau `Ctrl+Shift+X` → ketik **Python** → pilih yang dari **Microsoft** → **Install**.

---

## 4. Membuka proyek & menjalankan di VS Code

### 4.1 Ekstrak dan buka
1. Klik kanan `keuangan_pribadi.zip` → **Extract All…** → Extract. (Jangan jalankan dari dalam ZIP.)
2. VS Code → **File → Open Folder…** → pilih folder **keuangan_pribadi** (yang berisi `src` dan `pyproject.toml`) → Select Folder.
3. Bila muncul "Do you trust the authors?" → **Yes, I trust the authors**.

### 4.2 Membuka terminal
Menu **Terminal → New Terminal** (atau ``Ctrl+` ``).

### 4.3 Menjalankan — Windows (PowerShell)
Ketik satu per satu, tekan Enter tiap baris:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
flet run src/main.py
```
- `python -m venv .venv` → membuat ruang kerja Python khusus proyek (sekali saja).
- `.venv\Scripts\activate` → mengaktifkan; berhasil bila awal baris ada `(.venv)`.
- `pip install -r requirements.txt` → memasang Flet (butuh internet, 1–3 menit).
- `flet run src/main.py` → membuka jendela aplikasi.

Jika `activate` ditolak ("running scripts is disabled"):
```
Set-ExecutionPolicy -Scope Process Bypass
.venv\Scripts\activate
```

### 4.4 Menjalankan — Mac / Linux
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flet run src/main.py
```

### 4.5 Jalan pintas
- Windows: klik dua kali **jalankan_windows.bat**.
- Mac/Linux: `./jalankan_mac_linux.sh` (bila ditolak: `chmod +x jalankan_mac_linux.sh`).

### 4.6 Hasilnya
Layar pembuka **Dompetku** muncul dengan animasi, lalu Beranda. Simpan perubahan kode (`Ctrl+S`) → aplikasi menyegarkan otomatis. Berhenti: tutup jendela atau `Ctrl+C` di terminal.

> Data uji coba di komputer tersimpan di folder rumah Anda: `~/.dompetku/data_dompetku.json`. Hapus file itu untuk mulai dari nol.

---

## 5. Menjalankan tes otomatis (opsional)

```
python tes_logika.py
python tes/jalankan_semua.py
```
Hasil yang benar: `✅ SEMUA TES LULUS …` dan `✅ SEMUA UJI TAMPILAN LULUS`.
Tes logika memeriksa lebih dari 150 pemeriksaan (perhitungan saldo, anggaran, transaksi berulang, lencana, cadangan, 10 kalkulator, dsb.). Tes tampilan menjalankan seluruh layar, formulir, dan alur (tambah/ubah/hapus, PIN, mode gelap, layar kecil, data kosong, 400 transaksi).

---

## 6. Membuat aplikasi HP (file APK)

APK adalah file pemasangan aplikasi Android. Pilih salah satu cara.

### CARA A — Dibangun di komputer Anda
**Syarat:** Java JDK 17, ±10 GB ruang kosong, internet stabil.
1. **Java JDK 17:** https://adoptium.net/ → **Temurin 17 (LTS)** → pasang (centang *Set JAVA_HOME* / *Add to PATH* bila ada). Cek: `java -version` → berisi `17`.
2. **Windows:** aktifkan **Developer Mode** → Settings → System → For developers → **Developer Mode: On**.
3. Di terminal VS Code (dengan `(.venv)` aktif):
   ```
   flet build apk
   ```
4. Bila ditanya memasang Flutter/Android SDK, jawab **Y**. Build pertama **15–40 menit** dan mengunduh beberapa GB. Jangan tutup terminal.
5. Selesai bila tertulis sukses. File ada di `build/apk/` (mis. `app-release.apk`).
6. File lebih kecil per jenis HP: `flet build apk --split-per-abi` (HP modern biasanya `arm64-v8a`).

### CARA B — Otomatis di GitHub (paling mudah, tanpa Android SDK)
1. Buat akun gratis https://github.com → tombol **+** → **New repository** → nama `dompetku` → **Private** → **Create repository**.
2. Klik **uploading an existing file** → tarik **seluruh isi** folder proyek ke kotak unggah.
   ⚠️ Folder tersembunyi `.github` harus ikut. Di Windows: File Explorer → tab **View → Show → Hidden items**. Bila sulit, pakai **GitHub Desktop** (https://desktop.github.com/) → *Add local repository* → *Publish repository*.
3. **Commit changes**.
4. Tab **Actions** → **Build APK** → **Run workflow** → **Run workflow** (hijau). Bila diminta, klik *"I understand my workflows, go ahead and enable them"*.
5. Tunggu 10–20 menit sampai ✅ hijau. Bila ❌ lihat Bagian 11.
6. Klik run hijau → gulir ke **Artifacts** → unduh **dompetku-apk** (ZIP) → ekstrak → ada file `.apk`.

> **Catatan jujur:** semua tes logika & tampilan di atas sudah dijalankan oleh pembuatnya, tetapi **proses pembuatan APK dan uji di HP asli belum dijalankan** (lingkungan pembuat tidak memiliki Android SDK). Konfigurasi mengikuti dokumentasi Flet 0.28.3. Bila build gagal, salin pesan galatnya (20 baris terakhir) dan minta bantuan.

### Mengganti nama, ikon, versi (opsional)
- Nama/versi/identitas: `pyproject.toml` (`product`, `version`, `org`).
- Ikon: ganti `src/assets/icon.png` (PNG persegi 512×512).
- Naikkan `version` setiap membuat APK baru.

---

## 7. Membagikan APK & memasang di HP

### 7.1 Membagikan
- **Google Drive (disarankan):** unggah APK → klik kanan → **Bagikan** → *Siapa saja yang memiliki link* → **Salin link** → kirim lewat WhatsApp.
- **WhatsApp langsung:** bila `.apk` ditolak, kompres jadi `.zip` dulu.
- Alternatif: kabel USB, Bluetooth, Nearby Share.

### 7.2 Memasang di Android
1. Unduh/terima file APK di HP.
2. **File Manager → Download** → ketuk file APK.
3. Bila muncul *"ponsel tidak diizinkan memasang aplikasi dari sumber ini"* → **Setelan** → aktifkan **Izinkan dari sumber ini** untuk aplikasi yang Anda pakai (Chrome/Files/WhatsApp) → kembali.
4. Ketuk **Pasang/Install**.
5. Bila Google Play Protect memperingatkan → **Detail** → **Tetap pasang / Install anyway** (wajar untuk aplikasi buatan sendiri).
6. **Buka** → ikon dompet ungu "Rp" muncul di daftar aplikasi.

### 7.3 Memperbarui versi
Pasang APK baru **di atas** yang lama (jangan copot) agar data aman. **Buat cadangan dulu** (Bagian 8.14).

### 7.4 iPhone
APK tidak bisa dipasang di iPhone. Pilihan: (1) pakai di komputer; (2) versi web: `flet publish src/main.py` lalu unggah ke hosting; (3) aplikasi iOS butuh Mac + akun Apple Developer berbayar.

### 7.5 Coba cepat tanpa APK (opsional)
Pasang aplikasi **Flet** dari Play Store → di komputer jalankan `flet run --android src/main.py` → pindai kode QR (HP & komputer satu Wi‑Fi).

---

## 8. Panduan penggunaan tiap layar

**Format yang berlaku di seluruh aplikasi**
- **Uang:** ketik angka saja: `1500000` atau `1.500.000`.
- **Tanggal:** `HH-BB-TTTT`, mis. `25-12-2026` (tombol cepat *Hari ini* / *Kemarin* tersedia).
- **Menu bawah:** Beranda · Transaksi · Rencana · Aset · Menu.
- **Tombol bulat ungu (Catat / Anggaran / Target / …)** kanan bawah = tambah data di layar itu. Tombolnya memantul saat muncul.
- **Panah ‹ ›** di header = pindah bulan; ketuk nama bulan untuk kembali ke bulan ini.
- **Panah kiri (←)** di header layar Menu = kembali. *(Tombol Back fisik Android menutup aplikasi; gunakan panah di header.)*

### 8.1 Pengaturan awal (±5 menit, sekali saja)
Beranda menampilkan kartu **"🚀 Mulai dalam 5 langkah"** — ketuk tiap barisnya:
1. **Isi nama panggilan** → Menu → Pengaturan → *Simpan nama*.
2. **Atur saldo awal akun** → Aset → Akun → ketuk **Dompet Tunai** → isi uang tunai Anda sekarang. Tambah akun lain (BCA, DANA, GoPay…) dengan tombol **Akun**; isi saldo sesuai saldo hari ini.
3. **Catat transaksi pertama.**
4. **Buat anggaran bulanan.**
5. **Buat target tabungan.**

### 8.2 Beranda
- **Header ungu:** sapaan sesuai jam, bulan aktif, **Kekayaan bersih** (aset − liabilitas; angka menghitung naik), ikon mata 👁 = sembunyikan angka, ikon bulan/matahari = ganti tema, kotak **Pemasukan/Pengeluaran** bulan itu.
- **4 aksi cepat:** Pemasukan, Pengeluaran, Transfer, Kalkulator.
- **🔥 Streak:** hari beruntun mencatat; 7 titik = pekan terakhir; chip level + bar XP.
- **💡 Wawasan:** hingga 3 saran otomatis (rata-rata harian, kategori terbesar, proyeksi akhir bulan, batas harian aman, kenaikan dibanding bulan lalu, rasio menabung).
- **📆 Segera jatuh tempo:** transaksi berulang dalam 14 hari ke depan.
- **Skor kesehatan keuangan** (cincin 0–100).
- **Akun & dompet:** kartu berwarna, geser ke samping.
- **⚠️ Perhatian anggaran:** muncul bila ≥80% terpakai.
- **Donat pengeluaran**, **Arus kas 6 bulan** (hijau = masuk, merah = keluar), **Saldo akhir bulan**.
- **Tips hari ini** & **Transaksi terakhir**.

### 8.3 Mencatat transaksi
1. Tekan **Catat** (atau aksi cepat).
2. Pilih jenis: **Pengeluaran** (merah) / **Pemasukan** (hijau) / **Transfer** (biru).
3. Isi **Jumlah** atau ketuk chip **+10 rb, +20 rb, +50 rb, +100 rb, +500 rb** (menjumlahkan; ketuk berulang).
4. Pilih **kategori** (kotak berwarna dengan emoji).
5. Atur tanggal, pilih **Akun**, tulis **Catatan** (opsional).
6. **Simpan** → muncul "Transaksi disimpan ✔".

**Transfer** (mis. tarik tunai dari BCA): jenis Transfer → *Dari akun* BCA → *Ke akun* Dompet Tunai. Transfer **tidak** dihitung pemasukan/pengeluaran.
**Ubah/Hapus:** ketuk baris transaksi → ubah → Simpan, atau **Hapus** (kiri bawah dialog).
**Transaksi bertanda 🔁 otomatis** berasal dari fitur Berulang.
**Transaksi investasi** (top up/cairkan dengan akun) dibuat dari layar Investasi; tidak bisa diubah di formulir, tetapi boleh dihapus.

### 8.4 Layar Transaksi
Header menampilkan total masuk/keluar bulan itu. Ada filter **Semua/Masuk/Keluar/Transfer**, kolom **Cari** (kategori/catatan), dan daftar per tanggal dengan total harian.

### 8.5 Rencana → Anggaran
1. **Anggaran** → pilih kategori → isi batas bulanan → Simpan (berlaku tiap bulan; isi 0 untuk menghapus).
2. Bar: **hijau** aman → **oranye** ≥80% → **merah** lewat batas.
3. Kartu **⚖️ Analisis 50/30/20** membandingkan pembagian *Kebutuhan / Keinginan / Tabungan* bulan itu dengan idealnya (≤50 / ≤30 / ≥20%).
Contoh: Makan & Minum 1.500.000, Transportasi 500.000, Hiburan 300.000.

### 8.6 Rencana → Target
1. **Target** → nama, **pilih ikon**, jumlah, tanggal tujuan (opsional) → Simpan.
2. **Setor**: isi jumlah; pilih akun di *"Ambil dari akun"* bila uang benar-benar keluar dari akun itu (saldo berkurang & tercatat pengeluaran *Tabungan & Investasi*). Pilih *"jangan kurangi saldo"* bila tabungan di luar akun yang dicatat.
3. **Tarik**: mengurangi dana terkumpul pada target.
4. Aplikasi menghitung **tabungan per bulan** yang diperlukan agar tepat waktu. Kartu **Dana darurat** menunjukkan kecukupan (ideal 6× pengeluaran bulanan).

### 8.7 Rencana → Berulang
Catat sekali, jadi otomatis selamanya.
1. **Berulang** → nama (mis. Netflix / Gaji / Cicilan motor) → jenis → jumlah → kategori → akun → **Diulang setiap** (Harian/Mingguan/Bulanan/Tahunan) → tanggal mulai.
2. Setiap kali aplikasi dibuka atau layar disegarkan, transaksi yang sudah jatuh tempo dibuat otomatis. Tanggal mulai di masa lalu → **transaksi susulan** dibuat sekaligus.
3. Tanggal 31 pada bulan pendek otomatis menyesuaikan (mis. 28/29/30).
4. **Saklar** = jeda/aktifkan; **Hapus** menghentikan (transaksi lama tetap ada).

### 8.8 Aset → Akun
Tunai, bank, e-wallet, **kartu kredit**, tabungan/deposito.
- **Kartu kredit:** isi *Tagihan kartu saat ini* (utang) dan *Limit*. Saldo kartu negatif = tagihan Anda; ada bar pemakaian limit & sisa limit. Membayar tagihan kartu = **Transfer** dari rekening ke kartu.
- Akun yang sudah dipakai transaksi tidak bisa dihapus (agar riwayat utuh).

### 8.9 Aset → Investasi
1. **Investasi** → nama, jenis (🥇 emas, 📈 saham, 🧺 reksa dana, 🪙 kripto, 📜 SBN, 🏛️ deposito, 🏘️ properti, 💎 lainnya), **modal**, **nilai sekarang** (kosong = sama dengan modal).
2. **Perbarui nilai:** isi harga/nilai terbaru berkala → untung/rugi (Rp & %) dan grafik mini diperbarui.
3. **Top up:** tambah modal. Pilih akun bila uang keluar dari akun tertentu (tercatat sebagai transfer, **bukan** pengeluaran).
4. **Cairkan:** tarik sebagian/semua; modal berkurang **proporsional**. Pilih akun untuk menambah saldo akun.
5. **Ubah:** nama/jenis/modal, atau hapus dari daftar.

### 8.10 Aset → Hutang
- **Hutang** = Anda berutang; **Piutang** = orang lain berutang kepada Anda.
- **Bayar/Terima:** pilih akun agar saldo & transaksi tercatat otomatis (*Cicilan & Hutang* / *Pelunasan Piutang*).
- Lunas → label hijau. Melunasi semua hutang membuka lencana **Bebas Hutang 🕊️**.

### 8.11 Aset → Ringkasan
**Kekayaan bersih = aset − liabilitas.**
Aset = saldo akun positif + nilai investasi + piutang. Liabilitas = hutang + saldo minus/kartu kredit.
Ada **rasio utang terhadap aset** (sehat ≤30%), donat alokasi aset, dan grafik saldo akhir bulan.

### 8.12 Menu → Kalkulator (10 alat)
Isi kolom → **Hitung** → hasil muncul di bawah. Kolom sudah terisi nilai awal yang masuk akal (bisa Anda ubah).
| Alat | Gunanya |
|---|---|
| 🏦 Cicilan Pinjaman/KPR | Cicilan bulanan, total bunga, jadwal 3 bulan pertama; mode **efektif** (bank) atau **flat** (kredit barang) beserta perkiraan bunga efektifnya |
| 📈 Proyeksi Investasi | Nilai akhir dengan setoran awal + bulanan + imbal hasil |
| 🎯 Setoran untuk Target | Berapa menabung per bulan untuk target & waktu tertentu |
| ⏳ Lama Mencapai Target | Estimasi lama (tahun-bulan) |
| 🛟 Dana Darurat | Lajang 6×, menikah 9×, menikah+anak 12× pengeluaran; dibanding saldo Anda |
| 🤲 Zakat | Zakat maal (nisab 85 gram emas, 2,5%) & zakat penghasilan. **Isi harga emas hari ini sendiri** |
| 🎈 Dampak Inflasi | Biaya masa depan & daya beli uang sekarang |
| 🏖️ Dana Pensiun | Dana yang dibutuhkan & setoran bulanan menuju pensiun |
| 🧮 Kemampuan Cicilan | Batas cicilan sehat 30% penghasilan |
| ⚖️ Alokasi 50/30/20 | Pembagian penghasilan ideal |
> Hasil kalkulator adalah **perkiraan**, bukan nasihat keuangan/hukum/zakat resmi.

### 8.13 Menu → Laporan, Lencana, Kategori
- **Laporan:** pilih bulan di header → **Salin laporan** (tempel ke WhatsApp) / **Ekspor CSV** (dibuka di Excel; lokasi file tertera di Cadangan & Data). Di bawah ada tabel setahun.
- **Lencana & Level:** daftar 12 lencana (terbuka/terkunci) dan level Anda.
- **Kategori:** tombol **Kategori** untuk membuat kategori sendiri (pilih jenis, nama, **emoji**, dan kelompok *Kebutuhan/Keinginan/Tabungan* untuk analisis 50/30/20). Ketuk kategori untuk menghapus (hanya bila belum dipakai; beberapa kategori sistem tidak bisa dihapus).

### 8.14 Menu → Cadangan, Pengaturan
**Cadangan (SANGAT DISARANKAN):**
- **Salin data cadangan** → tempel ke WhatsApp/Email/Catatan milik Anda sendiri. Lakukan **seminggu sekali**.
- **Pulihkan:** tempel teks cadangan → *Pulihkan dari cadangan* → konfirmasi. (Mengganti seluruh data!)
- **Hapus semua data** mengosongkan transaksi/akun (nama & pengaturan dipertahankan).
- ⚠️ **Mencopot aplikasi dari HP menghapus datanya.**

**Pengaturan:** nama panggilan, **Mode gelap**, **Sembunyikan saldo**, **Kunci PIN**.
- PIN 4–6 angka. Saat aplikasi dibuka muncul keypad; aplikasi terbuka otomatis begitu PIN benar (atau tekan ✔). Menu punya kartu **Kunci sekarang**.
- ⚠️ **PIN tidak bisa dipulihkan.** Lupa PIN = data tak bisa dibuka kecuali Anda punya teks cadangan.

---

## 9. Memahami angka-angka

**Skor kesehatan keuangan (0–100)** = Menabung 35 + Disiplin anggaran 25 + Dana darurat 25 + Beban hutang 15.
- *Menabung:* (selisih + setoran tabungan) ÷ pemasukan; target ≥20% = nilai penuh.
- *Disiplin anggaran:* proporsi kategori yang tidak melewati batas (tanpa anggaran = nilai tengah).
- *Dana darurat:* (saldo + investasi) ÷ rata-rata pengeluaran 3 bulan; target 6 bulan.
- *Beban hutang:* liabilitas ÷ aset (makin kecil makin baik).
Label: ≥80 *Sangat sehat*, ≥60 *Sehat*, ≥40 *Cukup*, di bawahnya *Perlu perhatian*.

**XP & Level:** XP = catatan manual × 2 + streak × 3 + lencana × 25.
Level: 1 Pemula (0) · 2 Pencatat Rajin (30) · 3 Penabung (100) · 4 Perencana (250) · 5 Ahli Finansial (500) · 6 Master Keuangan (1000) · 7 Legenda Dompet (2000).

**Streak:** hari berturut-turut ada catatan manual (hingga hari ini atau kemarin). Transaksi otomatis tidak dihitung.

**12 Lencana:** 🌱 Langkah Pertama · 🔥 Rajin 7 Hari · 🏅 Konsisten 30 Hari · 💯 Seratus Catatan · 🐝 Hemat Sejati (menabung ≥20% sebulan) · 🎯 Pejuang Anggaran (satu bulan lalu tanpa melewati anggaran) · 🐷 Penabung · 🏆 Target Tercapai · 📈 Investor Pemula · 🕊️ Bebas Hutang · 💎 Sepuluh Juta · 👑 Seratus Juta (kekayaan bersih).

**Wawasan (Beranda):** dihitung otomatis dari data bulan terpilih (proyeksi memakai tren harian bulan berjalan).

---

## 10. Alur kebiasaan yang disarankan

| Kapan | Lakukan |
|---|---|
| Setiap habis bayar/belanja | Catat (10 detik); jaga streak 🔥 |
| Gajian | Catat pemasukan → langsung **Setor** target & bayar cicilan → sisanya baru dibelanjakan |
| Setiap malam (opsional) | Lihat Beranda: wawasan & peringatan anggaran |
| Tiap minggu | **Salin data cadangan** → kirim ke diri sendiri |
| Awal bulan | Lihat **Laporan** bulan lalu + analisis 50/30/20 → sesuaikan **Anggaran** |
| Tiap bulan | **Perbarui nilai** investasi |
| Awal tahun | Tinjau tabel tahunan & target; naikkan setoran bila gaji naik |

---

## 11. Masalah umum dan solusinya

| Gejala | Penyebab | Solusi |
|---|---|---|
| `'python' is not recognized` | Python belum di PATH | Pasang ulang Python, centang **Add python.exe to PATH**; tutup-buka VS Code |
| `'pip' is not recognized` | Idem | `python -m pip install -r requirements.txt` |
| `'flet' is not recognized` | `.venv` belum aktif | `.venv\Scripts\activate` lalu `pip install -r requirements.txt`; atau `python -m flet run src/main.py` |
| `running scripts is disabled` | Kebijakan PowerShell | `Set-ExecutionPolicy -Scope Process Bypass` lalu aktifkan lagi |
| `pip install` lambat/gagal | Internet | Ulangi; coba jaringan lain |
| Jendela tidak muncul | Proses lama | `Ctrl+C`, jalankan lagi |
| `ModuleNotFoundError: data` | Folder salah | Terminal harus berada di folder `keuangan_pribadi`; jalankan `flet run src/main.py` |
| Layar pembuka lama | Normal (±2 detik) | — |
| `flet build apk` minta Flutter/SDK | Normal build pertama | Jawab **Y**, tunggu |
| Error `JAVA_HOME` | JDK 17 belum ada | Pasang Temurin 17, buka terminal baru, `java -version` |
| Error symlink / Developer Mode | Windows | Aktifkan Developer Mode, ulangi |
| Build GitHub ❌ | Berbagai | Klik run → langkah merah → baca 20 baris terakhir; pastikan `.github/workflows/build-apk.yml` & `pyproject.toml` terunggah. Langkah "Jalankan tes logika" gagal = ada berkas rusak |
| APK "tidak terpasang" | Konflik versi | Cadangkan, copot versi lama, pasang ulang, lalu pulihkan |
| Tidak bisa memasang APK | Izin | Lihat 7.2 langkah 3 |
| Saldo tidak sesuai | Saldo awal/transfer | Cek Aset → Akun (saldo awal) dan transaksi Transfer |
| Kartu kredit tampil negatif | Memang begitu | Negatif = tagihan. Bayar dengan Transfer ke kartu |
| Transaksi otomatis ganda? | Tanggal mulai di masa lalu | Susulan dibuat sekali per tanggal; tidak pernah duplikat. Hapus yang tak perlu |
| Data tampak hilang | Berkas rusak | Aplikasi menyimpan salinan `.rusak`; pulihkan dari teks cadangan |
| Lupa PIN | — | Tidak bisa dipulihkan. Hapus data aplikasi (Setelan HP → Aplikasi → Dompetku → Hapus data) lalu pulihkan dari cadangan (PIN tidak ikut bila dimatikan sebelum cadangan dibuat) |

---

## 12. Tanya jawab (FAQ)

**Data saya dikirim ke internet?** Tidak. Semua lokal.
**Bisa dipakai di dua HP?** Tiap HP punya data sendiri. Pindah data: **Salin data cadangan** di HP lama → **Pulihkan** di HP baru.
**Mata uang lain?** Tampilan Rupiah. Ubah fungsi `rp()` di `src/data.py`.
**Gratis?** Ya, semua alat gratis.
**Play Store?** Bisa (`flet build aab`, akun Google Play Developer berbayar sekali). Untuk dibagikan ke teman, APK cukup.
**Apakah kalkulator zakat/pensiun akurat?** Itu perkiraan dengan model sederhana. Untuk keputusan penting, konsultasikan pada ahli/lembaga resmi.
**Kenapa transaksi top up investasi tidak masuk pengeluaran?** Karena uangnya berpindah menjadi aset, bukan hilang.
**Berapa banyak data yang kuat?** Ribuan transaksi tetap lancar untuk pemakaian pribadi.

---

## 13. Struktur proyek & cara mengubah aplikasi

```
keuangan_pribadi/
├─ src/
│  ├─ main.py          ← tampilan, animasi, alur layar
│  ├─ data.py          ← penyimpanan & seluruh perhitungan
│  ├─ kalkulator.py    ← 10 kalkulator keuangan
│  ├─ tema.py          ← warna, gradien, tips, emoji
│  └─ assets/icon.png  ← ikon aplikasi
├─ tes_logika.py       ← tes otomatis perhitungan
├─ tes/                ← tes otomatis tampilan (jalankan_semua.py)
├─ pyproject.toml      ← nama/versi/pengaturan build APK
├─ requirements.txt    ← kebutuhan Python (flet==0.28.3)
├─ jalankan_windows.bat / jalankan_mac_linux.sh
├─ .github/workflows/build-apk.yml   ← build APK otomatis di GitHub
└─ PANDUAN.md          ← file ini
```
**Contoh perubahan**
- **Warna utama:** `src/tema.py` → `PRIMER`, `PRIMER_TERANG`, `PRIMER_GELAP`.
- **Kategori bawaan:** `src/data.py` → `KAT_KELUAR_AWAL` / `KAT_MASUK_AWAL` (hanya untuk data baru; data lama pakai menu Kategori).
- **Tips harian:** `src/tema.py` → `TIPS`.
- **Kecepatan animasi:** `jeda(...)` & `ft.Animation(ms, …)` di `src/main.py`.
- Setelah mengubah kode: simpan (`Ctrl+S`), jalankan `python tes_logika.py`, lalu bangun ulang APK dan naikkan `version`.

Selamat mengatur keuangan, semoga makin tenang dan terencana! 👛✨
