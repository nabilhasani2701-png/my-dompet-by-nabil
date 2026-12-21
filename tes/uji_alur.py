import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ujilib import *
hari = datetime.date.today()

# ================= TRANSAKSI
p, kk = baru_app()
n0 = len(data().d["transaksi"])
tab(p, 1); p.floating_action_button.on_click(None)
f = fields(p)
jenis_baris, jumlah, cepat, label_kat, kat_grid, tgl, tgl_cepat, akun, tujuan, catatan, psn = f
utama(p); assert "Jumlah" in pesan(p), pesan(p)
cepat.controls[1].on_click(None); assert jumlah.value == "20000"
jumlah.value = "75.000"; utama(p); assert "kategori" in pesan(p).lower(), pesan(p)
pick(kat_grid, "Transportasi"); tgl_cepat.controls[1].on_click(None)
catatan.value = "ojek"; utama(p)
assert len(data().d["transaksi"]) == n0 + 1 and data().d["transaksi"][-1]["jumlah"] == 75000
print("transaksi keluar OK")
# transfer
p.floating_action_button.on_click(None); f = fields(p)
f[0].controls[2].on_click(None)
assert f[8].visible and not f[4].visible          # tujuan tampil, kategori sembunyi
f[1].value = "100000"; f[7].value = data().d["akun"][1]["id"]; f[8].value = data().d["akun"][0]["id"]
utama(p); assert len(data().d["transaksi"]) == n0 + 2 and data().d["transaksi"][-1]["jenis"] == "transfer"
print("transaksi transfer OK")
f = None
# ubah & hapus lewat daftar
tab(p, 1)
daftar = body(p).controls[1].content.controls[3]
baris = [x for x in semua(daftar) if isinstance(x, ft.Container) and x.on_click and x.ink and any(isinstance(y, ft.Text) and y.value == "Transfer" for y in semua(x))]
baris[0].on_click(None); assert "Ubah" in dlg(p).title.controls[1].value
dlg(p).actions[0].on_click(None)                   # Hapus -> konfirmasi
dlg(p).actions[-1].on_click(None)                  # Ya, hapus
assert len(data().d["transaksi"]) == n0 + 1
print("ubah/hapus transaksi OK")
# transaksi investasi tidak bisa diubah
tab(p, 3); body(p).controls[1].content.controls[0].controls[2].on_click(None)
tombol(body(p), "Top up").on_click(None); f = fields(p); f[1].value = "100000"; f[3].value = data().d["akun"][1]["id"]; utama(p)
tab(p, 1); trf = [x for x in semua(body(p).controls[1].content.controls[3]) if isinstance(x, ft.Container) and x.on_click and x.ink and any(isinstance(y, ft.Text) and y.value == "Investasi" for y in semua(x))]
assert trf, "transaksi investasi tidak tampil"; trf[0].on_click(None); assert dlg(p).title.value == "Konfirmasi"
print("transaksi investasi dilindungi OK")

# ================= ANGGARAN, TARGET, BERULANG
p, kk = baru_app(); tab(p, 2)
p.floating_action_button.on_click(None); f = fields(p)
utama(p); assert "kategori" in pesan(p).lower()
pick(f[1], "Transportasi"); f[2].value = "400000"; utama(p)
assert data().d["anggaran"].get("Transportasi") == 400000
print("anggaran OK")
tabs = body(p).controls[1].content.controls[0]
tabs.controls[1].on_click(None)                       # target
p.floating_action_button.on_click(None); f = fields(p)
f[0].value = "Motor"; f[3].value = "20.000.000"; f[4].value = "01-12-2028"; f[2].controls[1].on_click(None)
utama(p); assert any(t["nama"] == "Motor" and t["emoji"] == "🏠" for t in data().d["target"]), data().d["target"]
tid = [t for t in data().d["target"] if t["nama"] == "Motor"][0]["id"]
tombol(body(p), "Setor").on_click(None); f = fields(p)
f[1].value = "1000000"; f[3].value = data().d["akun"][1]["id"]; utama(p)
assert data().target(tid)["terkumpul"] == 1_000_000 or any(t["terkumpul"] for t in data().d["target"])
tombol(body(p), "Tarik").on_click(None); f = fields(p); f[1].value = "999999999"; utama(p); assert "Melebihi" in pesan(p)
f[1].value = "100000"; utama(p)
tombol(body(p), "Ubah").on_click(None); utama(p)
print("target setor/tarik/ubah OK")
tab(p, 2); body(p).controls[1].content.controls[0].controls[2].on_click(None)
p.floating_action_button.on_click(None); f = fields(p)
f[0].value = "Spotify"; f[2].value = "55000"; pick(f[4], "Langganan Digital"); f[8].value = (hari - datetime.timedelta(days=65)).strftime("%d-%m-%Y")
nb = len([t for t in data().d["transaksi"] if t.get("otomatis")])
utama(p); jml_oto = len([t for t in data().d["transaksi"] if t.get("otomatis")])
assert jml_oto - nb >= 2, (nb, jml_oto)
print("transaksi berulang OK (susulan:", jml_oto - nb, ")")
sw = cari(body(p), lambda x: isinstance(x, ft.Switch))[0]; sw.on_change(E(C(value=False)))
assert any(not b["aktif"] for b in data().d["berulang"])
tombol(body(p), "Hapus").on_click(None); dlg(p).actions[-1].on_click(None)
print("jeda/hapus berulang OK")

# ================= ASET
tab(p, 3); tabs = body(p).controls[1].content.controls[0]
tabs.controls[1].on_click(None); p.floating_action_button.on_click(None); f = fields(p)
f[0].value = "Mandiri"; f[3].value = "1.000.000"; utama(p); assert any(a["nama"] == "Mandiri" for a in data().d["akun"])
p.floating_action_button.on_click(None); f = fields(p)
f[0].value = "Kartu Biru"; f[2].controls[3].on_click(None)       # pilih tipe kartu kredit
assert f[4].visible
f[3].value = "300000"; f[4].value = "5000000"; utama(p)
kb = [a for a in data().d["akun"] if a["nama"] == "Kartu Biru"][0]; assert kb["saldo_awal"] == -300000 and kb["limit"] == 5_000_000
print("akun biasa & kartu kredit OK")
tabs.controls[2].on_click(None)
p.floating_action_button.on_click(None); f = fields(p)
f[0].value = "Reksa Dana A"; f[3].value = "2.000.000"; f[4].value = ""; utama(p)
inv = [i for i in data().d["investasi"] if i["nama"] == "Reksa Dana A"][0]; assert inv["nilai"] == 2_000_000
tombol(body(p), "Perbarui nilai").on_click(None); f = fields(p); f[0].value = "2.300.000"; utama(p)
tombol(body(p), "Top up").on_click(None); f = fields(p); f[1].value = "500000"; f[3].value = data().d["akun"][0]["id"]; utama(p)
tombol(body(p), "Cairkan").on_click(None); f = fields(p); f[1].value = "99999999"; utama(p); assert "Melebihi" in pesan(p)
f[1].value = "300000"; utama(p)
tombol(body(p), "Ubah").on_click(None); f = fields(p); f[2].controls[1].on_click(None); utama(p)
print("investasi baru/nilai/topup/cairkan/ubah OK")
tabs.controls[3].on_click(None)
tombol(body(p), "Bayar").on_click(None); f = fields(p); f[3].value = data().d["akun"][0]["id"]; utama(p)
p.floating_action_button.on_click(None); f = fields(p); f[1].value = "Teman"; f[2].value = "100000"; utama(p)
assert any(u["nama"] == "Teman" for u in data().d["utang"])
print("hutang OK")
tabs.controls[0].on_click(None); print("ringkasan aset OK")
for sembunyi in (False,):
    pass

# ================= KATEGORI, PENGATURAN, CADANGAN, LAPORAN, LENCANA
tab(p, 4); menu = body(p).controls[1].content.controls[1].controls
def buka(i): menu[i].content.on_click(None)
buka(3); p.floating_action_button.on_click(None); f = fields(p)
f[1].value = "Kucing"; f[3].controls[5].on_click(None); utama(p)
assert any(k["nama"] == "Kucing" for k in data().d["kategori"]["keluar"])
f2 = [c for c in semua(body(p)) if isinstance(c, ft.Container) and c.on_click and any(isinstance(y, ft.Text) and y.value == "Kucing" for y in semua(c))]
f2[0].on_click(None); dlg(p).actions[-1].on_click(None)
assert not any(k["nama"] == "Kucing" for k in data().d["kategori"]["keluar"])
print("kategori tambah/hapus OK")
body(p).controls[0].content.controls[2].content.controls[0].controls[0].on_click(None)
buka(5); nama = cari(body(p), lambda x: isinstance(x, ft.TextField))[0]; nama.value = "Andi"
tombol(body(p), "Simpan nama").on_click(None); assert data().nama() == "Andi"
sws = cari(body(p), lambda x: isinstance(x, ft.Switch))
sws[0].on_change(E(C(value=True))); assert p.theme_mode == ft.ThemeMode.DARK
sws = cari(body(p), lambda x: isinstance(x, ft.Switch)); sws[0].on_change(E(C(value=False)))
sws = cari(body(p), lambda x: isinstance(x, ft.Switch)); sws[1].on_change(E(C(value=True))); assert data().d["pengaturan"]["sembunyi"]
sws = cari(body(p), lambda x: isinstance(x, ft.Switch)); sws[1].on_change(E(C(value=False)))
tombol(body(p), "Aktifkan").on_click(None); f = fields(p); f[0].value = "12"; utama(p); assert "4-6" in pesan(p)
f[0].value = "1234"; utama(p); assert data().punya_pin()
print("pengaturan (nama, tema, sembunyi, PIN) OK")
body(p).controls[0].content.controls[2].content.controls[0].controls[0].on_click(None)
buka(4)
tombol(body(p), "Salin data cadangan").on_click(None); assert p.clip.startswith("{")
cad = p.clip
tombol(body(p), "Ekspor semua transaksi (CSV)").on_click(None)
kotak = cari(body(p), lambda x: isinstance(x, ft.TextField))[0]; kotak.value = "bukan json"
tombol(body(p), "Pulihkan dari cadangan").on_click(None); dlg(p).actions[-1].on_click(None)
kotak.value = cad
tombol(body(p), "Pulihkan dari cadangan").on_click(None); dlg(p).actions[-1].on_click(None)
tombol(body(p), "Hapus semua data").on_click(None); dlg(p).actions[-1].on_click(None)
assert data().d["transaksi"] == []
print("cadangan salin/pulihkan/reset OK")
body(p).controls[0].content.controls[2].content.controls[0].controls[0].on_click(None)
buka(1)
chev = cari(body(p).controls[0], lambda x: isinstance(x, ft.IconButton) and x.icon == ft.Icons.CHEVRON_LEFT)[0]; chev.on_click(None)
tombol(body(p), "Salin laporan").on_click(None); assert "LAPORAN" in p.clip
tombol(body(p), "Ekspor CSV").on_click(None)
body(p).controls[0].content.controls[2].content.controls[0].controls[0].on_click(None)
buka(2); print("laporan & lencana OK")
print("SEMUA ALUR FORMULIR OK")
