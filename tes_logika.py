"""Tes otomatis logika Dompetku. Jalankan:  python tes_logika.py"""
import json
import os
import sys
import tempfile
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
import kalkulator as kal  # noqa: E402
from data import (Keuangan, parse_angka_desimal, parse_tanggal, parse_uang, rp, rp_singkat,  # noqa: E402
                  tambah_bulan, tanggal_panjang)

HARI = date(2026, 12, 21)


def baru(hari=HARI):
    return Keuangan(os.path.join(tempfile.mkdtemp(), "t.json"), hari_fn=lambda: hari)


def galat(fn, *a, **kw):
    try:
        fn(*a, **kw)
    except ValueError as e:
        return str(e)
    raise AssertionError("seharusnya ValueError")


# ---------------------------------------------------------------- util
assert rp(1500000) == "Rp 1.500.000" and rp(-1500000) == "-Rp 1.500.000" and rp(0) == "Rp 0"
assert rp_singkat(1_500_000) == "1,5 jt" and rp_singkat(250_000) == "250 rb" and rp_singkat(900) == "900"
assert rp_singkat(2_000_000) == "2 jt" and rp_singkat(-3_500_000) == "-3,5 jt" and rp_singkat(1_200_000_000) == "1,2 M"
assert parse_uang("Rp 1.500.000") == 1500000 and parse_uang("0", boleh_nol=True) == 0
galat(parse_uang, ""), galat(parse_uang, "abc"), galat(parse_uang, "0"), galat(parse_uang, None)
assert parse_tanggal("25/12/2026") == "2026-12-25" and parse_tanggal("25-12-2026") == "2026-12-25"
assert parse_tanggal("2026-12-25") == "2026-12-25"
galat(parse_tanggal, "31-02-2026"), galat(parse_tanggal, "xx"), galat(parse_tanggal, "")
assert parse_angka_desimal("7,5") == 7.5 and parse_angka_desimal("1.500.000") == 1500000
assert parse_angka_desimal("1.500,50") == 1500.5 and parse_angka_desimal("0", boleh_nol=True) == 0
galat(parse_angka_desimal, "", "Bunga"), galat(parse_angka_desimal, "abc"), galat(parse_angka_desimal, "-3"), galat(parse_angka_desimal, "0")
assert tambah_bulan(date(2026, 1, 31), 1) == date(2026, 2, 28)
assert tambah_bulan(date(2024, 1, 31), 1) == date(2024, 2, 29)
assert tambah_bulan(date(2026, 12, 15), 1) == date(2027, 1, 15)
assert tambah_bulan(date(2026, 1, 31), 2, 31) == date(2026, 3, 31)
assert tambah_bulan(date(2026, 3, 15), -3) == date(2025, 12, 15)
assert tanggal_panjang("2026-12-21", HARI).startswith("Hari ini • Senin, 21 Desember 2026")
assert tanggal_panjang("2026-12-20", HARI).startswith("Kemarin")

# ---------------------------------------------------------------- akun & transaksi
k = baru()
tunai = k.d["akun"][0]["id"]
k.tambah_akun("BCA", "bank", 2_000_000)
k.tambah_akun("Visa", "kartu_kredit", -500_000, limit=10_000_000)
bca = next(a["id"] for a in k.d["akun"] if a["nama"] == "BCA")
visa = next(a["id"] for a in k.d["akun"] if a["nama"] == "Visa")
galat(k.tambah_akun, "bca", "bank", 0)           # nama kembar (tak peduli huruf besar)
galat(k.tambah_akun, "", "bank", 0)
galat(k.tambah_akun, "X", "salah", 0)
galat(k.tambah_akun, "X", "bank", 0, -5)

t1 = k.tambah_transaksi("masuk", "2026-12-01", 8_000_000, bca, "Gaji", "gaji")
k.tambah_transaksi("keluar", "2026-12-02", 300_000, tunai, "Makan & Minum", "pasar")
k.tambah_transaksi("keluar", "2026-12-03", 1_500_000, visa, "Belanja Bulanan")
k.tambah_transaksi("keluar", "2026-12-04", 2_000_000, bca, "Sewa / KPR & Rumah")
k.tambah_transaksi("keluar", "2026-12-05", 400_000, bca, "Hiburan & Hobi")
k.tambah_transaksi("transfer", "2026-12-06", 500_000, bca, tujuan=tunai)
assert k.saldo_akun(bca) == 2_000_000 + 8_000_000 - 2_000_000 - 400_000 - 500_000
assert k.saldo_akun(tunai) == 500_000 - 300_000
assert k.saldo_akun(visa) == -500_000 - 1_500_000
assert k.total_saldo() == k.saldo_akun(bca) + k.saldo_akun(tunai) + k.saldo_akun(visa)
assert k.saldo_pada("2026-12-03") == 2_000_000 - 500_000 + 8_000_000 - 300_000 - 1_500_000
assert k.saldo_pada("2026-12-31") == k.total_saldo()
galat(k.tambah_transaksi, "keluar", "2026-12-02", 0, tunai, "Makan & Minum")
galat(k.tambah_transaksi, "keluar", "2026-12-02", -5, tunai, "Makan & Minum")
galat(k.tambah_transaksi, "keluar", "2026-13-02", 5, tunai, "Makan & Minum")
galat(k.tambah_transaksi, "keluar", "2026-12-02", 5, "tidakada", "Makan & Minum")
galat(k.tambah_transaksi, "keluar", "2026-12-02", 5, tunai, "KategoriGaib")
galat(k.tambah_transaksi, "keluar", "2026-12-02", 5, tunai, "Gaji")         # kategori masuk dipakai di keluar
galat(k.tambah_transaksi, "transfer", "2026-12-02", 5, tunai, tujuan=tunai)
galat(k.tambah_transaksi, "transfer", "2026-12-02", 5, tunai, tujuan="x")
galat(k.tambah_transaksi, "salah", "2026-12-02", 5, tunai, "Gaji")
k.ubah_transaksi(t1["id"], "masuk", "2026-12-01", 9_000_000, bca, "Gaji", "naik")
assert k.saldo_akun(bca) == 2_000_000 + 9_000_000 - 2_000_000 - 400_000 - 500_000
galat(k.ubah_transaksi, "nonexistent", "masuk", "2026-12-01", 1, bca, "Gaji")
galat(k.hapus_akun, bca)                         # sudah dipakai
k.tambah_akun("Kosong", "lain", 0)
k.hapus_akun(next(a["id"] for a in k.d["akun"] if a["nama"] == "Kosong"))
k.ubah_akun(bca, "BCA Utama", "bank", 2_000_000)
assert k.nama_akun(bca) == "BCA Utama" and k.nama_akun("zzz") == "(dihapus)"
galat(k.ubah_akun, bca, "Dompet Tunai", "bank", 0)   # nama dipakai akun lain
galat(k.ubah_akun, "zzz", "A", "bank", 0)

r = k.ringkasan(2026, 12)
assert r["masuk"] == 9_000_000 and r["keluar"] == 300_000 + 1_500_000 + 2_000_000 + 400_000
assert r["per_kelompok"]["kebutuhan"] == 300_000 + 1_500_000 + 2_000_000 and r["per_kelompok"]["keinginan"] == 400_000
assert k.ringkasan(2026, 11)["masuk"] == 0
assert [t["tanggal"] for t in k.transaksi_bulan(2026, 12)] == sorted([t["tanggal"] for t in k.transaksi_bulan(2026, 12)], reverse=True)
a = k.analisis_503020(2026, 12)
assert abs(a["p_kebutuhan"] - 3_800_000 / 9_000_000 * 100) < 1e-6 and a["tabungan"] == 9_000_000 - 3_800_000 - 400_000
assert k.analisis_503020(2026, 1)["p_kebutuhan"] == 0
t = k.tren_bulan(2026, 12)
assert len(t) == 6 and t[-1][0] == "Des" and t[-1][1] == 9_000_000 and t[0][0] == "Jul"
ts = k.tren_saldo(2026, 12)
assert len(ts) == 6 and ts[-1][1] == k.total_saldo()
assert k.rata_pengeluaran(2026, 12) == 4_200_000 and k.rata_pengeluaran(2020, 1) == 0

# ---------------------------------------------------------------- kategori
k.tambah_kategori("keluar", "Kucing", "🐱", "kebutuhan")
galat(k.tambah_kategori, "keluar", "kucing")
galat(k.tambah_kategori, "keluar", "")
galat(k.tambah_kategori, "salah", "x")
k.hapus_kategori("keluar", "Kucing")
galat(k.hapus_kategori, "keluar", "Tabungan & Investasi")
galat(k.hapus_kategori, "keluar", "Makan & Minum")          # dipakai
assert k.info_kategori("keluar", "Tidak Ada")["emoji"] == "🏷️"
assert k.info_kategori("transfer", "Transfer")["emoji"] == "🔁"

# ---------------------------------------------------------------- anggaran
k.set_anggaran("Makan & Minum", 250_000)
k.set_anggaran("Hiburan & Hobi", 500_000)
s = k.status_anggaran(2026, 12)
assert s[0]["kategori"] == "Makan & Minum" and s[0]["sisa"] == -50_000 and s[0]["persen"] > 1
k.set_anggaran("Hiburan & Hobi", 0)
assert "Hiburan & Hobi" not in k.d["anggaran"]
galat(k.set_anggaran, "Gaji", 1000)

# ---------------------------------------------------------------- target
k.tambah_target("Umroh", 30_000_000, "2028-12-01", "🕋")
gid = k.d["target"][0]["id"]
k.setor_target(gid, 1_000_000, "2026-12-05", bca)
saldo_sebelum = k.saldo_akun(bca)
assert k.d["target"][0]["terkumpul"] == 1_000_000
k.setor_target(gid, 500_000, "2026-12-06")                 # tanpa akun: saldo tak berubah
assert k.saldo_akun(bca) == saldo_sebelum and k.d["target"][0]["terkumpul"] == 1_500_000
galat(k.setor_target, gid, 0, "2026-12-06")
galat(k.setor_target, gid, 10, "2026-12-06", "akunx")
assert k.d["target"][0]["terkumpul"] == 1_500_000          # gagal = tidak berubah
k.tarik_target(gid, 500_000)
galat(k.tarik_target, gid, 9_999_999)
k.ubah_target(gid, "Umroh 2028", 35_000_000, "2028-12-01", "🕋")
galat(k.tambah_target, "", 10)
galat(k.tambah_target, "x", 0)
assert k.ringkasan(2026, 12)["per_kelompok"]["tabungan"] == 1_000_000

# ---------------------------------------------------------------- hutang
k.tambah_utang("hutang", "Bank ABC", 2_000_000)
k.tambah_utang("piutang", "Budi", 500_000)
uh = k.d["utang"][0]["id"]
up = k.d["utang"][1]["id"]
k.bayar_utang(uh, 500_000, "2026-12-07", tunai)
assert k.total_utang() == (1_500_000, 500_000)
galat(k.bayar_utang, uh, 9_000_000, "2026-12-07")
galat(k.bayar_utang, uh, 100, "2026-12-07", "akunx")
assert k.utang(uh)["dibayar"] == 500_000                    # tak berubah saat gagal
k.bayar_utang(up, 500_000, "2026-12-08", bca)
assert k.total_utang() == (1_500_000, 0)
galat(k.tambah_utang, "salah", "A", 5)

# ---------------------------------------------------------------- investasi
k.tambah_investasi("Emas Antam", "emas", 5_000_000, 5_500_000)
iid = k.d["investasi"][0]["id"]
assert k.total_investasi() == 5_500_000
k.perbarui_nilai(iid, 6_000_000, "2026-12-10")
b0 = k.saldo_akun(bca)
k.topup_investasi(iid, 1_000_000, "2026-12-11", bca)
assert k.saldo_akun(bca) == b0 - 1_000_000 and k.d["investasi"][0]["modal"] == 6_000_000 and k.d["investasi"][0]["nilai"] == 7_000_000
k.cairkan_investasi(iid, 3_500_000, "2026-12-12", bca)       # separuh
i = k.d["investasi"][0]
assert i["nilai"] == 3_500_000 and i["modal"] == 3_000_000 and k.saldo_akun(bca) == b0 - 1_000_000 + 3_500_000
galat(k.cairkan_investasi, iid, 99_000_000, "2026-12-12")
galat(k.topup_investasi, iid, 0, "2026-12-12")
galat(k.topup_investasi, iid, 5, "2026-12-12", "akunx")
trf = [t for t in k.d["transaksi"] if t["kategori"] == "Investasi"]
assert len(trf) == 2 and not k.transaksi_bisa_diubah(trf[0])
assert k.nama_akun(trf[0]["tujuan"]) == "Emas Antam" or k.nama_akun(trf[0]["akun"]) == "Emas Antam"
galat(k.tambah_investasi, "", "emas", 1, 1)
galat(k.tambah_investasi, "X", "emas", 0, 0)
galat(k.tambah_investasi, "X", "salah", 1, 1)
k.ubah_investasi(iid, "Emas Antam 10g", "emas", 3_000_000)
# transaksi investasi tidak mengubah ringkasan pemasukan/pengeluaran
assert k.ringkasan(2026, 12)["masuk"] == 9_000_000 + 500_000   # + pelunasan piutang; transfer investasi tidak dihitung

# ---------------------------------------------------------------- kekayaan
kay = k.kekayaan()
assert kay["bersih"] == kay["aset"] - kay["liabilitas"]
assert kay["investasi"] == 3_500_000 and kay["hutang"] == 1_500_000 and kay["kartu"] == sum(-k.saldo_akun(a["id"]) for a in k.d["akun"] if k.saldo_akun(a["id"]) < 0)
assert kay["piutang"] == 0

# ---------------------------------------------------------------- transaksi berulang
k2 = baru(date(2026, 12, 21))
tn = k2.d["akun"][0]["id"]
galat(k2.tambah_berulang, "", "keluar", 100, tn, "Makan & Minum", "bulanan", "2026-10-31")
galat(k2.tambah_berulang, "N", "keluar", 0, tn, "Makan & Minum", "bulanan", "2026-10-31")
galat(k2.tambah_berulang, "N", "keluar", 5, tn, "Gaji", "bulanan", "2026-10-31")
galat(k2.tambah_berulang, "N", "keluar", 5, tn, "Makan & Minum", "setahun", "2026-10-31")
galat(k2.tambah_berulang, "N", "keluar", 5, "x", "Makan & Minum", "bulanan", "2026-10-31")
galat(k2.tambah_berulang, "N", "keluar", 5, tn, "Makan & Minum", "bulanan", "salah")
k2.tambah_berulang("Netflix", "keluar", 54_000, tn, "Langganan Digital", "bulanan", "2026-10-31")
k2.tambah_berulang("Gaji", "masuk", 7_000_000, tn, "Gaji", "bulanan", "2026-12-25")
assert k2.proses_berulang() == 2                              # 31 Okt, 30 Nov (31 Des & gaji 25 Des belum)
tgl = sorted(t["tanggal"] for t in k2.d["transaksi"] if t["kategori"] == "Langganan Digital")
assert tgl == ["2026-10-31", "2026-11-30"], tgl
assert k2.proses_berulang() == 0                              # idempoten, tidak duplikat
netflix = k2.d["berulang"][0]
assert k2.berikutnya(netflix) == date(2026, 12, 31)
k2.hari = lambda: date(2027, 1, 5)                            # waktu berjalan
assert k2.proses_berulang() == 2                              # Netflix 31 Des + Gaji 25 Des
assert k2.proses_berulang() == 0
k2.hari = lambda: date(2026, 12, 28)
td = k2.tagihan_mendatang(14)                                 # tidak ada yang jatuh tempo (sudah diproses)
assert all(date(2026, 12, 28) <= x[0] <= date(2027, 1, 11) for x in td)
k2.set_berulang_aktif(netflix["id"], False)
k2.hari = lambda: date(2027, 6, 1)
k2.proses_berulang()
assert not [t for t in k2.d["transaksi"] if t["tanggal"] > "2027-01-01" and t["kategori"] == "Langganan Digital"]
galat(k2.hapus_akun, tn)                                      # dipakai berulang
k2.hapus_berulang(netflix["id"])
assert len(k2.d["berulang"]) == 1
kw = baru(date(2026, 3, 1))                                   # mingguan & harian & tahunan
w0 = kw.d["akun"][0]["id"]
kw.tambah_berulang("Mingguan", "keluar", 10_000, w0, "Makan & Minum", "mingguan", "2026-02-01")
kw.tambah_berulang("Harian", "keluar", 1_000, w0, "Makan & Minum", "harian", "2026-02-27")
kw.tambah_berulang("Tahunan", "keluar", 99_000, w0, "Asuransi", "tahunan", "2025-03-01")
assert kw.proses_berulang() == 5 + 3 + 2                      # mgg: 1,8,15,22 Feb,1 Mar=5; hari: 27,28 Feb,1 Mar=3; thn: 2025,2026=2
assert kw.proses_berulang() == 0

# ---------------------------------------------------------------- gamifikasi
kg = baru()
g = kg.d["akun"][0]["id"]
assert kg.streak() == 0 and kg.level()["level"] == 1 and kg.cek_badge() == []
for i in range(8):
    kg.tambah_transaksi("keluar", (HARI - timedelta(days=i)).isoformat(), 10_000, g, "Makan & Minum")
assert kg.streak() == 8 and kg.streak_terbaik() == 8
kodes = [b["kode"] for b in kg.cek_badge()]
assert "pertama" in kodes and "rajin7" in kodes and "konsisten30" not in kodes
assert kg.cek_badge() == []                                    # tidak terbuka dua kali
pk = kg.pekan_terakhir()
assert len(pk) == 7 and pk[-1][0] == HARI and all(x[2] for x in pk)
kg2 = baru()
kg2.tambah_transaksi("keluar", (HARI - timedelta(days=1)).isoformat(), 1, kg2.d["akun"][0]["id"], "Makan & Minum")
assert kg2.streak() == 1                                       # kemarin masih dihitung
kg3 = baru()
kg3.tambah_transaksi("keluar", (HARI - timedelta(days=5)).isoformat(), 1, kg3.d["akun"][0]["id"], "Makan & Minum")
assert kg3.streak() == 0
lv = kg.level()
assert lv["xp"] > 0 and 0 <= lv["progres"] <= 1
kb = baru()
a0 = kb.d["akun"][0]["id"]
kb.tambah_transaksi("masuk", "2026-10-01", 12_000_000, a0, "Gaji")
kb.tambah_transaksi("keluar", "2026-10-02", 1_000_000, a0, "Makan & Minum")
kb.set_anggaran("Makan & Minum", 2_000_000)
kodes = [b["kode"] for b in kb.cek_badge()]
assert "hemat" in kodes and "anggaran" in kodes and "kekayaan10" in kodes, kodes
kb.tambah_target("T", 100); kb.setor_target(kb.d["target"][0]["id"], 100, "2026-10-03")
kodes = [b["kode"] for b in kb.cek_badge()]
assert "penabung" in kodes and "target" in kodes
kb.tambah_utang("hutang", "X", 10); kb.bayar_utang(kb.d["utang"][0]["id"], 10, "2026-10-03")
assert "bebashutang" in [b["kode"] for b in kb.cek_badge()]
kb.tambah_investasi("E", "emas", 1, 1)
assert "investor" in [b["kode"] for b in kb.cek_badge()]

# ---------------------------------------------------------------- skor & wawasan
assert baru().skor_kesehatan(2026, 12) is None
sk = k.skor_kesehatan(2026, 12)
assert 0 <= sk["skor"] <= 100 and sk["label"] and abs(sk["p1"] + sk["p2"] + sk["p3"] + sk["p4"] - sk["skor"]) <= 1
w = k.wawasan(2026, 12)
assert 1 <= len(w) <= 6 and all(x["nada"] in ("baik", "netral", "waspada") and x["teks"] for x in w)
assert baru().wawasan(2026, 12) == []
kx = baru(date(2026, 12, 21))
ax = kx.d["akun"][0]["id"]
kx.tambah_transaksi("masuk", "2026-12-01", 1_000_000, ax, "Gaji")
kx.tambah_transaksi("keluar", "2026-12-10", 2_000_000, ax, "Makan & Minum")
kx.tambah_transaksi("keluar", "2026-11-10", 100_000, ax, "Makan & Minum")
ww = " ".join(x["judul"] for x in kx.wawasan(2026, 12))
assert "Proyeksi" in ww and "Naik" in ww and "Defisit" in ww and "habis" in ww, ww

# ---------------------------------------------------------------- laporan, ekspor, cadangan, rusak
lap = k.laporan_teks(2026, 12)
assert "LAPORAN KEUANGAN PRIBADI" in lap and "KEKAYAAN BERSIH" in lap and "ANALISIS 50/30/20" in lap
assert k.csv_teks(2026, 12).count("\n") >= 5 and "Investasi" in k.csv_teks()
path_csv = k.ekspor_csv_file(2026, 12)
assert os.path.exists(path_csv)
k.ekspor_csv_file()
cad = k.ekspor_json()
k3 = baru()
k3.impor_json(cad)
assert k3.total_saldo() == k.total_saldo() and len(k3.d["transaksi"]) == len(k.d["transaksi"])
galat(k3.impor_json, "bukan json")
galat(k3.impor_json, "[]")
galat(k3.impor_json, '{"akun": [], "transaksi": []}')
galat(k3.impor_json, '{"akun": "x", "transaksi": []}')
galat(k3.impor_json, '{"transaksi": []}')
galat(k3.impor_json, json.dumps({"akun": [{"id": "a", "nama": "A", "tipe": "tunai", "saldo_awal": 0}], "transaksi": [], "kategori": {"keluar": 1, "masuk": []}}))
assert k3.total_saldo() == k.total_saldo()                    # impor gagal tidak merusak data
lama = json.dumps({"akun": [{"id": "a", "nama": "A", "tipe": "tunai", "saldo_awal": 5}], "transaksi": []})
k3.impor_json(lama)                                            # data minimal dilengkapi default
assert k3.total_saldo() == 5 and k3.d["pengaturan"]["gelap"] is False and len(k3.d["kategori"]["keluar"]) > 5
pr = os.path.join(tempfile.mkdtemp(), "x.json")
open(pr, "w").write("{rusak")
kr = Keuangan(pr)
assert len(kr.d["akun"]) == 1 and os.path.exists(pr + ".rusak")
k4 = Keuangan(k.path, hari_fn=lambda: HARI)                    # muat ulang dari berkas
assert k4.total_saldo() == k.total_saldo() and k4.d["badge"] == k.d["badge"]
k4.set_nama("  Andi  "); assert k4.nama() == "Andi"
k4.reset()
assert k4.d["transaksi"] == [] and k4.nama() == "Andi"

# ---------------------------------------------------------------- PIN & pengaturan
k.set_pin("1234")
assert k.punya_pin() and k.cek_pin("1234") and not k.cek_pin("0000") and not k.cek_pin("")
galat(k.set_pin, "12"), galat(k.set_pin, "abcd"), galat(k.set_pin, "1234567")
k.set_pin("")
assert not k.punya_pin() and not k.cek_pin("")
k.set_gelap(True); k.set_sembunyi(True)
assert k.d["pengaturan"]["gelap"] and k.d["pengaturan"]["sembunyi"]

# ---------------------------------------------------------------- kalkulator
c = kal.cicilan_anuitas(100_000_000, 12, 12)
assert abs(c["cicilan"] - 8_884_878.867) < 0.01
assert abs(kal.cicilan_anuitas(120_000_000, 0, 12)["cicilan"] - 10_000_000) < 1e-6
f = kal.cicilan_flat(10_000_000, 12, 12)
assert abs(f["cicilan"] - 933_333.33) < 0.01 and abs(f["total_bunga"] - 1_200_000) < 1e-6
j = kal.jadwal_anuitas(100_000_000, 12, 12, 3)
assert len(j) == 3 and abs(j[0][1] - 1_000_000) < 1e-6 and j[0][3] < 100_000_000
assert len(kal.jadwal_anuitas(1000, 10, 2, 6)) == 2
fv = kal.nilai_masa_depan(0, 1_000_000, 12, 1)
assert abs(fv["nilai"] - 12_682_503.01) < 0.01 and fv["total_setoran"] == 12_000_000
assert abs(kal.nilai_masa_depan(1_000_000, 0, 0, 5)["nilai"] - 1_000_000) < 1e-9
st = kal.setoran_untuk_target(12_682_503.01, 0, 12, 1)
assert abs(st["setoran"] - 1_000_000) < 0.01
assert kal.setoran_untuk_target(1_000, 5_000, 0, 1)["setoran"] == 0.0
assert abs(kal.setoran_untuk_target(12_000_000, 0, 0, 1)["setoran"] - 1_000_000) < 1e-6
wc = kal.waktu_capai_target(12_000_000, 0, 1_000_000, 0)
assert wc["bulan"] == 12 and wc["tercapai"]
assert not kal.waktu_capai_target(10**12, 0, 1, 0)["tercapai"]
assert kal.waktu_capai_target(100, 200, 0, 0)["bulan"] == 0
assert kal.dana_darurat(5_000_000, "menikah")["dana"] == 45_000_000
galat(kal.dana_darurat, 5_000_000, "xx")
z = kal.zakat_maal(200_000_000, 1_200_000)
assert z["wajib"] and abs(z["zakat"] - 5_000_000) < 1e-6 and z["nisab"] == 102_000_000
assert not kal.zakat_maal(50_000_000, 1_200_000)["wajib"] and kal.zakat_maal(0, 1_200_000)["zakat"] == 0
zp = kal.zakat_penghasilan(10_000_000, 1_200_000)
assert zp["wajib"] and abs(zp["zakat"] - 250_000) < 1e-6
assert not kal.zakat_penghasilan(5_000_000, 1_200_000)["wajib"]
inf = kal.dampak_inflasi(1_000_000, 5, 10)
assert abs(inf["biaya_masa_depan"] - 1_628_894.63) < 0.01 and abs(inf["daya_beli"] - 613_913.25) < 0.01
p = kal.kebutuhan_pensiun(5_000_000, 30, 55, 80, 4, 8, 6, 0)
assert p["tahun_menuju"] == 25 and p["lama_pensiun"] == 25 and p["dana_dibutuhkan"] > 0 and p["setoran_bulanan"] > 0
assert p["pengeluaran_nanti"] > 5_000_000
assert kal.kebutuhan_pensiun(5_000_000, 30, 55, 80, 4, 8, 4, 10**13)["setoran_bulanan"] == 0
galat(kal.kebutuhan_pensiun, 5_000_000, 60, 55, 80, 4, 8, 6, 0)
kc = kal.kemampuan_cicilan(10_000_000, 1_000_000)
assert kc["batas"] == 3_000_000 and kc["sisa"] == 2_000_000 and not kc["melebihi"]
assert kal.kemampuan_cicilan(10_000_000, 4_000_000)["melebihi"]
assert kal.alokasi_503020(10_000_000) == {"kebutuhan": 5_000_000, "keinginan": 3_000_000, "tabungan": 2_000_000}
for fn, args in [(kal.cicilan_anuitas, (0, 5, 12)), (kal.cicilan_anuitas, (1000, -1, 12)), (kal.cicilan_anuitas, (1000, 5, 0)),
                 (kal.nilai_masa_depan, (0, 0, 5, 0)), (kal.dampak_inflasi, (0, 5, 5)), (kal.setoran_untuk_target, (0, 0, 5, 5))]:
    galat(fn, *args)

print("✅ SEMUA TES LULUS (data, kalkulator, berulang, gamifikasi, cadangan)")
