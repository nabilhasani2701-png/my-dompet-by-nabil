"""Kalkulator keuangan untuk Dompetku. Fungsi murni (tanpa tampilan) agar mudah diuji.

Semua fungsi melempar ValueError berpesan Indonesia bila masukan tidak masuk akal.
"""


def _positif(nilai, nama, boleh_nol=False):
    if nilai < 0 or (nilai == 0 and not boleh_nol):
        raise ValueError(f"{nama} harus lebih dari 0." if not boleh_nol else f"{nama} tidak boleh negatif.")
    return nilai


def cicilan_anuitas(pokok, bunga_tahunan, tenor_bulan):
    """Cicilan tetap (efektif/anuitas), seperti KPR & kredit bank pada umumnya.

    bunga_tahunan dalam persen, mis. 9.5 untuk 9,5% per tahun.
    """
    _positif(pokok, "Pokok pinjaman")
    _positif(bunga_tahunan, "Bunga", boleh_nol=True)
    n = int(tenor_bulan)
    if n <= 0:
        raise ValueError("Tenor harus lebih dari 0 bulan.")
    r = bunga_tahunan / 100 / 12
    cicilan = pokok / n if r == 0 else pokok * r / (1 - (1 + r) ** -n)
    total = cicilan * n
    return {"cicilan": cicilan, "total_bayar": total, "total_bunga": total - pokok, "tenor": n}


def cicilan_flat(pokok, bunga_tahunan, tenor_bulan):
    """Cicilan bunga flat (umum pada kredit motor/barang)."""
    _positif(pokok, "Pokok pinjaman")
    _positif(bunga_tahunan, "Bunga", boleh_nol=True)
    n = int(tenor_bulan)
    if n <= 0:
        raise ValueError("Tenor harus lebih dari 0 bulan.")
    bunga = pokok * bunga_tahunan / 100 * (n / 12)
    total = pokok + bunga
    # bunga efektif setara (perkiraan sederhana): 2 * flat * n / (n + 1)
    efektif = 2 * bunga_tahunan * n / (n + 1)
    return {"cicilan": total / n, "total_bayar": total, "total_bunga": bunga, "tenor": n,
            "bunga_efektif_perkiraan": efektif}


def jadwal_anuitas(pokok, bunga_tahunan, tenor_bulan, baris=6):
    """Beberapa bulan pertama: [(bulan, bunga, pokok, sisa_pinjaman)]."""
    hasil = cicilan_anuitas(pokok, bunga_tahunan, tenor_bulan)
    r = bunga_tahunan / 100 / 12
    sisa, jadwal = float(pokok), []
    for b in range(1, min(int(baris), int(tenor_bulan)) + 1):
        bunga = sisa * r
        angsuran_pokok = hasil["cicilan"] - bunga
        sisa -= angsuran_pokok
        jadwal.append((b, bunga, angsuran_pokok, max(sisa, 0.0)))
    return jadwal


def nilai_masa_depan(setoran_awal, setoran_bulanan, return_tahunan, tahun):
    """Nilai investasi/tabungan di masa depan dengan bunga majemuk bulanan."""
    _positif(setoran_awal, "Setoran awal", boleh_nol=True)
    _positif(setoran_bulanan, "Setoran bulanan", boleh_nol=True)
    _positif(return_tahunan, "Imbal hasil", boleh_nol=True)
    _positif(tahun, "Jangka waktu")
    n = int(round(tahun * 12))
    if n <= 0:
        raise ValueError("Jangka waktu terlalu pendek.")
    r = return_tahunan / 100 / 12
    if r == 0:
        nilai = setoran_awal + setoran_bulanan * n
    else:
        nilai = setoran_awal * (1 + r) ** n + setoran_bulanan * (((1 + r) ** n - 1) / r)
    setoran = setoran_awal + setoran_bulanan * n
    return {"nilai": nilai, "total_setoran": setoran, "keuntungan": nilai - setoran, "bulan": n}


def setoran_untuk_target(target, setoran_awal, return_tahunan, tahun):
    """Setoran bulanan yang diperlukan untuk mencapai target pada waktunya."""
    _positif(target, "Target")
    _positif(setoran_awal, "Setoran awal", boleh_nol=True)
    _positif(return_tahunan, "Imbal hasil", boleh_nol=True)
    _positif(tahun, "Jangka waktu")
    n = int(round(tahun * 12))
    if n <= 0:
        raise ValueError("Jangka waktu terlalu pendek.")
    r = return_tahunan / 100 / 12
    kekurangan = target - (setoran_awal * (1 + r) ** n)
    if kekurangan <= 0:
        return {"setoran": 0.0, "bulan": n, "catatan": "Setoran awal Anda sudah cukup untuk mencapai target."}
    pmt = kekurangan / n if r == 0 else kekurangan * r / ((1 + r) ** n - 1)
    return {"setoran": pmt, "bulan": n, "catatan": ""}


def waktu_capai_target(target, setoran_awal, setoran_bulanan, return_tahunan):
    """Berapa bulan sampai target tercapai? (maksimal 100 tahun)."""
    _positif(target, "Target")
    _positif(setoran_awal, "Setoran awal", boleh_nol=True)
    _positif(setoran_bulanan, "Setoran bulanan", boleh_nol=True)
    _positif(return_tahunan, "Imbal hasil", boleh_nol=True)
    r = return_tahunan / 100 / 12
    saldo = float(setoran_awal)
    for bulan in range(0, 1201):
        if saldo >= target:
            return {"bulan": bulan, "tahun": bulan / 12, "tercapai": True}
        saldo = saldo * (1 + r) + setoran_bulanan
    return {"bulan": 1200, "tahun": 100.0, "tercapai": False}


def dana_darurat(pengeluaran_bulanan, status="lajang"):
    """Dana darurat ideal. status: lajang (6x), menikah (9x), anak (12x)."""
    _positif(pengeluaran_bulanan, "Pengeluaran bulanan")
    faktor = {"lajang": 6, "menikah": 9, "anak": 12}
    if status not in faktor:
        raise ValueError("Status tidak dikenal.")
    return {"faktor": faktor[status], "dana": pengeluaran_bulanan * faktor[status]}


def zakat_maal(total_harta, harga_emas_gram):
    """Zakat maal 2,5% bila harta (telah 1 tahun) mencapai nisab 85 gram emas."""
    _positif(total_harta, "Total harta", boleh_nol=True)
    _positif(harga_emas_gram, "Harga emas per gram")
    nisab = 85 * harga_emas_gram
    wajib = total_harta >= nisab
    return {"nisab": nisab, "wajib": wajib, "zakat": total_harta * 0.025 if wajib else 0.0}


def zakat_penghasilan(penghasilan_bulanan, harga_emas_gram):
    """Zakat penghasilan 2,5% bila penghasilan bulanan mencapai nisab (85 g emas / 12)."""
    _positif(penghasilan_bulanan, "Penghasilan bulanan", boleh_nol=True)
    _positif(harga_emas_gram, "Harga emas per gram")
    nisab_bulanan = 85 * harga_emas_gram / 12
    wajib = penghasilan_bulanan >= nisab_bulanan
    return {"nisab_bulanan": nisab_bulanan, "wajib": wajib,
            "zakat": penghasilan_bulanan * 0.025 if wajib else 0.0}


def dampak_inflasi(nominal, inflasi_tahunan, tahun):
    """Biaya di masa depan & daya beli uang sekarang akibat inflasi."""
    _positif(nominal, "Nominal")
    _positif(inflasi_tahunan, "Inflasi", boleh_nol=True)
    _positif(tahun, "Jangka waktu")
    faktor = (1 + inflasi_tahunan / 100) ** tahun
    return {"biaya_masa_depan": nominal * faktor, "daya_beli": nominal / faktor, "faktor": faktor}


def kebutuhan_pensiun(pengeluaran_bulanan, usia_kini, usia_pensiun, usia_harapan,
                      inflasi, return_menabung, return_pensiun, saldo_kini):
    """Perkiraan dana pensiun & setoran bulanan yang diperlukan (model sederhana)."""
    _positif(pengeluaran_bulanan, "Pengeluaran bulanan")
    _positif(inflasi, "Inflasi", boleh_nol=True)
    _positif(return_menabung, "Imbal hasil menabung", boleh_nol=True)
    _positif(return_pensiun, "Imbal hasil masa pensiun", boleh_nol=True)
    _positif(saldo_kini, "Saldo saat ini", boleh_nol=True)
    if not (0 < usia_kini < usia_pensiun < usia_harapan <= 120):
        raise ValueError("Usia harus berurutan: usia sekarang < usia pensiun < usia harapan hidup (maks 120).")
    tahun_menuju = usia_pensiun - usia_kini
    lama_pensiun = usia_harapan - usia_pensiun
    bulanan_nanti = pengeluaran_bulanan * (1 + inflasi / 100) ** tahun_menuju
    rr = (1 + return_pensiun / 100) / (1 + inflasi / 100) - 1       # imbal hasil riil
    tahunan = bulanan_nanti * 12
    dana = tahunan * lama_pensiun if abs(rr) < 1e-12 else tahunan * (1 - (1 + rr) ** -lama_pensiun) / rr
    saldo_nanti = nilai_masa_depan(saldo_kini, 0, return_menabung, tahun_menuju)["nilai"]
    kebutuhan = setoran_untuk_target(dana, saldo_kini, return_menabung, tahun_menuju)
    return {"pengeluaran_nanti": bulanan_nanti, "dana_dibutuhkan": dana, "saldo_nanti": saldo_nanti,
            "kekurangan": max(dana - saldo_nanti, 0.0), "setoran_bulanan": kebutuhan["setoran"],
            "tahun_menuju": tahun_menuju, "lama_pensiun": lama_pensiun}


def kemampuan_cicilan(penghasilan_bulanan, cicilan_berjalan=0, batas_persen=30):
    """Sisa ruang cicilan sehat: maksimal 30% dari penghasilan."""
    _positif(penghasilan_bulanan, "Penghasilan bulanan")
    _positif(cicilan_berjalan, "Cicilan berjalan", boleh_nol=True)
    _positif(batas_persen, "Batas persen")
    batas = penghasilan_bulanan * batas_persen / 100
    return {"batas": batas, "sisa": max(batas - cicilan_berjalan, 0.0), "melebihi": cicilan_berjalan > batas}


def alokasi_503020(penghasilan_bulanan):
    _positif(penghasilan_bulanan, "Penghasilan bulanan")
    return {"kebutuhan": penghasilan_bulanan * 0.5, "keinginan": penghasilan_bulanan * 0.3,
            "tabungan": penghasilan_bulanan * 0.2}
