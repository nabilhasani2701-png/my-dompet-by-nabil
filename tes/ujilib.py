import os, sys, tempfile, datetime
os.environ["DOMPETKU_JEDA"] = "0"
os.environ["DOMPETKU_DEBUG"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import flet as ft
import main as app
from data import Keuangan, lokasi_data

class Tiruan:
    width = 380
    def __init__(self):
        self.controls = []; self.dialog_terbuka = []; self.clip = None
        self.appbar = self.navigation_bar = self.floating_action_button = None
        self.theme = self.theme_mode = self.bgcolor = None
        self.padding = self.spacing = 0; self.title = ""
    def add(self, *c): self.controls += c
    def clean(self): self.controls = []
    def update(self, *a): pass
    def open(self, d): self.dialog_terbuka.append(d)
    def close(self, d): pass
    def set_clipboard(self, t): self.clip = t
class C:
    def __init__(self, **kw): self.__dict__.update(kw)
class E:
    def __init__(self, control=None): self.control = control

def body(p): return p.controls[0].content
def tab(p, i): p.navigation_bar.on_change(E(C(selected_index=i)))
def dlg(p): return p.dialog_terbuka[-1]
def fields(p): return dlg(p).content.content.controls
def utama(p): dlg(p).actions[-1].on_click(None)
def pesan(p): return fields(p)[-1].value
def anak(c):
    out = []
    for a in ("controls", "content", "actions", "title"):
        v = getattr(c, a, None)
        if isinstance(v, list): out += v
        elif isinstance(v, ft.Control): out.append(v)
    return out
def semua(c):
    yield c
    for a in anak(c): yield from semua(a)
def cari(c, pred): return [x for x in semua(c) if pred(x)]
def tombol(c, teks):
    r = cari(c, lambda x: isinstance(x, (ft.FilledButton, ft.TextButton, ft.OutlinedButton, ft.FilledTonalButton)) and getattr(x, "text", None) == teks)
    assert r, f"tombol '{teks}' tidak ditemukan"
    return r[0]
def pick(grid, nama):
    for c in grid.controls:
        t = [x for x in semua(c) if isinstance(x, ft.Text)]
        if t and t[-1].value == nama:
            c.on_click(None); return
    raise AssertionError(f"pil '{nama}' tidak ada")
def baru_app(isi=True):
    os.environ["FLET_APP_STORAGE_DATA"] = tempfile.mkdtemp()
    hari = datetime.date.today()
    kk = Keuangan(lokasi_data())
    if isi:
        tunai = kk.d["akun"][0]["id"]
        kk.tambah_akun("BCA", "bank", 3_000_000); kk.tambah_akun("Visa", "kartu_kredit", -400_000, 8_000_000)
        bca = kk.d["akun"][1]["id"]; visa = kk.d["akun"][2]["id"]
        for i, (j, kat, jml, ak) in enumerate([("masuk","Gaji",9_000_000,bca),("keluar","Makan & Minum",400_000,tunai),
                ("keluar","Transportasi",150_000,tunai),("keluar","Hiburan & Hobi",600_000,visa),("keluar","Kesehatan",120_000,bca),
                ("keluar","Pakaian & Perawatan",90_000,bca),("keluar","Sewa / KPR & Rumah",2_000_000,bca),("keluar","Tabungan & Investasi",500_000,bca)]):
            kk.tambah_transaksi(j, (hari - datetime.timedelta(days=i % 4)).isoformat(), jml, ak, kat, "tes")
        kk.set_anggaran("Makan & Minum", 300_000); kk.set_anggaran("Hiburan & Hobi", 500_000)
        kk.tambah_target("Umroh", 30_000_000, "2028-12-01", "🕋"); kk.setor_target(kk.d["target"][0]["id"], 2_000_000, hari.isoformat(), bca)
        kk.tambah_utang("hutang", "Bank", 2_000_000); kk.tambah_utang("piutang", "Budi", 500_000)
        kk.tambah_investasi("Emas 10g", "emas", 5_000_000, 5_600_000)
        kk.tambah_berulang("Netflix", "keluar", 54_000, bca, "Langganan Digital", "bulanan", (hari + datetime.timedelta(days=3)).isoformat())
    p = Tiruan(); app.main(p)
    return p, Keuangan(lokasi_data())
def data(): return Keuangan(lokasi_data())
