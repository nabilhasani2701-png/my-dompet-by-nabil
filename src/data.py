"""Logika data & perhitungan untuk aplikasi Dompetku (keuangan pribadi).

Modul ini TIDAK bergantung pada tampilan (Flet), sehingga mudah diuji.
Semua data disimpan di satu file JSON (ditulis secara atomik).
"""
import calendar
import csv
import hashlib
import io
import json
import os
import re
import uuid
from datetime import date, datetime, timedelta

NAMA_BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
              "Agustus", "September", "Oktober", "November", "Desember"]
NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
HURUF_HARI = ["S", "S", "R", "K", "J", "S", "M"]

TIPE_AKUN = {
    "tunai": ("Tunai", "💵"), "bank": ("Rekening Bank", "🏦"), "ewallet": ("E-Wallet", "📲"),
    "kartu_kredit": ("Kartu Kredit", "💳"), "tabungan": ("Tabungan/Deposito", "🐖"),
    "lain": ("Lainnya", "👝"),
}
JENIS_INVESTASI = {
    "emas": ("Emas", "🥇"), "saham": ("Saham", "📈"), "reksadana": ("Reksa Dana", "🧺"),
    "kripto": ("Kripto", "🪙"), "sbn": ("Obligasi / SBN", "📜"), "deposito": ("Deposito", "🏛️"),
    "properti": ("Properti", "🏘️"), "lain": ("Lainnya", "💎"),
}
FREKUENSI = {"harian": "Harian", "mingguan": "Mingguan", "bulanan": "Bulanan", "tahunan": "Tahunan"}
JENIS_LABEL = {"masuk": "Pemasukan", "keluar": "Pengeluaran", "transfer": "Transfer"}
KELOMPOK_LABEL = {"kebutuhan": "Kebutuhan", "keinginan": "Keinginan", "tabungan": "Tabungan"}

PALET = ["#F59E0B", "#3B82F6", "#10B981", "#EC4899", "#8B5CF6", "#06B6D4", "#EF4444",
         "#84CC16", "#F97316", "#14B8A6", "#6366F1", "#D946EF"]

KAT_KELUAR_AWAL = [
    ("Makan & Minum", "🍜", "kebutuhan"), ("Belanja Bulanan", "🛒", "kebutuhan"),
    ("Transportasi", "🚗", "kebutuhan"), ("Sewa / KPR & Rumah", "🏠", "kebutuhan"),
    ("Listrik, Air & Internet", "💡", "kebutuhan"), ("Pulsa & Data", "📱", "kebutuhan"),
    ("Cicilan & Hutang", "💳", "kebutuhan"), ("Kesehatan", "🏥", "kebutuhan"),
    ("Pendidikan & Kursus", "🎓", "kebutuhan"), ("Asuransi", "🛡️", "kebutuhan"),
    ("Zakat & Sedekah", "🤲", "kebutuhan"),
    ("Pakaian & Perawatan", "👕", "keinginan"), ("Hiburan & Hobi", "🎮", "keinginan"),
    ("Nongkrong & Jajan", "☕", "keinginan"), ("Langganan Digital", "📺", "keinginan"),
    ("Hadiah & Donasi", "🎁", "keinginan"), ("Liburan", "✈️", "keinginan"),
    ("Tabungan & Investasi", "💰", "tabungan"), ("Lain-lain", "🧾", "keinginan"),
]
KAT_MASUK_AWAL = [
    ("Gaji", "💼", "tabungan"), ("Freelance & Usaha", "🧑‍💻", "tabungan"),
    ("Bonus & THR", "🎉", "tabungan"), ("Hasil Investasi", "📈", "tabungan"),
    ("Hadiah", "🎀", "tabungan"), ("Pelunasan Piutang", "💸", "tabungan"),
    ("Lain-lain", "➕", "tabungan"),
]
# kategori yang dipakai otomatis oleh aplikasi: tidak boleh dihapus
KATEGORI_SISTEM = {"keluar": {"Tabungan & Investasi", "Cicilan & Hutang"}, "masuk": {"Pelunasan Piutang"}}
KATEGORI_TRANSFER = {"nama": "Transfer", "emoji": "🔁", "warna": "#3B82F6", "kelompok": "tabungan"}
KATEGORI_INVESTASI = {"nama": "Investasi", "emoji": "📊", "warna": "#8B5CF6", "kelompok": "tabungan"}


# ---------------------------------------------------------------- util
def rp(angka):
    """Format angka menjadi 'Rp 1.500.000' (negatif: '-Rp 1.500.000')."""
    angka = int(round(angka))
    teks = f"{abs(angka):,}".replace(",", ".")
    return f"-Rp {teks}" if angka < 0 else f"Rp {teks}"


def rp_singkat(angka):
    """1.500.000 -> '1,5 jt', 250.000 -> '250 rb' (untuk grafik & ruang sempit)."""
    a = abs(angka)
    if a >= 1_000_000_000_000:
        t = f"{a / 1_000_000_000_000:.1f} T"
    elif a >= 1_000_000_000:
        t = f"{a / 1_000_000_000:.1f} M"
    elif a >= 1_000_000:
        t = f"{a / 1_000_000:.1f} jt"
    elif a >= 1_000:
        t = f"{a / 1_000:.0f} rb"
    else:
        t = str(int(a))
    t = t.replace(".0 ", " ").replace(".", ",")
    return f"-{t}" if angka < 0 else t


def parse_uang(teks, boleh_nol=False):
    """Ubah teks seperti '1.500.000' atau 'Rp 25000' menjadi int (hanya angka)."""
    digit = re.sub(r"\D", "", str(teks if teks is not None else ""))
    if not digit:
        raise ValueError("Jumlah uang wajib diisi (angka).")
    nilai = int(digit)
    if nilai == 0 and not boleh_nol:
        raise ValueError("Jumlah harus lebih dari 0.")
    return nilai


def parse_angka_desimal(teks, nama="Nilai", boleh_nol=False):
    """Untuk kalkulator: terima '7,5' atau '7.5' -> 7.5 (float)."""
    t = str(teks if teks is not None else "").strip().replace(" ", "")
    if not t:
        raise ValueError(f"{nama} wajib diisi.")
    if "," in t and "." in t:       # 1.500,50 -> 1500.50
        t = t.replace(".", "").replace(",", ".")
    elif "," in t:
        t = t.replace(",", ".")
    elif t.count(".") > 1:          # 1.500.000 -> 1500000
        t = t.replace(".", "")
    try:
        v = float(t)
    except ValueError:
        raise ValueError(f"{nama} harus berupa angka.")
    if v < 0 or (v == 0 and not boleh_nol):
        raise ValueError(f"{nama} harus lebih dari 0.")
    return v


def parse_tanggal(teks):
    """Terima 'HH-BB-TTTT', 'HH/BB/TTTT' atau 'TTTT-BB-HH'. Hasil: 'TTTT-BB-HH'."""
    teks = str(teks if teks is not None else "").strip()
    for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(teks, fmt).date().isoformat()
        except ValueError:
            continue
    raise ValueError("Tanggal tidak valid. Contoh: 25-12-2026")


def tampil_tanggal(iso):
    try:
        return datetime.strptime(iso, "%Y-%m-%d").strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return str(iso)


def tanggal_panjang(iso, hari_ini=None):
    """'2026-12-21' -> 'Hari ini • Senin, 21 Desember 2026'."""
    try:
        d = datetime.strptime(iso, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return str(iso)
    sekarang = hari_ini or date.today()
    awal = {0: "Hari ini • ", 1: "Kemarin • "}.get((sekarang - d).days, "")
    return f"{awal}{NAMA_HARI[d.weekday()]}, {d.day} {NAMA_BULAN[d.month - 1]} {d.year}"


def hari_ini_teks():
    return date.today().strftime("%d-%m-%Y")


def tambah_bulan(d, n, hari=None):
    """Geser tanggal n bulan; hari dijepit ke panjang bulan (31 Jan + 1 bln = 28/29 Feb)."""
    idx = d.year * 12 + (d.month - 1) + n
    y, m = divmod(idx, 12)
    m += 1
    hari = hari or d.day
    return date(y, m, min(hari, calendar.monthrange(y, m)[1]))


def lokasi_data():
    base = os.getenv("FLET_APP_STORAGE_DATA") or os.path.join(os.path.expanduser("~"), ".dompetku")
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, "data_dompetku.json")


def _id():
    return uuid.uuid4().hex[:10]


def _hash_pin(pin):
    return hashlib.sha256(("dk-" + pin).encode()).hexdigest()


def _kat_baru(daftar):
    return [{"nama": n, "emoji": e, "warna": PALET[i % len(PALET)], "kelompok": k}
            for i, (n, e, k) in enumerate(daftar)]


def data_awal():
    return {
        "versi": 2,
        "profil": {"nama": ""},
        "akun": [{"id": _id(), "nama": "Dompet Tunai", "tipe": "tunai", "saldo_awal": 0, "limit": 0}],
        "kategori": {"keluar": _kat_baru(KAT_KELUAR_AWAL), "masuk": _kat_baru(KAT_MASUK_AWAL)},
        "transaksi": [], "anggaran": {}, "target": [], "utang": [], "investasi": [],
        "berulang": [], "badge": [],
        "pengaturan": {"gelap": False, "pin": "", "sembunyi": False},
    }


# ------------------------------------------------------------ lencana
BADGES = [
    ("pertama", "🌱", "Langkah Pertama", "Mencatat transaksi pertama"),
    ("rajin7", "🔥", "Rajin 7 Hari", "Mencatat 7 hari berturut-turut"),
    ("konsisten30", "🏅", "Konsisten 30 Hari", "Mencatat 30 hari berturut-turut"),
    ("seratus", "💯", "Seratus Catatan", "Mencatat 100 transaksi"),
    ("hemat", "🐝", "Hemat Sejati", "Menabung ≥ 20% dari pemasukan dalam satu bulan"),
    ("anggaran", "🎯", "Pejuang Anggaran", "Menutup satu bulan tanpa melewati anggaran"),
    ("penabung", "🐷", "Penabung", "Menyetor ke target tabungan"),
    ("target", "🏆", "Target Tercapai", "Mencapai 100% sebuah target tabungan"),
    ("investor", "📈", "Investor Pemula", "Mencatat investasi pertama"),
    ("bebashutang", "🕊️", "Bebas Hutang", "Melunasi seluruh hutang"),
    ("kekayaan10", "💎", "Sepuluh Juta", "Kekayaan bersih mencapai Rp 10 juta"),
    ("kekayaan100", "👑", "Seratus Juta", "Kekayaan bersih mencapai Rp 100 juta"),
]
LEVEL = [(0, "Pemula"), (30, "Pencatat Rajin"), (100, "Penabung"), (250, "Perencana"),
         (500, "Ahli Finansial"), (1000, "Master Keuangan"), (2000, "Legenda Dompet")]


class Keuangan:
    def __init__(self, path=None, hari_fn=None):
        self.path = path or lokasi_data()
        self.hari = hari_fn or date.today
        self.d = data_awal()
        self.muat()

    # ------------------------------------------------ simpan / muat
    def muat(self):
        if not os.path.exists(self.path):
            return
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                self.d = self._lengkapi(json.load(f))
        except (OSError, ValueError):
            try:
                os.replace(self.path, self.path + ".rusak")
            except OSError:
                pass
            self.d = data_awal()

    @staticmethod
    def _cek_struktur(data):
        if not isinstance(data, dict):
            raise ValueError("Data cadangan tidak dikenali.")
        for k in ("akun", "transaksi", "target", "utang", "investasi", "berulang", "badge"):
            if k in data and not isinstance(data[k], list):
                raise ValueError("Data cadangan tidak valid.")
        for k in ("anggaran", "pengaturan", "profil"):
            if k in data and not isinstance(data[k], dict):
                raise ValueError("Data cadangan tidak valid.")
        kat = data.get("kategori")
        if kat is not None and not (isinstance(kat, dict) and isinstance(kat.get("keluar"), list)
                                    and isinstance(kat.get("masuk"), list)):
            raise ValueError("Data cadangan tidak valid.")
        if "akun" not in data or "transaksi" not in data:
            raise ValueError("Data cadangan tidak dikenali.")
        if not data["akun"]:
            raise ValueError("Data cadangan tidak memiliki akun.")

    @classmethod
    def _lengkapi(cls, data):
        cls._cek_struktur(data)
        dasar = data_awal()
        for k, v in dasar.items():
            data.setdefault(k, v)
        for k, v in dasar["pengaturan"].items():
            data["pengaturan"].setdefault(k, v)
        for k, v in dasar["profil"].items():
            data["profil"].setdefault(k, v)
        return data

    def simpan(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.d, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)

    # ------------------------------------------------ profil
    def set_nama(self, nama):
        self.d["profil"]["nama"] = (nama or "").strip()[:40]
        self.simpan()

    def nama(self):
        return self.d["profil"].get("nama", "")

    # ------------------------------------------------ akun
    def akun(self, akun_id):
        for a in self.d["akun"]:
            if a["id"] == akun_id:
                return a
        return None

    def investasi(self, inv_id):
        for i in self.d["investasi"]:
            if i["id"] == inv_id:
                return i
        return None

    def nama_akun(self, akun_id):
        a = self.akun(akun_id)
        if a:
            return a["nama"]
        i = self.investasi(akun_id)
        return i["nama"] if i else "(dihapus)"

    def _cek_akun_input(self, nama, tipe, saldo_awal, limit):
        nama = (nama or "").strip()
        if not nama:
            raise ValueError("Nama akun wajib diisi.")
        if tipe not in TIPE_AKUN:
            raise ValueError("Tipe akun tidak dikenal.")
        if int(limit) < 0:
            raise ValueError("Limit tidak boleh negatif.")
        return nama

    def tambah_akun(self, nama, tipe, saldo_awal, limit=0):
        nama = self._cek_akun_input(nama, tipe, saldo_awal, limit)
        if any(a["nama"].lower() == nama.lower() for a in self.d["akun"]):
            raise ValueError("Nama akun sudah ada.")
        self.d["akun"].append({"id": _id(), "nama": nama, "tipe": tipe,
                               "saldo_awal": int(saldo_awal), "limit": int(limit)})
        self.simpan()

    def ubah_akun(self, akun_id, nama, tipe, saldo_awal, limit=0):
        a = self.akun(akun_id)
        if not a:
            raise ValueError("Akun tidak ditemukan.")
        nama = self._cek_akun_input(nama, tipe, saldo_awal, limit)
        if any(x["nama"].lower() == nama.lower() and x["id"] != akun_id for x in self.d["akun"]):
            raise ValueError("Nama akun sudah ada.")
        a.update(nama=nama, tipe=tipe, saldo_awal=int(saldo_awal), limit=int(limit))
        self.simpan()

    def akun_dipakai(self, akun_id):
        return (any(t["akun"] == akun_id or t.get("tujuan") == akun_id for t in self.d["transaksi"])
                or any(b["akun"] == akun_id for b in self.d["berulang"]))

    def hapus_akun(self, akun_id):
        if len(self.d["akun"]) <= 1:
            raise ValueError("Minimal harus ada 1 akun.")
        if self.akun_dipakai(akun_id):
            raise ValueError("Akun ini sudah dipakai transaksi/tagihan berulang, tidak bisa dihapus.")
        self.d["akun"] = [a for a in self.d["akun"] if a["id"] != akun_id]
        self.simpan()

    def saldo_akun(self, akun_id):
        a = self.akun(akun_id)
        saldo = a["saldo_awal"] if a else 0
        for t in self.d["transaksi"]:
            j = t["jenis"]
            if j == "masuk" and t["akun"] == akun_id:
                saldo += t["jumlah"]
            elif j == "keluar" and t["akun"] == akun_id:
                saldo -= t["jumlah"]
            elif j == "transfer":
                if t["akun"] == akun_id:
                    saldo -= t["jumlah"]
                if t.get("tujuan") == akun_id:
                    saldo += t["jumlah"]
        return saldo

    def total_saldo(self):
        return sum(self.saldo_akun(a["id"]) for a in self.d["akun"])

    def saldo_pada(self, tanggal_iso):
        """Total saldo semua akun pada akhir tanggal tertentu."""
        total = sum(a["saldo_awal"] for a in self.d["akun"])
        ids = {a["id"] for a in self.d["akun"]}
        for t in self.d["transaksi"]:
            if t["tanggal"] > tanggal_iso:
                continue
            if t["jenis"] == "masuk" and t["akun"] in ids:
                total += t["jumlah"]
            elif t["jenis"] == "keluar" and t["akun"] in ids:
                total -= t["jumlah"]
            elif t["jenis"] == "transfer":
                if t["akun"] in ids:
                    total -= t["jumlah"]
                if t.get("tujuan") in ids:
                    total += t["jumlah"]
        return total

    # ------------------------------------------------ kategori
    def daftar_kategori(self, jenis):
        return self.d["kategori"]["masuk" if jenis == "masuk" else "keluar"]

    def nama_kategori(self, jenis):
        return [k["nama"] for k in self.daftar_kategori(jenis)]

    def info_kategori(self, jenis, nama):
        if jenis == "transfer":
            return KATEGORI_INVESTASI if nama == "Investasi" else KATEGORI_TRANSFER
        for k in self.daftar_kategori(jenis):
            if k["nama"] == nama:
                return k
        return {"nama": nama, "emoji": "🏷️", "warna": "#94A3B8", "kelompok": "keinginan"}

    def tambah_kategori(self, jenis, nama, emoji="🏷️", kelompok="keinginan"):
        nama = (nama or "").strip()
        if jenis not in ("masuk", "keluar"):
            raise ValueError("Jenis kategori tidak valid.")
        if not nama:
            raise ValueError("Nama kategori wajib diisi.")
        if nama.lower() in [k.lower() for k in self.nama_kategori(jenis)]:
            raise ValueError("Kategori sudah ada.")
        if kelompok not in KELOMPOK_LABEL:
            kelompok = "keinginan"
        daftar = self.daftar_kategori(jenis)
        daftar.append({"nama": nama, "emoji": (emoji or "🏷️").strip() or "🏷️",
                       "warna": PALET[len(daftar) % len(PALET)], "kelompok": kelompok})
        self.simpan()

    def hapus_kategori(self, jenis, nama):
        if nama in KATEGORI_SISTEM.get(jenis, set()):
            raise ValueError("Kategori ini dipakai otomatis oleh aplikasi, tidak bisa dihapus.")
        if (any(t["jenis"] == jenis and t["kategori"] == nama for t in self.d["transaksi"])
                or any(b["jenis"] == jenis and b["kategori"] == nama for b in self.d["berulang"])):
            raise ValueError("Kategori sudah dipakai transaksi/tagihan berulang, tidak bisa dihapus.")
        daftar = self.daftar_kategori(jenis)
        if len(daftar) <= 1:
            raise ValueError("Minimal harus ada 1 kategori.")
        self.d["kategori"]["masuk" if jenis == "masuk" else "keluar"] = [k for k in daftar if k["nama"] != nama]
        if jenis == "keluar":
            self.d["anggaran"].pop(nama, None)
        self.simpan()

    # ------------------------------------------------ transaksi
    def _validasi_transaksi(self, jenis, tanggal, jumlah, akun_id, kategori, tujuan):
        if jenis not in JENIS_LABEL:
            raise ValueError("Jenis transaksi tidak valid.")
        try:
            if int(jumlah) <= 0:
                raise ValueError
        except (TypeError, ValueError):
            raise ValueError("Jumlah harus lebih dari 0.")
        try:
            date.fromisoformat(tanggal)
        except (TypeError, ValueError):
            raise ValueError("Tanggal tidak valid.")
        if not self.akun(akun_id):
            raise ValueError("Pilih akun.")
        if jenis == "transfer":
            if not self.akun(tujuan):
                raise ValueError("Pilih akun tujuan.")
            if tujuan == akun_id:
                raise ValueError("Akun asal dan tujuan tidak boleh sama.")
        elif kategori not in self.nama_kategori(jenis):
            raise ValueError("Pilih kategori.")

    def tambah_transaksi(self, jenis, tanggal, jumlah, akun_id, kategori="", catatan="",
                         tujuan=None, otomatis=False, berulang_id=None, simpan=True):
        self._validasi_transaksi(jenis, tanggal, jumlah, akun_id, kategori, tujuan)
        t = {"id": _id(), "dibuat": datetime.now().isoformat(), "jenis": jenis, "tanggal": tanggal,
             "jumlah": int(jumlah), "akun": akun_id, "tujuan": tujuan if jenis == "transfer" else None,
             "kategori": "Transfer" if jenis == "transfer" else kategori,
             "catatan": (catatan or "").strip()}
        if otomatis:
            t["otomatis"] = True
            t["berulang_id"] = berulang_id
        self.d["transaksi"].append(t)
        if simpan:
            self.simpan()
        return t

    def transaksi_bisa_diubah(self, t):
        """Transfer ke/dari investasi dibuat lewat menu Investasi, tidak lewat formulir."""
        return bool(self.akun(t["akun"])) and (t["jenis"] != "transfer" or bool(self.akun(t.get("tujuan"))))

    def ubah_transaksi(self, trx_id, jenis, tanggal, jumlah, akun_id, kategori="", catatan="", tujuan=None):
        target = next((t for t in self.d["transaksi"] if t["id"] == trx_id), None)
        if target is None:
            raise ValueError("Transaksi tidak ditemukan.")
        self._validasi_transaksi(jenis, tanggal, jumlah, akun_id, kategori, tujuan)
        target.update(jenis=jenis, tanggal=tanggal, jumlah=int(jumlah), akun=akun_id,
                      tujuan=tujuan if jenis == "transfer" else None,
                      kategori="Transfer" if jenis == "transfer" else kategori,
                      catatan=(catatan or "").strip())
        self.simpan()

    def hapus_transaksi(self, trx_id):
        self.d["transaksi"] = [t for t in self.d["transaksi"] if t["id"] != trx_id]
        self.simpan()

    def transaksi_bulan(self, tahun, bulan, jenis=None):
        awalan = f"{tahun:04d}-{bulan:02d}"
        hasil = [t for t in self.d["transaksi"]
                 if t["tanggal"].startswith(awalan) and (jenis is None or t["jenis"] == jenis)]
        hasil.sort(key=lambda t: (t["tanggal"], t.get("dibuat", "")), reverse=True)
        return hasil

    # ------------------------------------------------ ringkasan
    def ringkasan(self, tahun, bulan):
        masuk = keluar = 0
        per_kat, per_kat_masuk = {}, {}
        per_kelompok = {"kebutuhan": 0, "keinginan": 0, "tabungan": 0}
        for t in self.transaksi_bulan(tahun, bulan):
            if t["jenis"] == "masuk":
                masuk += t["jumlah"]
                per_kat_masuk[t["kategori"]] = per_kat_masuk.get(t["kategori"], 0) + t["jumlah"]
            elif t["jenis"] == "keluar":
                keluar += t["jumlah"]
                per_kat[t["kategori"]] = per_kat.get(t["kategori"], 0) + t["jumlah"]
                kel = self.info_kategori("keluar", t["kategori"]).get("kelompok", "keinginan")
                per_kelompok[kel if kel in per_kelompok else "keinginan"] += t["jumlah"]
        tabungan = max(per_kelompok["tabungan"], 0)
        return {"masuk": masuk, "keluar": keluar, "selisih": masuk - keluar,
                "menabung": (masuk - keluar) + tabungan,
                "per_kategori": dict(sorted(per_kat.items(), key=lambda x: -x[1])),
                "per_kategori_masuk": dict(sorted(per_kat_masuk.items(), key=lambda x: -x[1])),
                "per_kelompok": per_kelompok}

    def ringkasan_tahun(self, tahun):
        hasil = []
        for b in range(1, 13):
            r = self.ringkasan(tahun, b)
            hasil.append((b, r["masuk"], r["keluar"]))
        return hasil

    def tren_bulan(self, tahun, bulan, n=6):
        hasil, y, m = [], tahun, bulan
        for _ in range(n):
            r = self.ringkasan(y, m)
            hasil.append((NAMA_BULAN[m - 1][:3], r["masuk"], r["keluar"]))
            m -= 1
            if m == 0:
                m, y = 12, y - 1
        return hasil[::-1]

    def tren_saldo(self, tahun, bulan, n=6):
        """Saldo total akhir tiap bulan (untuk n bulan terakhir)."""
        hasil, y, m = [], tahun, bulan
        for _ in range(n):
            akhir = date(y, m, calendar.monthrange(y, m)[1])
            batas = min(akhir, self.hari())
            hasil.append((NAMA_BULAN[m - 1][:3], self.saldo_pada(batas.isoformat())))
            m -= 1
            if m == 0:
                m, y = 12, y - 1
        return hasil[::-1]

    def rata_pengeluaran(self, tahun, bulan, n=3):
        nilai, y, m = [], tahun, bulan
        for _ in range(n):
            k = self.ringkasan(y, m)["keluar"]
            if k > 0:
                nilai.append(k)
            m -= 1
            if m == 0:
                m, y = 12, y - 1
        return int(sum(nilai) / len(nilai)) if nilai else 0

    def analisis_503020(self, tahun, bulan):
        r = self.ringkasan(tahun, bulan)
        masuk = r["masuk"]
        kebutuhan = r["per_kelompok"]["kebutuhan"]
        keinginan = r["per_kelompok"]["keinginan"]
        tabungan = masuk - kebutuhan - keinginan
        persen = (lambda x: x / masuk * 100) if masuk > 0 else (lambda x: 0.0)
        return {"masuk": masuk, "kebutuhan": kebutuhan, "keinginan": keinginan, "tabungan": tabungan,
                "p_kebutuhan": persen(kebutuhan), "p_keinginan": persen(keinginan), "p_tabungan": persen(tabungan),
                "ideal": {"kebutuhan": masuk * 0.5, "keinginan": masuk * 0.3, "tabungan": masuk * 0.2}}

    # ------------------------------------------------ anggaran
    def set_anggaran(self, kategori, batas):
        if kategori not in self.nama_kategori("keluar"):
            raise ValueError("Pilih kategori pengeluaran.")
        if int(batas) <= 0:
            self.d["anggaran"].pop(kategori, None)
        else:
            self.d["anggaran"][kategori] = int(batas)
        self.simpan()

    def status_anggaran(self, tahun, bulan):
        terpakai = self.ringkasan(tahun, bulan)["per_kategori"]
        hasil = []
        for kat, batas in self.d["anggaran"].items():
            pakai = terpakai.get(kat, 0)
            hasil.append({"kategori": kat, "batas": batas, "terpakai": pakai, "sisa": batas - pakai,
                          "persen": pakai / batas if batas else 0.0})
        hasil.sort(key=lambda x: -x["persen"])
        return hasil

    # ------------------------------------------------ target tabungan
    def target(self, tid):
        return next((x for x in self.d["target"] if x["id"] == tid), None)

    def tambah_target(self, nama, jumlah_target, tenggat="", emoji="🎯", terkumpul=0):
        nama = (nama or "").strip()
        if not nama:
            raise ValueError("Nama target wajib diisi.")
        if int(jumlah_target) <= 0:
            raise ValueError("Jumlah target harus lebih dari 0.")
        self.d["target"].append({"id": _id(), "nama": nama, "emoji": emoji or "🎯",
                                 "target": int(jumlah_target), "terkumpul": int(terkumpul), "tenggat": tenggat})
        self.simpan()

    def ubah_target(self, tid, nama, jumlah_target, tenggat="", emoji="🎯"):
        x = self.target(tid)
        if not x:
            raise ValueError("Target tidak ditemukan.")
        if not (nama or "").strip():
            raise ValueError("Nama target wajib diisi.")
        if int(jumlah_target) <= 0:
            raise ValueError("Jumlah target harus lebih dari 0.")
        x.update(nama=nama.strip(), target=int(jumlah_target), tenggat=tenggat, emoji=emoji or "🎯")
        self.simpan()

    def hapus_target(self, tid):
        self.d["target"] = [x for x in self.d["target"] if x["id"] != tid]
        self.simpan()

    def setor_target(self, tid, jumlah, tanggal, akun_id=""):
        """Tambah setoran. Jika akun_id diisi, saldo akun berkurang (pengeluaran 'Tabungan & Investasi')."""
        x = self.target(tid)
        if not x:
            raise ValueError("Target tidak ditemukan.")
        if int(jumlah) <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")
        if akun_id:
            self.tambah_transaksi("keluar", tanggal, jumlah, akun_id, "Tabungan & Investasi",
                                  f"Setoran target: {x['nama']}", simpan=False)
        x["terkumpul"] += int(jumlah)
        self.simpan()

    def tarik_target(self, tid, jumlah):
        x = self.target(tid)
        if not x:
            raise ValueError("Target tidak ditemukan.")
        if int(jumlah) <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")
        if int(jumlah) > x["terkumpul"]:
            raise ValueError(f"Melebihi dana terkumpul ({rp(x['terkumpul'])}).")
        x["terkumpul"] -= int(jumlah)
        self.simpan()

    # ------------------------------------------------ hutang & piutang
    def utang(self, uid):
        return next((u for u in self.d["utang"] if u["id"] == uid), None)

    def tambah_utang(self, jenis, nama, total, jatuh_tempo="", catatan=""):
        if jenis not in ("hutang", "piutang"):
            raise ValueError("Jenis tidak valid.")
        if not (nama or "").strip():
            raise ValueError("Nama pihak wajib diisi.")
        if int(total) <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")
        self.d["utang"].append({"id": _id(), "jenis": jenis, "nama": nama.strip(), "total": int(total),
                                "dibayar": 0, "jatuh_tempo": jatuh_tempo, "catatan": (catatan or "").strip()})
        self.simpan()

    def hapus_utang(self, uid):
        self.d["utang"] = [u for u in self.d["utang"] if u["id"] != uid]
        self.simpan()

    def bayar_utang(self, uid, jumlah, tanggal, akun_id=""):
        u = self.utang(uid)
        if not u:
            raise ValueError("Catatan tidak ditemukan.")
        jumlah = int(jumlah)
        if jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")
        sisa = u["total"] - u["dibayar"]
        if jumlah > sisa:
            raise ValueError(f"Melebihi sisa ({rp(sisa)}).")
        if akun_id:   # validasi + buat transaksi dulu; bila gagal, data utang tidak berubah
            if u["jenis"] == "hutang":
                self.tambah_transaksi("keluar", tanggal, jumlah, akun_id, "Cicilan & Hutang",
                                      f"Bayar hutang: {u['nama']}", simpan=False)
            else:
                self.tambah_transaksi("masuk", tanggal, jumlah, akun_id, "Pelunasan Piutang",
                                      f"Terima dari: {u['nama']}", simpan=False)
        u["dibayar"] += jumlah
        self.simpan()

    def total_utang(self):
        hutang = sum(u["total"] - u["dibayar"] for u in self.d["utang"] if u["jenis"] == "hutang")
        piutang = sum(u["total"] - u["dibayar"] for u in self.d["utang"] if u["jenis"] == "piutang")
        return hutang, piutang

    # ------------------------------------------------ investasi
    def _cek_investasi_input(self, nama, jenis, modal, nilai):
        if not (nama or "").strip():
            raise ValueError("Nama investasi wajib diisi.")
        if jenis not in JENIS_INVESTASI:
            raise ValueError("Jenis investasi tidak dikenal.")
        if int(modal) < 0 or int(nilai) < 0:
            raise ValueError("Nilai tidak boleh negatif.")
        if int(nilai) == 0 and int(modal) == 0:
            raise ValueError("Isi modal atau nilai sekarang.")

    def tambah_investasi(self, nama, jenis, modal, nilai):
        self._cek_investasi_input(nama, jenis, modal, nilai)
        self.d["investasi"].append({"id": _id(), "nama": nama.strip(), "jenis": jenis, "modal": int(modal),
                                    "nilai": int(nilai), "riwayat": [[self.hari().isoformat(), int(nilai)]]})
        self.simpan()

    def ubah_investasi(self, inv_id, nama, jenis, modal):
        i = self.investasi(inv_id)
        if not i:
            raise ValueError("Investasi tidak ditemukan.")
        self._cek_investasi_input(nama, jenis, modal, i["nilai"] or 1)
        i.update(nama=nama.strip(), jenis=jenis, modal=int(modal))
        self.simpan()

    def perbarui_nilai(self, inv_id, nilai, tanggal=None):
        i = self.investasi(inv_id)
        if not i:
            raise ValueError("Investasi tidak ditemukan.")
        if int(nilai) < 0:
            raise ValueError("Nilai tidak boleh negatif.")
        i["nilai"] = int(nilai)
        i.setdefault("riwayat", []).append([tanggal or self.hari().isoformat(), int(nilai)])
        i["riwayat"] = i["riwayat"][-60:]
        self.simpan()

    def topup_investasi(self, inv_id, jumlah, tanggal, akun_id=""):
        i = self.investasi(inv_id)
        if not i:
            raise ValueError("Investasi tidak ditemukan.")
        jumlah = int(jumlah)
        if jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")
        if akun_id:
            self._transfer_investasi(akun_id, inv_id, jumlah, tanggal, f"Top up investasi: {i['nama']}", ke_investasi=True)
        i["modal"] += jumlah
        i["nilai"] += jumlah
        i.setdefault("riwayat", []).append([tanggal, i["nilai"]])
        self.simpan()

    def cairkan_investasi(self, inv_id, jumlah, tanggal, akun_id=""):
        i = self.investasi(inv_id)
        if not i:
            raise ValueError("Investasi tidak ditemukan.")
        jumlah = int(jumlah)
        if jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")
        if jumlah > i["nilai"]:
            raise ValueError(f"Melebihi nilai investasi ({rp(i['nilai'])}).")
        if akun_id:
            self._transfer_investasi(akun_id, inv_id, jumlah, tanggal, f"Pencairan investasi: {i['nama']}", ke_investasi=False)
        sisa_nilai = i["nilai"] - jumlah
        i["modal"] = int(round(i["modal"] * sisa_nilai / i["nilai"])) if i["nilai"] else 0
        i["nilai"] = sisa_nilai
        i.setdefault("riwayat", []).append([tanggal, i["nilai"]])
        self.simpan()

    def _transfer_investasi(self, akun_id, inv_id, jumlah, tanggal, catatan, ke_investasi):
        if not self.akun(akun_id):
            raise ValueError("Pilih akun.")
        try:
            date.fromisoformat(tanggal)
        except (TypeError, ValueError):
            raise ValueError("Tanggal tidak valid.")
        t = {"id": _id(), "dibuat": datetime.now().isoformat(), "jenis": "transfer", "tanggal": tanggal,
             "jumlah": int(jumlah), "akun": akun_id if ke_investasi else inv_id,
             "tujuan": inv_id if ke_investasi else akun_id, "kategori": "Investasi", "catatan": catatan}
        self.d["transaksi"].append(t)

    def hapus_investasi(self, inv_id):
        self.d["investasi"] = [i for i in self.d["investasi"] if i["id"] != inv_id]
        self.simpan()

    def total_investasi(self):
        return sum(i["nilai"] for i in self.d["investasi"])

    def total_modal_investasi(self):
        return sum(i["modal"] for i in self.d["investasi"])

    # ------------------------------------------------ kekayaan bersih
    def kekayaan(self):
        akun_positif = kartu = 0
        for a in self.d["akun"]:
            s = self.saldo_akun(a["id"])
            if s >= 0:
                akun_positif += s
            else:
                kartu += -s
        investasi = self.total_investasi()
        hutang, piutang = self.total_utang()
        aset = akun_positif + investasi + piutang
        liabilitas = hutang + kartu
        return {"aset": aset, "liabilitas": liabilitas, "bersih": aset - liabilitas,
                "akun": akun_positif, "investasi": investasi, "piutang": piutang,
                "hutang": hutang, "kartu": kartu}

    # ------------------------------------------------ transaksi berulang
    def berulang(self, bid):
        return next((b for b in self.d["berulang"] if b["id"] == bid), None)

    def tambah_berulang(self, nama, jenis, jumlah, akun_id, kategori, frekuensi, mulai):
        if not (nama or "").strip():
            raise ValueError("Nama wajib diisi.")
        if jenis not in ("masuk", "keluar"):
            raise ValueError("Jenis harus pemasukan atau pengeluaran.")
        if int(jumlah) <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")
        if frekuensi not in FREKUENSI:
            raise ValueError("Frekuensi tidak valid.")
        if not self.akun(akun_id):
            raise ValueError("Pilih akun.")
        if kategori not in self.nama_kategori(jenis):
            raise ValueError("Pilih kategori.")
        try:
            date.fromisoformat(mulai)
        except (TypeError, ValueError):
            raise ValueError("Tanggal mulai tidak valid.")
        self.d["berulang"].append({"id": _id(), "nama": nama.strip(), "jenis": jenis, "jumlah": int(jumlah),
                                   "akun": akun_id, "kategori": kategori, "frekuensi": frekuensi,
                                   "mulai": mulai, "n": 0, "aktif": True})
        self.simpan()

    def hapus_berulang(self, bid):
        self.d["berulang"] = [b for b in self.d["berulang"] if b["id"] != bid]
        self.simpan()

    def set_berulang_aktif(self, bid, aktif):
        b = self.berulang(bid)
        if b:
            b["aktif"] = bool(aktif)
            self.simpan()

    @staticmethod
    def kejadian(item, n):
        """Tanggal kejadian ke-n (mulai dari 0) sebuah transaksi berulang."""
        mulai = date.fromisoformat(item["mulai"])
        f = item["frekuensi"]
        if f == "harian":
            return mulai + timedelta(days=n)
        if f == "mingguan":
            return mulai + timedelta(weeks=n)
        if f == "bulanan":
            return tambah_bulan(mulai, n, mulai.day)
        return tambah_bulan(mulai, 12 * n, mulai.day)

    def berikutnya(self, item):
        return self.kejadian(item, item.get("n", 0))

    def proses_berulang(self, batas_per_item=400):
        """Buat transaksi otomatis untuk semua kejadian yang sudah jatuh tempo. Mengembalikan jumlahnya."""
        hari = self.hari()
        dibuat = 0
        for b in self.d["berulang"]:
            if not b.get("aktif", True):
                continue
            if not self.akun(b["akun"]) or b["kategori"] not in self.nama_kategori(b["jenis"]):
                continue
            hitung = 0
            while hitung < batas_per_item:
                tgl = self.berikutnya(b)
                if tgl > hari:
                    break
                self.tambah_transaksi(b["jenis"], tgl.isoformat(), b["jumlah"], b["akun"], b["kategori"],
                                      b["nama"], otomatis=True, berulang_id=b["id"], simpan=False)
                b["n"] = b.get("n", 0) + 1
                hitung += 1
                dibuat += 1
        if dibuat:
            self.simpan()
        return dibuat

    def tagihan_mendatang(self, hari_ke_depan=14):
        """[(tanggal, item)] untuk transaksi berulang aktif yang jatuh tempo dalam n hari."""
        hari = self.hari()
        batas = hari + timedelta(days=hari_ke_depan)
        hasil = []
        for b in self.d["berulang"]:
            if b.get("aktif", True):
                tgl = self.berikutnya(b)
                if hari <= tgl <= batas:
                    hasil.append((tgl, b))
        hasil.sort(key=lambda x: x[0])
        return hasil

    # ------------------------------------------------ kesehatan & wawasan
    def skor_kesehatan(self, tahun, bulan):
        """Skor 0-100: menabung (35) + disiplin anggaran (25) + dana darurat (25) + beban hutang (15)."""
        r = self.ringkasan(tahun, bulan)
        if r["masuk"] == 0 and r["keluar"] == 0:
            return None
        if r["masuk"] > 0:
            rasio = r["menabung"] / r["masuk"]
            p1 = max(0.0, min(rasio / 0.2, 1.0)) * 35
        else:
            rasio, p1 = None, 0.0
        status = self.status_anggaran(tahun, bulan)
        if status:
            lewat = sum(1 for x in status if x["persen"] > 1) / len(status)
            p2 = (1 - lewat) * 25
        else:
            p2 = 12.5
        rata = self.rata_pengeluaran(tahun, bulan)
        if rata > 0:
            bulan_dana = max(self.total_saldo() + self.total_investasi(), 0) / rata
            p3 = min(bulan_dana / 6, 1.0) * 25
        else:
            bulan_dana, p3 = None, 12.5
        k = self.kekayaan()
        if k["liabilitas"] <= 0:
            p4 = 15.0
        else:
            p4 = (1 - min(k["liabilitas"] / max(k["aset"], 1), 1.0)) * 15
        skor = int(round(p1 + p2 + p3 + p4))
        label = ("Sangat sehat" if skor >= 80 else "Sehat" if skor >= 60 else "Cukup" if skor >= 40
                 else "Perlu perhatian")
        return {"skor": skor, "label": label, "rasio": rasio, "bulan_dana": bulan_dana,
                "p1": p1, "p2": p2, "p3": p3, "p4": p4}

    def wawasan(self, tahun, bulan):
        """Daftar wawasan otomatis: [{'emoji','judul','teks','nada'}] (nada: baik/netral/waspada)."""
        hasil = []
        r = self.ringkasan(tahun, bulan)
        hari = self.hari()
        bulan_ini = (hari.year, hari.month) == (tahun, bulan)
        hari_bulan = calendar.monthrange(tahun, bulan)[1]
        berjalan = hari.day if bulan_ini else hari_bulan
        if r["keluar"] > 0:
            hasil.append({"emoji": "📅", "judul": "Rata-rata harian",
                          "teks": f"Anda mengeluarkan ±{rp(r['keluar'] / max(berjalan, 1))} per hari.", "nada": "netral"})
            top = next(iter(r["per_kategori"].items()))
            hasil.append({"emoji": "🥇", "judul": "Pengeluaran terbesar",
                          "teks": f"{top[0]} menyedot {top[1] / r['keluar'] * 100:.0f}% ({rp(top[1])}).", "nada": "netral"})
        if bulan_ini and r["keluar"] > 0 and berjalan >= 3:
            proy = r["keluar"] / berjalan * hari_bulan
            if r["masuk"] > 0 and proy > r["masuk"]:
                hasil.append({"emoji": "🚨", "judul": "Proyeksi bulan ini",
                              "teks": f"Jika pola ini berlanjut, pengeluaran ±{rp(proy)} melebihi pemasukan {rp(r['masuk'])}.",
                              "nada": "waspada"})
            else:
                hasil.append({"emoji": "🔮", "judul": "Proyeksi bulan ini",
                              "teks": f"Pengeluaran akhir bulan diperkirakan ±{rp(proy)}.", "nada": "netral"})
        # batas harian aman
        sisa_hari = hari_bulan - berjalan + 1 if bulan_ini else 0
        if bulan_ini and sisa_hari >= 1:
            status = self.status_anggaran(tahun, bulan)
            if status:
                sisa = sum(x["batas"] for x in status) - sum(x["terpakai"] for x in status)
            else:
                sisa = r["selisih"]
            if sisa > 0:
                hasil.append({"emoji": "🛟", "judul": "Batas harian aman",
                              "teks": f"Sisa {rp(sisa)} untuk {sisa_hari} hari: ±{rp(sisa / sisa_hari)} per hari.", "nada": "baik"})
            elif status or r["masuk"] > 0:
                hasil.append({"emoji": "⛔", "judul": "Sisa dana habis",
                              "teks": "Anggaran/pemasukan bulan ini sudah terpakai. Tahan pengeluaran non-esensial.", "nada": "waspada"})
        # perubahan vs bulan lalu
        pm, py = (bulan - 1, tahun) if bulan > 1 else (12, tahun - 1)
        lalu = self.ringkasan(py, pm)["per_kategori"]
        naik = [(k, v, lalu[k]) for k, v in r["per_kategori"].items()
                if lalu.get(k, 0) > 0 and v - lalu[k] >= 50_000 and v >= lalu[k] * 1.3]
        if naik:
            k, v, lv = max(naik, key=lambda x: x[1] - x[2])
            hasil.append({"emoji": "📈", "judul": "Naik dibanding bulan lalu",
                          "teks": f"{k} naik {(v - lv) / lv * 100:.0f}% (dari {rp(lv)} menjadi {rp(v)}).", "nada": "waspada"})
        if r["masuk"] > 0:
            rasio = r["menabung"] / r["masuk"]
            if rasio >= 0.2:
                hasil.append({"emoji": "🌟", "judul": "Menabung",
                              "teks": f"Hebat! {rasio * 100:.0f}% pemasukan berhasil disisihkan (target ≥ 20%).", "nada": "baik"})
            elif rasio >= 0:
                hasil.append({"emoji": "💡", "judul": "Menabung",
                              "teks": f"Baru {rasio * 100:.0f}% yang disisihkan. Coba naikkan ke 20%.", "nada": "netral"})
            else:
                hasil.append({"emoji": "⚠️", "judul": "Defisit",
                              "teks": f"Pengeluaran melebihi pemasukan sebesar {rp(-r['selisih'])}.", "nada": "waspada"})
        return hasil[:6]

    # ------------------------------------------------ gamifikasi
    def _tanggal_catatan(self):
        return {t["tanggal"] for t in self.d["transaksi"] if not t.get("otomatis")}

    def streak(self):
        """Jumlah hari berturut-turut (sampai hari ini atau kemarin) yang ada catatan manual."""
        ada = self._tanggal_catatan()
        d = self.hari()
        if d.isoformat() not in ada:
            d -= timedelta(days=1)
        n = 0
        while d.isoformat() in ada:
            n += 1
            d -= timedelta(days=1)
        return n

    def streak_terbaik(self):
        tgl = sorted(date.fromisoformat(x) for x in self._tanggal_catatan())
        best = cur = 0
        prev = None
        for d in tgl:
            cur = cur + 1 if prev and (d - prev).days == 1 else 1
            best = max(best, cur)
            prev = d
        return best

    def pekan_terakhir(self):
        """7 hari terakhir (lama -> baru): [(tanggal, huruf_hari, sudah_mencatat)]."""
        ada = self._tanggal_catatan()
        hari = self.hari()
        hasil = []
        for i in range(6, -1, -1):
            d = hari - timedelta(days=i)
            hasil.append((d, HURUF_HARI[d.weekday()], d.isoformat() in ada))
        return hasil

    def _bulan_ada_data(self):
        return sorted({(int(t["tanggal"][:4]), int(t["tanggal"][5:7])) for t in self.d["transaksi"]})

    def _syarat_badge(self, kode):
        tr = self.d["transaksi"]
        if kode == "pertama":
            return len(tr) > 0
        if kode == "rajin7":
            return self.streak_terbaik() >= 7
        if kode == "konsisten30":
            return self.streak_terbaik() >= 30
        if kode == "seratus":
            return len([t for t in tr if not t.get("otomatis")]) >= 100
        if kode == "hemat":
            for y, m in self._bulan_ada_data():
                r = self.ringkasan(y, m)
                if r["masuk"] > 0 and r["menabung"] / r["masuk"] >= 0.2:
                    return True
            return False
        if kode == "anggaran":
            hari = self.hari()
            for y, m in self._bulan_ada_data():
                if (y, m) >= (hari.year, hari.month):
                    continue
                st = [x for x in self.status_anggaran(y, m)]
                if st and any(x["terpakai"] > 0 for x in st) and all(x["persen"] <= 1 for x in st):
                    return True
            return False
        if kode == "penabung":
            return any(x["terkumpul"] > 0 for x in self.d["target"])
        if kode == "target":
            return any(x["terkumpul"] >= x["target"] for x in self.d["target"])
        if kode == "investor":
            return len(self.d["investasi"]) > 0
        if kode == "bebashutang":
            h = [u for u in self.d["utang"] if u["jenis"] == "hutang"]
            return bool(h) and all(u["dibayar"] >= u["total"] for u in h)
        if kode == "kekayaan10":
            return self.kekayaan()["bersih"] >= 10_000_000
        if kode == "kekayaan100":
            return self.kekayaan()["bersih"] >= 100_000_000
        return False

    def cek_badge(self):
        """Periksa lencana baru. Mengembalikan daftar lencana yang baru terbuka (dict)."""
        baru = []
        for kode, emoji, nama, deskripsi in BADGES:
            if kode not in self.d["badge"] and self._syarat_badge(kode):
                self.d["badge"].append(kode)
                baru.append({"kode": kode, "emoji": emoji, "nama": nama, "deskripsi": deskripsi})
        if baru:
            self.simpan()
        return baru

    def level(self):
        manual = len([t for t in self.d["transaksi"] if not t.get("otomatis")])
        xp = manual * 2 + self.streak() * 3 + len(self.d["badge"]) * 25
        idx = max(i for i, (batas, _) in enumerate(LEVEL) if xp >= batas)
        ini = LEVEL[idx][0]
        berikut = LEVEL[idx + 1][0] if idx + 1 < len(LEVEL) else None
        progres = 1.0 if berikut is None else (xp - ini) / (berikut - ini)
        return {"level": idx + 1, "nama": LEVEL[idx][1], "xp": xp, "berikut": berikut, "progres": progres}

    # ------------------------------------------------ laporan & ekspor
    def laporan_teks(self, tahun, bulan):
        r = self.ringkasan(tahun, bulan)
        k = self.kekayaan()
        baris = [f"LAPORAN KEUANGAN PRIBADI - {NAMA_BULAN[bulan - 1]} {tahun}", "=" * 40,
                 f"Pemasukan   : {rp(r['masuk'])}", f"Pengeluaran : {rp(r['keluar'])}",
                 f"Selisih     : {rp(r['selisih'])}"]
        if r["masuk"] > 0:
            baris.append(f"Rasio tabung: {r['menabung'] / r['masuk'] * 100:.0f}% dari pemasukan")
        if r["per_kategori_masuk"]:
            baris += ["", "PEMASUKAN PER KATEGORI"] + [f"- {n}: {rp(v)}" for n, v in r["per_kategori_masuk"].items()]
        if r["per_kategori"]:
            baris += ["", "PENGELUARAN PER KATEGORI"]
            for n, v in r["per_kategori"].items():
                baris.append(f"- {n}: {rp(v)} ({v / r['keluar'] * 100:.0f}%)")
        a = self.analisis_503020(tahun, bulan)
        if a["masuk"] > 0:
            baris += ["", "ANALISIS 50/30/20",
                      f"- Kebutuhan : {a['p_kebutuhan']:.0f}% (ideal 50%)",
                      f"- Keinginan : {a['p_keinginan']:.0f}% (ideal 30%)",
                      f"- Tabungan  : {a['p_tabungan']:.0f}% (ideal 20%)"]
        status = self.status_anggaran(tahun, bulan)
        if status:
            baris += ["", "ANGGARAN"]
            for s in status:
                baris.append(f"- {s['kategori']}: {rp(s['terpakai'])} / {rp(s['batas'])} [{'LEWAT' if s['sisa'] < 0 else 'aman'}]")
        baris += ["", "SALDO AKUN"] + [f"- {x['nama']}: {rp(self.saldo_akun(x['id']))}" for x in self.d["akun"]]
        if self.d["investasi"]:
            baris += ["", "INVESTASI"]
            for i in self.d["investasi"]:
                baris.append(f"- {i['nama']}: {rp(i['nilai'])} (modal {rp(i['modal'])}, {rp(i['nilai'] - i['modal'])})")
        baris += ["", "KEKAYAAN BERSIH", f"- Aset       : {rp(k['aset'])}", f"- Liabilitas : {rp(k['liabilitas'])}",
                  f"- Bersih     : {rp(k['bersih'])}"]
        return "\n".join(baris)

    def csv_teks(self, tahun=None, bulan=None):
        out = io.StringIO()
        w = csv.writer(out, delimiter=";")
        w.writerow(["Tanggal", "Jenis", "Kategori", "Jumlah", "Akun", "Akun Tujuan", "Catatan", "Otomatis"])
        data = (self.transaksi_bulan(tahun, bulan) if tahun and bulan
                else sorted(self.d["transaksi"], key=lambda t: t["tanggal"]))
        for t in data:
            w.writerow([t["tanggal"], JENIS_LABEL[t["jenis"]], t["kategori"], t["jumlah"], self.nama_akun(t["akun"]),
                        self.nama_akun(t["tujuan"]) if t.get("tujuan") else "", t.get("catatan", ""),
                        "ya" if t.get("otomatis") else ""])
        return out.getvalue()

    def ekspor_csv_file(self, tahun=None, bulan=None):
        folder = os.path.dirname(self.path)
        nama = "transaksi_%s.csv" % (f"{tahun}-{bulan:02d}" if tahun and bulan else "semua")
        path = os.path.join(folder, nama)
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            f.write(self.csv_teks(tahun, bulan))
        return path

    def ekspor_json(self):
        return json.dumps(self.d, ensure_ascii=False)

    def impor_json(self, teks):
        try:
            data = json.loads(teks)
        except (ValueError, TypeError):
            raise ValueError("Teks cadangan tidak valid (bukan JSON).")
        self.d = self._lengkapi(data)
        self.simpan()

    def reset(self):
        pengaturan = self.d["pengaturan"]
        profil = self.d["profil"]
        self.d = data_awal()
        self.d["pengaturan"], self.d["profil"] = pengaturan, profil
        self.simpan()

    # ------------------------------------------------ pengaturan
    def set_gelap(self, nilai):
        self.d["pengaturan"]["gelap"] = bool(nilai)
        self.simpan()

    def set_sembunyi(self, nilai):
        self.d["pengaturan"]["sembunyi"] = bool(nilai)
        self.simpan()

    def set_pin(self, pin):
        if pin and not re.fullmatch(r"\d{4,6}", pin):
            raise ValueError("PIN harus 4-6 angka.")
        self.d["pengaturan"]["pin"] = _hash_pin(pin) if pin else ""
        self.simpan()

    def punya_pin(self):
        return bool(self.d["pengaturan"].get("pin"))

    def cek_pin(self, pin):
        return bool(self.d["pengaturan"].get("pin")) and _hash_pin(pin) == self.d["pengaturan"]["pin"]
