import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ujilib import *
hari = datetime.date.today()

# ================= KALKULATOR (10 alat) : isi, hitung, uji galat
p, kk = baru_app(); tab(p, 4)
menu = body(p).controls[1].content.controls[1].controls
menu[0].content.on_click(None)
ubin = body(p).controls[1].content.controls[0].controls
assert len(ubin) == 10, len(ubin)
for i in range(10):
    body(p).controls[1].content.controls[0].controls[i].content.on_click(None)
    kartu_isi = body(p).controls[1].content.controls[0].content.controls     # kolom isian + pesan + tombol
    ctrls = [c for c in kartu_isi if isinstance(c, (ft.TextField, ft.Dropdown))]
    for c in ctrls:
        if isinstance(c, ft.TextField) and not c.value:
            c.value = "1000000" if c.prefix_text else "5"
    hasil_kartu = body(p).controls[1].content.controls[2]
    tombol(body(p), "Hitung").on_click(None)
    assert hasil_kartu.visible, f"kalkulator {i} tidak menampilkan hasil: {kartu_isi[-2].value}"
    rows = hasil_kartu.content.controls
    teks = [x.value for r in rows for x in (r.controls if hasattr(r, "controls") else [r]) if isinstance(x, ft.Text)]
    assert any("Rp" in t or "bulan" in t or "tahun" in t or "%" in t or "Wajib" in t or "aman" in t.lower() for t in teks), teks
    # uji galat: kosongkan isian pertama bertipe teks
    tf = [c for c in ctrls if isinstance(c, ft.TextField)][0]
    nilai_asal, tf.value = tf.value, ""
    tombol(body(p), "Hitung").on_click(None)
    assert not hasil_kartu.visible and kartu_isi[-2].value, "galat tidak ditampilkan"
    tf.value = nilai_asal
    print(f"  kalkulator {i} OK:", teks[0][:50])
    body(p).controls[0].content.controls[2].content.controls[0].controls[0].on_click(None)   # kembali ke daftar
print("KALKULATOR OK")

# ================= LENCANA & dialog
p2, kk2 = baru_app(isi=False)
tab(p2, 1); p2.floating_action_button.on_click(None); f = fields(p2)
f[1].value = "50000"; pick(f[4], "Makan & Minum"); utama(p2)
d = dlg(p2); teks = [x.value for x in semua(d) if isinstance(x, ft.Text)]
assert "Lencana baru!" in teks and "Langkah Pertama" in teks, teks
assert "pertama" in data().d["badge"]
print("dialog lencana OK")
tab(p2, 4); menu = body(p2).controls[1].content.controls[1].controls; menu[2].content.on_click(None)
print("halaman lencana OK, kontrol:", len(body(p2).controls))

# ================= KUNCI PIN
p3, kk3 = baru_app(isi=False)
k = data(); k.set_pin("2468")
p4 = Tiruan(); app.main(p4)
assert p4.navigation_bar is None
tombol_angka = [x for x in semua(p4.controls[0]) if isinstance(x, ft.Container) and x.on_click and x.width == 74]
assert len(tombol_angka) == 12
def tekan(c):
    for t in tombol_angka:
        tt = [y for y in semua(t) if isinstance(y, ft.Text)]
        if tt and tt[0].value == c: t.on_click(None); return
for c in "1111": tekan(c)
assert p4.navigation_bar is None                         # PIN salah belum membuka
tombol_angka[-1].on_click(None)                          # tombol ✔ => salah => reset
for c in "2468": tekan(c)
assert p4.navigation_bar is not None, "PIN benar harus membuka aplikasi"
print("kunci PIN OK")

# ================= MODE GELAP, SEMBUNYIKAN SALDO, LAYAR KECIL, DATA KOSONG
for gelap, sembunyi in ((True, False), (False, True), (True, True)):
    p5, k5 = baru_app()
    k = data(); k.set_gelap(gelap); k.set_sembunyi(sembunyi)
    p5 = Tiruan(); p5.width = 320; app.main(p5)
    for i in range(5):
        tab(p5, i)
        if i in (2, 3):
            for pl in body(p5).controls[1].content.controls[0].controls: pl.on_click(None)
    tab(p5, 4); m = body(p5).controls[1].content.controls[1].controls
    for u in m:
        u.content.on_click(None); body(p5).controls[0].content.controls[2].content.controls[0].controls[0].on_click(None)
    print(f"gelap={gelap} sembunyi={sembunyi} lebar=320 OK")
p6, _ = baru_app(isi=False)
for i in range(5):
    tab(p6, i)
    if i in (2, 3):
        for pl in body(p6).controls[1].content.controls[0].controls: pl.on_click(None)
print("data kosong: semua tab OK")

# ================= NAVIGASI BULAN & RIWAYAT PANJANG
p7, k7 = baru_app()
kk = data()
for i in range(400):
    kk.tambah_transaksi("keluar", (hari - datetime.timedelta(days=i % 200)).isoformat(), 10_000 + i, kk.d["akun"][0]["id"], "Makan & Minum", simpan=False)
kk.simpan()
p8 = Tiruan(); app.main(p8)
tab(p8, 0)
chev = cari(body(p8).controls[0], lambda x: isinstance(x, ft.IconButton) and x.icon == ft.Icons.CHEVRON_LEFT)[0]
for _ in range(14): chev.on_click(None); chev = cari(body(p8).controls[0], lambda x: isinstance(x, ft.IconButton) and x.icon == ft.Icons.CHEVRON_LEFT)[0]
tab(p8, 1)
print("400 transaksi & navigasi bulan OK")
print("✅ SEMUA UJI TAMPILAN LULUS")
