"""Dompetku - aplikasi keuangan pribadi paling lengkap.

Dibuat dengan Python + Flet. Bisa dijalankan di komputer (VS Code) dan
dibuat menjadi aplikasi Android (APK) yang bisa dibagikan.
"""
import os
import time
from datetime import date, datetime, timedelta

import flet as ft

import kalkulator as kal
from data import (BADGES, FREKUENSI, JENIS_INVESTASI, KELOMPOK_LABEL, NAMA_BULAN, TIPE_AKUN, Keuangan,
                  hari_ini_teks, parse_angka_desimal, parse_tanggal, parse_uang, rp, rp_singkat,
                  tampil_tanggal, tanggal_panjang)
from tema import (BIRU, EMOJI_PILIHAN, EMOJI_TARGET, GRADIEN_UTAMA, HIJAU, IKON_JENIS, LABEL_JENIS, MERAH,
                  ORANYE, PINK, PRIMER, PUTIH, TIPS, UNGU, WARNA_JENIS, WARNA_NADA, gradien)

W = ft.FontWeight
TENGAH = ft.alignment.center
JEDA = float(os.getenv("DOMPETKU_JEDA", "1"))      # 0 = tanpa jeda (dipakai saat pengujian)

JUDUL_LAYAR = {
    "kalkulator": ("Kalkulator", "Alat hitung keuangan pintar"),
    "laporan": ("Laporan", "Ringkasan bulanan dan tahunan"),
    "lencana": ("Lencana & Level", "Rayakan kebiasaan baik Anda"),
    "kategori": ("Kategori", "Atur kategori pemasukan & pengeluaran"),
    "cadangan": ("Cadangan & Data", "Amankan dan pindahkan data Anda"),
    "pengaturan": ("Pengaturan", "Tampilan, profil, dan keamanan"),
    "tentang": ("Tentang", "Dompetku"),
}


def jeda(detik):
    if JEDA > 0:
        time.sleep(detik * JEDA)


def main(page: ft.Page):
    kk = Keuangan()
    kk.proses_berulang()
    hari = date.today()
    s = {"tab": 0, "layar": None, "kalk": None, "y": hari.year, "m": hari.month, "filter": "semua",
         "cari": "", "rencana": "anggaran", "aset": "ringkas", "gen": 0, "fab": None, "badge": []}
    anim = {"muncul": [], "nilai": []}

    page.title = "Dompetku"
    page.padding = 0
    page.spacing = 0
    page.theme = ft.Theme(color_scheme_seed=PRIMER, use_material3=True)
    page.theme_mode = ft.ThemeMode.DARK if kk.d["pengaturan"]["gelap"] else ft.ThemeMode.LIGHT

    body = ft.Column(scroll=ft.ScrollMode.AUTO, spacing=0, expand=True,
                     horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    # ============================================================ GAYA DASAR
    def gelap():
        return page.theme_mode == ft.ThemeMode.DARK

    def bg_halaman():
        return "#100E1D" if gelap() else "#F4F2FC"

    def bg_kartu():
        return "#1B1830" if gelap() else PUTIH

    def redup():
        return "#A9A4C8" if gelap() else "#625F7D"

    def buram(warna, a):
        return ft.Colors.with_opacity(a, warna)

    def tx(teks, size=14, tebal=False, warna=None, **kw):
        return ft.Text(teks, size=size, weight=W.BOLD if tebal else None, color=warna, **kw)

    def sembunyi():
        return kk.d["pengaturan"]["sembunyi"]

    def angka_tampil(nilai):
        return "Rp ••••••" if sembunyi() else rp(nilai)

    # ------------------------------------------------------------ animasi
    def muncul(c):
        """Daftarkan kontrol agar muncul dengan efek memudar + naik (berurutan)."""
        c.opacity = 0
        c.offset = ft.Offset(0, 0.07)
        c.animate_opacity = ft.Animation(450, ft.AnimationCurve.EASE_OUT)
        c.animate_offset = ft.Animation(520, ft.AnimationCurve.EASE_OUT_CUBIC)
        anim["muncul"].append(c)
        return c

    def nilai_anim(c, target, fmt=None):
        """Daftarkan angka/bar/cincin agar 'tumbuh' dari 0 ke target."""
        if fmt:
            c.value = fmt(0)
        else:
            c.value = 0
        anim["nilai"].append((c, target, fmt))
        return c

    def teks_angka(nilai, size=14, tebal=True, warna=None, **kw):
        """Teks uang yang menghitung naik. Saat saldo disembunyikan, tampil statis."""
        t = tx("", size, tebal, warna, **kw)
        if sembunyi():
            t.value = "Rp ••••••"
        else:
            nilai_anim(t, nilai, lambda v: rp(v))
        return t

    def jalankan_animasi(gen, daftar_muncul, daftar_nilai, fab):
        langkah = 14
        try:
            total = max(len(daftar_muncul) * 2 + 8, langkah)
            for tik in range(1, total + 1):
                if gen != s["gen"]:
                    return
                if fab is not None and tik == 2:
                    fab.scale = 1
                for c in daftar_muncul[: tik // 2 + 1]:
                    if c.opacity != 1:
                        c.opacity = 1
                        c.offset = ft.Offset(0, 0)
                p = min(1.0, tik / langkah)
                e = 1 - (1 - p) ** 3
                for c, tgt, fmt in daftar_nilai:
                    c.value = fmt(tgt * e) if fmt else tgt * e
                page.update()
                jeda(0.03)
        except Exception:      # animasi tidak boleh membuat aplikasi macet
            if os.getenv("DOMPETKU_DEBUG"):
                raise
        if gen != s["gen"]:
            return
        for c in daftar_muncul:
            c.opacity = 1
            c.offset = ft.Offset(0, 0)
        for c, tgt, fmt in daftar_nilai:
            c.value = fmt(tgt) if fmt else tgt
        if fab is not None:
            fab.scale = 1
        page.update()

    # ------------------------------------------------------------ komponen dasar
    def isi(*kontrol):
        """Wadah isi halaman di bawah header: jarak samping, ruang untuk tombol, animasi muncul."""
        anak = [muncul(k) for k in kontrol]
        return ft.Container(
            padding=ft.padding.only(left=16, right=16, top=16, bottom=100),
            content=ft.Column(anak, spacing=14, horizontal_alignment=ft.CrossAxisAlignment.STRETCH))

    def kartu(konten, padding=16, gradien_=None, klik=None, radius=22):
        return ft.Container(
            content=konten, padding=padding, border_radius=radius, gradient=gradien_,
            bgcolor=None if gradien_ else bg_kartu(), on_click=klik, ink=bool(klik),
            shadow=None if gelap() else ft.BoxShadow(blur_radius=16, color=buram(ft.Colors.BLACK, 0.07),
                                                     offset=ft.Offset(0, 5)))

    def emoji_ikon(emoji, warna, ukuran=44):
        return ft.Container(width=ukuran, height=ukuran, border_radius=ukuran * 0.34, bgcolor=buram(warna, 0.16),
                            alignment=TENGAH, content=ft.Text(emoji, size=ukuran * 0.5))

    def lingkaran_ikon(ikon, warna, ukuran=44):
        return ft.Container(width=ukuran, height=ukuran, border_radius=ukuran * 0.34, bgcolor=buram(warna, 0.16),
                            alignment=TENGAH, content=ft.Icon(ikon, color=warna, size=ukuran * 0.5))

    def bar(rasio, warna, tinggi=10):
        rasio = max(0.0, min(float(rasio), 1.0))
        pb = ft.ProgressBar(value=rasio, color=warna, bgcolor=buram(warna, 0.16), bar_height=tinggi,
                            border_radius=tinggi / 2)
        return nilai_anim(pb, rasio)

    def cincin(rasio, warna, ukuran, tebal, tengah):
        r = max(0.0, min(float(rasio), 1.0))
        ring = nilai_anim(ft.ProgressRing(value=r, stroke_width=tebal, width=ukuran, height=ukuran, color=warna,
                                          bgcolor=buram(warna, 0.16)), r)
        return ft.Stack([ring, ft.Container(width=ukuran, height=ukuran, alignment=TENGAH, content=tengah)])

    def label_status(teks, warna):
        return ft.Container(content=tx(teks, 11, True, warna), border_radius=20,
                            padding=ft.padding.symmetric(horizontal=10, vertical=3), bgcolor=buram(warna, 0.14))

    def pil(teks, aktif, warna, klik, emoji=None, ikon=None):
        isi_pil = []
        if emoji:
            isi_pil.append(ft.Text(emoji, size=15))
        elif ikon:
            isi_pil.append(ft.Icon(ikon, size=16, color=PUTIH if aktif else warna))
        isi_pil.append(tx(teks, 12, True, PUTIH if aktif else None))
        return ft.Container(
            content=ft.Row(isi_pil, spacing=6, tight=True), on_click=klik, ink=True, border_radius=20,
            padding=ft.padding.symmetric(horizontal=12, vertical=8),
            bgcolor=warna if aktif else buram(warna, 0.10),
            border=ft.border.all(1, warna if aktif else buram(warna, 0.30)))

    def tombol(label, ikon=None, klik=None, warna=PRIMER, garis=False, tonal=False):
        gaya = ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=14),
                              padding=ft.padding.symmetric(horizontal=18, vertical=14),
                              bgcolor=None if garis else (buram(warna, 0.15) if tonal else warna),
                              color=warna if (garis or tonal) else PUTIH,
                              side=ft.BorderSide(1.2, warna) if garis else None)
        kelas = ft.OutlinedButton if garis else ft.FilledButton
        return kelas(label, icon=ikon, on_click=klik, style=gaya)

    def kosong(emoji, judul_k, keterangan, label=None, aksi=None):
        isi_k = [tx(emoji, 54), tx(judul_k, 16, True),
                 tx(keterangan, 13, warna=redup(), text_align=ft.TextAlign.CENTER)]
        if label:
            isi_k.append(tombol(label, ft.Icons.ADD, lambda e: aksi()))
        return kartu(ft.Column(isi_k, spacing=8, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                     padding=ft.padding.symmetric(horizontal=20, vertical=26))

    def info(pesan):
        page.open(ft.SnackBar(content=tx(pesan, 13, warna=PUTIH), behavior=ft.SnackBarBehavior.FLOATING,
                              shape=ft.RoundedRectangleBorder(radius=14)))

    # ---- isian formulir
    def isian(label, nilai="", **kw):
        return ft.TextField(label=label, value=nilai, border_radius=14, filled=True,
                            border_color=ft.Colors.TRANSPARENT, focused_border_color=PRIMER, **kw)

    def isian_uang(label, nilai=""):
        return isian(label, str(nilai) if nilai != "" else "", prefix_text="Rp ", keyboard_type=ft.KeyboardType.NUMBER)

    def isian_angka(label, nilai="", akhiran=""):
        return isian(label, str(nilai), suffix_text=akhiran or None, keyboard_type=ft.KeyboardType.NUMBER)

    def isian_tgl(label="Tanggal (HH-BB-TTTT)", iso=None):
        return isian(label, tampil_tanggal(iso).replace("/", "-") if iso else hari_ini_teks())

    def pilihan(label, opsi, nilai=None, **kw):
        o = [ft.dropdown.Option(key=x[0], text=x[1]) if isinstance(x, tuple) else ft.dropdown.Option(x)
             for x in opsi]
        return ft.Dropdown(label=label, options=o, value=nilai, border_radius=14, filled=True,
                           border_color=ft.Colors.TRANSPARENT, **kw)

    def opsi_akun():
        return [(a["id"], f"{TIPE_AKUN[a['tipe']][1]} {a['nama']}  ({rp(kk.saldo_akun(a['id']))})")
                for a in kk.d["akun"]]

    def opsi_akun_opsional(teks):
        return [("-", teks)] + opsi_akun()

    def nilai_opsional(dropdown):
        return "" if dropdown.value in (None, "-") else dropdown.value

    def konfirmasi(pesan, aksi, label="Ya, lanjut", warna=PRIMER):
        def ya(e):
            page.close(dlg)
            aksi()
        dlg = ft.AlertDialog(
            shape=ft.RoundedRectangleBorder(radius=24), title=tx("Konfirmasi", 18, True), content=tx(pesan, 14),
            actions=[ft.TextButton("Batal", on_click=lambda e: page.close(dlg)),
                     ft.FilledButton(label, on_click=ya, style=ft.ButtonStyle(bgcolor=warna, color=PUTIH))])
        page.open(dlg)

    def lebar_dialog():
        return int(min(420, (page.width or 420) - 24 - 40))

    def form(judul_dlg, kontrol, simpan_fn, label="Simpan", hapus_fn=None, hapus_pesan="",
             emoji="📝", warna=PRIMER):
        """Dialog isian. simpan_fn boleh melempar ValueError -> tampil sebagai pesan merah."""
        pesan = tx("", 12, warna=MERAH)

        def ok(e):
            try:
                simpan_fn()
            except ValueError as ex:
                pesan.value = str(ex)
                page.update()
                return
            page.close(dlg)
            refresh()

        def hapus(e):
            def lakukan():
                hapus_fn()
                page.close(dlg)
                refresh()
            konfirmasi(hapus_pesan or "Hapus data ini?", lakukan, "Ya, hapus", MERAH)

        aksi = [ft.TextButton("Batal", on_click=lambda e: page.close(dlg)),
                ft.FilledButton(label, on_click=ok, style=ft.ButtonStyle(
                    bgcolor=warna, color=PUTIH, shape=ft.RoundedRectangleBorder(radius=12)))]
        if hapus_fn:
            aksi.insert(0, ft.TextButton("Hapus", style=ft.ButtonStyle(color=MERAH), on_click=hapus))
        dlg = ft.AlertDialog(
            modal=True, shape=ft.RoundedRectangleBorder(radius=26),
            inset_padding=ft.padding.symmetric(horizontal=12, vertical=24),
            content_padding=ft.padding.symmetric(horizontal=16, vertical=6),
            title=ft.Row([emoji_ikon(emoji, warna, 38), tx(judul_dlg, 17, True, expand=True)], spacing=10),
            content=ft.Container(width=lebar_dialog(), content=ft.Column(
                [*kontrol, pesan], tight=True, scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH, spacing=12)),
            actions=aksi, actions_alignment=ft.MainAxisAlignment.END)
        page.open(dlg)

    def grid_kategori(jenis_fn, st, sesudah=None):
        """Kotak pilihan kategori berwarna dengan emoji. Mengembalikan (kontrol, fungsi_render)."""
        baris = ft.Row(wrap=True, spacing=8, run_spacing=8)

        def render():
            baris.controls = []
            jenis = jenis_fn()
            for k in kk.daftar_kategori(jenis):
                baris.controls.append(pil(k["nama"], st["kat"] == k["nama"], k["warna"],
                                          lambda e, n=k["nama"]: pilih(n), emoji=k["emoji"]))

        def pilih(n):
            st["kat"] = n
            render()
            if sesudah:
                sesudah()
            page.update()
        render()
        return baris, render

    def pilih_pil(opsi, st, kunci, sesudah=None):
        """Baris pil sekali-pilih. opsi: [(nilai, label, warna, emoji)]."""
        baris = ft.Row(wrap=True, spacing=8, run_spacing=8)

        def render():
            baris.controls = [pil(lab, st[kunci] == v, w, lambda e, v=v: pilih(v), emoji=em)
                              for v, lab, w, em in opsi]

        def pilih(v):
            st[kunci] = v
            render()
            if sesudah:
                sesudah()
            page.update()
        render()
        return baris

    # ------------------------------------------------------------ header & navigasi
    def header(judul_h, sub="", kiri=None, kanan=None, bawah=None):
        atas = ft.Row(
            ([kiri] if kiri else []) + [ft.Column([
                tx(judul_h, 22, True, PUTIH, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                tx(sub, 12, warna=buram(PUTIH, 0.82)) if sub else ft.Container(height=0)],
                spacing=0, expand=True)] + ([kanan] if kanan else []),
            vertical_alignment=ft.CrossAxisAlignment.CENTER)
        konten = ft.Column([atas] + ([bawah] if bawah else []), spacing=12)
        susun = ft.Stack([
            ft.Container(width=170, height=170, border_radius=85, bgcolor=buram(PUTIH, 0.08), right=-50, top=-70),
            ft.Container(width=110, height=110, border_radius=55, bgcolor=buram(PUTIH, 0.06), left=-35, bottom=-40),
            ft.Container(content=konten, padding=ft.padding.only(left=18, right=18, top=16, bottom=26))])
        return ft.Container(content=susun, gradient=GRADIEN_UTAMA, clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                            border_radius=ft.border_radius.only(bottom_left=32, bottom_right=32))

    def nav_bulan():
        def geser(d):
            m, y = s["m"] + d, s["y"]
            if m == 0:
                m, y = 12, y - 1
            if m == 13:
                m, y = 1, y + 1
            s["m"], s["y"] = m, y
            refresh()

        def sekarang(e):
            s["m"], s["y"] = hari.month, hari.year
            refresh()
        return ft.Container(
            bgcolor=buram(PUTIH, 0.17), border_radius=24, padding=ft.padding.symmetric(horizontal=2),
            content=ft.Row([
                ft.IconButton(ft.Icons.CHEVRON_LEFT, icon_color=PUTIH, on_click=lambda e: geser(-1)),
                ft.Container(on_click=sekarang, tooltip="Ketuk untuk kembali ke bulan ini",
                             content=tx(f"{NAMA_BULAN[s['m'] - 1]} {s['y']}", 15, True, PUTIH)),
                ft.IconButton(ft.Icons.CHEVRON_RIGHT, icon_color=PUTIH, on_click=lambda e: geser(1))],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN))

    def mini_ringkas(label, nilai, ikon):
        return ft.Container(
            expand=1, bgcolor=buram(PUTIH, 0.16), border_radius=16, padding=12,
            content=ft.Row([ft.Icon(ikon, color=PUTIH, size=20), ft.Column([
                tx(label, 11, warna=buram(PUTIH, 0.85)), teks_angka(nilai, 13, True, PUTIH)],
                spacing=0, expand=True)], spacing=8))

    def aksi_cepat(ikon, label, warna, fungsi):
        return ft.Container(on_click=lambda e: fungsi(), ink=True, border_radius=16,
                            padding=ft.padding.symmetric(horizontal=6, vertical=4),
                            content=ft.Column([lingkaran_ikon(ikon, warna, 54), tx(label, 11, True)], spacing=6,
                                              horizontal_alignment=ft.CrossAxisAlignment.CENTER))

    def sub_tab(opsi, kunci):
        """Baris pil untuk berpindah sub-halaman. opsi: [(nilai, label, emoji)]."""
        def pindah(v):
            s[kunci] = v
            refresh()
        return ft.Row([pil(lab, s[kunci] == v, PRIMER, lambda e, v=v: pindah(v), emoji=em) for v, lab, em in opsi],
                      scroll=ft.ScrollMode.AUTO, spacing=8)

    def buka_layar(nama, kalk=None):
        s["layar"], s["kalk"] = nama, kalk
        refresh()

    def ke_tab(i, **kw):
        s["tab"], s["layar"] = i, None
        s.update(kw)
        page.navigation_bar.selected_index = i
        refresh()

    # ============================================================ TRANSAKSI (formulir & daftar)
    def form_transaksi(t=None, jenis_awal="keluar"):
        if t and not kk.transaksi_bisa_diubah(t):
            konfirmasi("Transaksi ini dibuat dari menu Investasi sehingga tidak dapat diubah di sini. "
                       "Hapus catatannya saja?", lambda: (kk.hapus_transaksi(t["id"]), refresh()), "Ya, hapus", MERAH)
            return
        st = {"jenis": t["jenis"] if t else jenis_awal,
              "kat": t["kategori"] if (t and t["jenis"] != "transfer") else None}
        jenis_baris = ft.Row(spacing=8, wrap=True)
        jumlah = isian("Jumlah", str(t["jumlah"]) if t else "", prefix_text="Rp ", text_size=24,
                       keyboard_type=ft.KeyboardType.NUMBER, text_style=ft.TextStyle(weight=W.BOLD))
        cepat = ft.Row(wrap=True, spacing=6, run_spacing=6)
        tgl = isian_tgl(iso=t["tanggal"] if t else None)
        tgl_cepat = ft.Row(spacing=6)
        akun = pilihan("Akun", opsi_akun(), t["akun"] if t else kk.d["akun"][0]["id"])
        tujuan = pilihan("Ke akun", opsi_akun(), t.get("tujuan") if t else None)
        catatan = isian("Catatan (opsional)", t["catatan"] if t else "")
        label_kat = tx("Kategori", 12, True, warna=redup())
        kat_grid, kat_render = grid_kategori(lambda: "masuk" if st["jenis"] == "masuk" else "keluar", st)

        def tambah_jumlah(x):
            try:
                sekarang = parse_uang(jumlah.value or "0", boleh_nol=True)
            except ValueError:
                sekarang = 0
            jumlah.value = str(sekarang + x)
            page.update()
        cepat.controls = [pil(f"+{rp_singkat(x)}", False, PRIMER, lambda e, x=x: tambah_jumlah(x))
                          for x in (10000, 20000, 50000, 100000, 500000)]

        def set_tgl(d):
            tgl.value = d.strftime("%d-%m-%Y")
            page.update()
        tgl_cepat.controls = [
            pil("Hari ini", False, BIRU, lambda e: set_tgl(date.today()), ikon=ft.Icons.TODAY),
            pil("Kemarin", False, BIRU, lambda e: set_tgl(date.today() - timedelta(days=1)), ikon=ft.Icons.HISTORY)]

        def render(update=True):
            jenis_baris.controls = [
                pil(LABEL_JENIS[j], st["jenis"] == j, WARNA_JENIS[j], lambda e, j=j: pilih_jenis(j), ikon=IKON_JENIS[j])
                for j in ("keluar", "masuk", "transfer")]
            transfer = st["jenis"] == "transfer"
            kat_render()
            label_kat.visible = kat_grid.visible = not transfer
            tujuan.visible = transfer
            akun.label = "Dari akun" if transfer else "Akun"
            if update:
                page.update()

        def pilih_jenis(j):
            if st["jenis"] != j:
                st["jenis"], st["kat"] = j, None
            render()
        render(update=False)

        def simpan():
            args = dict(jenis=st["jenis"], tanggal=parse_tanggal(tgl.value), jumlah=parse_uang(jumlah.value),
                        akun_id=akun.value, kategori=st["kat"] or "", catatan=catatan.value or "",
                        tujuan=tujuan.value)
            if t:
                kk.ubah_transaksi(t["id"], **args)
            else:
                kk.tambah_transaksi(**args)
            info("Transaksi disimpan ✔")

        form("Ubah transaksi" if t else "Catat transaksi",
             [jenis_baris, jumlah, cepat, label_kat, kat_grid, tgl, tgl_cepat, akun, tujuan, catatan],
             simpan, emoji="🧾", warna=WARNA_JENIS[st["jenis"]],
             hapus_fn=(lambda: kk.hapus_transaksi(t["id"])) if t else None, hapus_pesan="Hapus transaksi ini?")

    def baris_transaksi(trx):
        kat = kk.info_kategori(trx["jenis"], trx["kategori"])
        tanda = {"masuk": "+", "keluar": "-", "transfer": ""}[trx["jenis"]]
        sub = [kk.nama_akun(trx["akun"]) + (f" → {kk.nama_akun(trx.get('tujuan'))}" if trx["jenis"] == "transfer" else "")]
        if trx.get("otomatis"):
            sub.append("🔁 otomatis")
        kolom = [tx(trx["kategori"], 14, True), tx(" • ".join(sub), 12, warna=redup())]
        if trx.get("catatan"):
            kolom.append(tx(trx["catatan"], 12, warna=redup(), italic=True, max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS))
        return ft.Container(
            on_click=lambda e: form_transaksi(trx), ink=True, border_radius=16,
            padding=ft.padding.symmetric(horizontal=12, vertical=10),
            content=ft.Row([emoji_ikon(kat["emoji"], kat["warna"]), ft.Column(kolom, spacing=1, expand=True),
                            tx(f"{tanda}{rp(trx['jumlah'])}", 13, True, WARNA_JENIS[trx["jenis"]])], spacing=12))

    def daftar_berkelompok(data):
        if not data:
            return [kosong("🧾", "Belum ada transaksi", "Tekan tombol Catat untuk mulai mencatat uang masuk dan keluar.",
                           "Catat transaksi", lambda: form_transaksi())]
        grup = {}
        for trx in data:
            grup.setdefault(trx["tanggal"], []).append(trx)
        hasil = []
        for tgl, items in grup.items():
            net = sum(x["jumlah"] if x["jenis"] == "masuk" else -x["jumlah"] if x["jenis"] == "keluar" else 0
                      for x in items)
            hasil.append(ft.Row([tx(tanggal_panjang(tgl, hari), 12, True, redup()),
                                 tx(("+" if net > 0 else "") + rp(net) if net else "", 12, True,
                                    HIJAU if net > 0 else MERAH)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN))
            hasil.append(kartu(ft.Column([baris_transaksi(x) for x in items], spacing=0),
                               padding=ft.padding.symmetric(vertical=4, horizontal=2)))
        return hasil

    def view_transaksi():
        r = kk.ringkasan(s["y"], s["m"])
        daftar = ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        ket = tx("", 12, warna=redup())

        def isi_daftar(update=True):
            jf = None if s["filter"] == "semua" else s["filter"]
            data = kk.transaksi_bulan(s["y"], s["m"], jf)
            q = s["cari"].lower().strip()
            if q:
                data = [x for x in data if q in (x["kategori"] + x.get("catatan", "")).lower()]
            daftar.controls = daftar_berkelompok(data)
            ket.value = f"{len(data)} transaksi"
            if update:
                page.update()

        def pilih(f):
            s["filter"] = f
            refresh()

        def cari(e):
            s["cari"] = e.control.value or ""
            isi_daftar()
        isi_daftar(update=False)
        head = header("Transaksi", "Riwayat uang masuk dan keluar", bawah=ft.Column([
            nav_bulan(), ft.Row([mini_ringkas("Masuk", r["masuk"], ft.Icons.TRENDING_UP),
                                 mini_ringkas("Keluar", r["keluar"], ft.Icons.TRENDING_DOWN)], spacing=10)], spacing=10))
        filt = ft.Row([pil("Semua", s["filter"] == "semua", PRIMER, lambda e: pilih("semua")),
                       pil("Masuk", s["filter"] == "masuk", HIJAU, lambda e: pilih("masuk")),
                       pil("Keluar", s["filter"] == "keluar", MERAH, lambda e: pilih("keluar")),
                       pil("Transfer", s["filter"] == "transfer", BIRU, lambda e: pilih("transfer"))],
                      spacing=8, scroll=ft.ScrollMode.AUTO)
        return [head, isi(filt, isian("Cari kategori atau catatan", s["cari"], prefix_icon=ft.Icons.SEARCH,
                                      on_change=cari), ket, daftar)]

    # ============================================================ BERANDA
    def langkah_awal():
        langkah = [
            ("Isi nama panggilan Anda", bool(kk.nama()), lambda: buka_layar("pengaturan")),
            ("Atur saldo awal akun", any(a["saldo_awal"] != 0 for a in kk.d["akun"]) or bool(kk.d["transaksi"]),
             lambda: ke_tab(3, aset="akun")),
            ("Catat transaksi pertama", bool(kk.d["transaksi"]), lambda: form_transaksi()),
            ("Buat anggaran bulanan", bool(kk.d["anggaran"]), lambda: ke_tab(2, rencana="anggaran")),
            ("Buat target tabungan", bool(kk.d["target"]), lambda: ke_tab(2, rencana="target"))]
        if all(x[1] for x in langkah) or len(kk.d["transaksi"]) > 15:
            return None
        baris = []
        for nama, selesai, aksi in langkah:
            baris.append(ft.Container(
                on_click=(lambda e, a=aksi: a()), ink=True, border_radius=12,
                padding=ft.padding.symmetric(vertical=6, horizontal=4),
                content=ft.Row([ft.Icon(ft.Icons.CHECK_CIRCLE if selesai else ft.Icons.RADIO_BUTTON_UNCHECKED,
                                        color=HIJAU if selesai else redup(), size=22),
                                tx(nama, 14, not selesai, redup() if selesai else None, expand=True),
                                ft.Icon(ft.Icons.CHEVRON_RIGHT, size=18, color=redup())], spacing=10)))
        n = sum(1 for x in langkah if x[1])
        return kartu(ft.Column([ft.Row([tx("🚀 Mulai dalam 5 langkah", 15, True), label_status(f"{n}/5", PRIMER)],
                                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                                bar(n / 5, PRIMER, 8), *baris], spacing=8))

    def kartu_streak():
        n = kk.streak()
        lv = kk.level()
        titik = []
        for _, huruf, ada in kk.pekan_terakhir():
            titik.append(ft.Column([
                ft.Container(width=32, height=32, border_radius=16, alignment=TENGAH,
                             bgcolor=ORANYE if ada else buram(redup(), 0.18), content=ft.Text("🔥" if ada else "", size=15)),
                tx(huruf, 10, warna=redup())], spacing=3, horizontal_alignment=ft.CrossAxisAlignment.CENTER))
        atas = ft.Row([
            ft.Text("🔥" if n > 0 else "💤", size=32),
            ft.Column([tx(f"{n} hari beruntun" if n else "Mulai streak hari ini!", 15, True),
                       tx(f"Rekor terbaik: {kk.streak_terbaik()} hari", 11, warna=redup())], spacing=0, expand=True),
            label_status(f"Lv {lv['level']} • {lv['nama']}", UNGU)], spacing=10)
        xp = f"{lv['xp']} XP" + (f" • {lv['berikut'] - lv['xp']} XP lagi ke level berikutnya" if lv["berikut"]
                                 else " • Level tertinggi! 🎉")
        return kartu(ft.Column([atas, ft.Row(titik, alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                                bar(lv["progres"], UNGU, 8), tx(xp, 11, warna=redup())], spacing=12))

    def kartu_wawasan(w):
        warna = WARNA_NADA[w["nada"]]
        return kartu(ft.Row([emoji_ikon(w["emoji"], warna, 42), ft.Column([
            tx(w["judul"], 13, True, warna), tx(w["teks"], 12, warna=redup())], spacing=2, expand=True)], spacing=12),
            padding=14)

    def kartu_tagihan():
        daftar = kk.tagihan_mendatang(14)[:4]
        if not daftar:
            return None
        baris = []
        for tgl, b in daftar:
            sisa = (tgl - hari).days
            kat = kk.info_kategori(b["jenis"], b["kategori"])
            baris.append(ft.Row([
                emoji_ikon(kat["emoji"], kat["warna"], 38),
                ft.Column([tx(b["nama"], 13, True), tx("Hari ini" if sisa == 0 else f"Dalam {sisa} hari • {tampil_tanggal(tgl.isoformat())}",
                                                         11, warna=redup())], spacing=0, expand=True),
                tx(("+" if b["jenis"] == "masuk" else "-") + rp(b["jumlah"]), 12, True, WARNA_JENIS[b["jenis"]])],
                spacing=10))
        return kartu(ft.Column([tx("📆 Segera jatuh tempo", 15, True), *baris], spacing=10))

    def kartu_skor(y, m):
        sk = kk.skor_kesehatan(y, m)
        if not sk:
            return kartu(ft.Row([emoji_ikon("❤️", MERAH, 48), ft.Column([
                tx("Skor kesehatan keuangan", 14, True),
                tx("Catat beberapa transaksi dulu agar skor bisa dihitung.", 12, warna=redup())],
                spacing=2, expand=True)], spacing=12))
        warna = HIJAU if sk["skor"] >= 80 else BIRU if sk["skor"] >= 60 else ORANYE if sk["skor"] >= 40 else MERAH
        angka = nilai_anim(tx("0", 26, True, warna), sk["skor"], lambda v: str(int(round(v))))
        tengah = ft.Column([angka, tx("dari 100", 9, warna=redup())], spacing=0, alignment=ft.MainAxisAlignment.CENTER,
                           horizontal_alignment=ft.CrossAxisAlignment.CENTER)
        rincian = []
        if sk["rasio"] is not None:
            rincian.append(tx(f"Menabung: {sk['rasio'] * 100:.0f}% (target 20%)", 12, warna=redup()))
        if sk["bulan_dana"] is not None:
            rincian.append(tx(f"Dana darurat: ±{sk['bulan_dana']:.1f} bulan (target 6)", 12, warna=redup()))
        return kartu(ft.Row([cincin(sk["skor"] / 100, warna, 90, 9, tengah), ft.Column([
            tx("Skor kesehatan keuangan", 14, True), label_status(sk["label"], warna), *rincian],
            spacing=5, expand=True)], spacing=16))

    def kartu_pie(r):
        if not r["per_kategori"]:
            return None
        item = list(r["per_kategori"].items())
        atas = item[:5]
        sisa = sum(v for _, v in item[5:])
        if sisa:
            atas.append(("Lainnya", sisa))
        total = r["keluar"]
        bagian, legenda = [], []
        for n, v in atas:
            info_k = kk.info_kategori("keluar", n)
            warna = "#94A3B8" if n == "Lainnya" else info_k["warna"]
            emoji = "📦" if n == "Lainnya" else info_k["emoji"]
            persen = v / total * 100
            bagian.append(ft.PieChartSection(v, title=f"{persen:.0f}%" if persen >= 8 else "", color=warna, radius=46,
                                             title_style=ft.TextStyle(size=11, weight=W.BOLD, color=PUTIH)))
            legenda.append(ft.Row([ft.Container(width=10, height=10, border_radius=5, bgcolor=warna),
                                   ft.Text(emoji, size=13), tx(n, 13, expand=True), tx(rp(v), 12, True)], spacing=8))
        grafik = ft.Stack([
            ft.PieChart(sections=bagian, sections_space=2, center_space_radius=48, height=190),
            ft.Container(left=0, right=0, top=0, bottom=0, alignment=TENGAH, content=ft.Column(
                [tx("Total", 11, warna=redup()), tx(rp_singkat(total), 16, True)], spacing=0, tight=True,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER))])
        return kartu(ft.Column([tx("Pengeluaran per kategori", 15, True), grafik, *legenda], spacing=8))

    def grafik_batang(data, judul_g, legenda_g):
        """data: [(label, nilai_1, nilai_2 | None)] -> kartu batang sederhana."""
        mx = max([max(abs(a), abs(b or 0)) for _, a, b in data] + [0])
        if mx == 0:
            return None
        H = 110

        def batang(nilai, warna):
            return ft.Container(width=11, height=max(4, int(abs(nilai) / mx * H)) if nilai else 4,
                                bgcolor=warna if nilai else buram(warna, 0.25),
                                border_radius=ft.border_radius.only(top_left=6, top_right=6))
        kolom = []
        for lab, a, b in data:
            if b is None:
                bar_ = [batang(a, HIJAU if a >= 0 else MERAH)]
            else:
                bar_ = [batang(a, HIJAU), batang(b, MERAH)]
            kolom.append(ft.Column([ft.Row(bar_, spacing=3, vertical_alignment=ft.CrossAxisAlignment.END),
                                    tx(lab, 11, warna=redup())], spacing=4,
                                   horizontal_alignment=ft.CrossAxisAlignment.CENTER))
        return kartu(ft.Column([ft.Row([tx(judul_g, 15, True), legenda_g], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                                ft.Row(kolom, alignment=ft.MainAxisAlignment.SPACE_AROUND,
                                       vertical_alignment=ft.CrossAxisAlignment.END)], spacing=14))

    def legenda_masuk_keluar():
        return ft.Row([ft.Container(width=9, height=9, border_radius=5, bgcolor=HIJAU), tx("Masuk", 11),
                       ft.Container(width=9, height=9, border_radius=5, bgcolor=MERAH), tx("Keluar", 11)], spacing=6)

    def carousel_akun():
        kartu_list = []
        for i, a in enumerate(kk.d["akun"]):
            emoji = TIPE_AKUN[a["tipe"]][1]
            saldo = kk.saldo_akun(a["id"])
            kartu_list.append(ft.Container(
                width=172, padding=14, border_radius=20, gradient=gradien(i), ink=True,
                on_click=lambda e: ke_tab(3, aset="akun"),
                content=ft.Column([ft.Text(emoji, size=24),
                                   tx(a["nama"], 13, warna=buram(PUTIH, 0.9), max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                                   teks_angka(saldo, 16, True, PUTIH)], spacing=4)))
        return ft.Row(kartu_list, scroll=ft.ScrollMode.AUTO, spacing=12)

    def view_beranda():
        y, m = s["y"], s["m"]
        r = kk.ringkasan(y, m)
        kay = kk.kekayaan()
        jam = datetime.now().hour
        sapa = "Selamat pagi" if jam < 11 else "Selamat siang" if jam < 15 else "Selamat sore" if jam < 18 else "Selamat malam"

        def ganti_sembunyi(e):
            kk.set_sembunyi(not sembunyi())
            refresh()

        def ganti_tema(e):
            kk.set_gelap(not gelap())
            page.theme_mode = ft.ThemeMode.DARK if kk.d["pengaturan"]["gelap"] else ft.ThemeMode.LIGHT
            refresh()
        bawah = ft.Column([
            nav_bulan(), ft.Container(height=2),
            tx("Kekayaan bersih", 12, warna=buram(PUTIH, 0.85)),
            ft.Row([ft.Container(expand=True, content=teks_angka(kay["bersih"], 32, True, PUTIH)),
                    ft.IconButton(ft.Icons.VISIBILITY_OFF if sembunyi() else ft.Icons.VISIBILITY, icon_color=PUTIH,
                                  on_click=ganti_sembunyi, tooltip="Sembunyikan / tampilkan saldo")]),
            ft.Row([mini_ringkas("Pemasukan", r["masuk"], ft.Icons.SOUTH_WEST),
                    mini_ringkas("Pengeluaran", r["keluar"], ft.Icons.NORTH_EAST)], spacing=10)], spacing=4)
        nama = kk.nama()
        head = header(f"{sapa}{', ' + nama if nama else ''} 👋", "Yuk, rapikan keuanganmu hari ini", bawah=bawah,
                      kanan=ft.IconButton(ft.Icons.LIGHT_MODE if gelap() else ft.Icons.DARK_MODE, icon_color=PUTIH,
                                          on_click=ganti_tema, tooltip="Ganti tema"))
        cepat = kartu(ft.Row([
            aksi_cepat(ft.Icons.ADD_CIRCLE, "Pemasukan", HIJAU, lambda: form_transaksi(jenis_awal="masuk")),
            aksi_cepat(ft.Icons.REMOVE_CIRCLE, "Pengeluaran", MERAH, lambda: form_transaksi(jenis_awal="keluar")),
            aksi_cepat(ft.Icons.SWAP_HORIZ, "Transfer", BIRU, lambda: form_transaksi(jenis_awal="transfer")),
            aksi_cepat(ft.Icons.CALCULATE, "Kalkulator", ORANYE, lambda: buka_layar("kalkulator"))],
            alignment=ft.MainAxisAlignment.SPACE_AROUND), padding=ft.padding.symmetric(vertical=12, horizontal=4))
        bagian = [cepat, kartu_streak()]
        awal = langkah_awal()
        if awal:
            bagian.append(awal)
        wawasan = kk.wawasan(y, m)[:3]
        if wawasan:
            bagian.append(tx("💡 Wawasan untukmu", 16, True))
            bagian += [kartu_wawasan(w) for w in wawasan]
        tagihan = kartu_tagihan()
        if tagihan:
            bagian.append(tagihan)
        bagian.append(kartu_skor(y, m))
        bagian += [tx("Akun & dompet", 16, True), carousel_akun()]
        peringatan = [x for x in kk.status_anggaran(y, m) if x["persen"] >= 0.8]
        if peringatan:
            bagian.append(tx("⚠️ Perhatian anggaran", 16, True))
            bagian += [kartu_anggaran(x, ringkas=True) for x in peringatan]
        for k in (kartu_pie(r), grafik_batang(kk.tren_bulan(y, m, 6), "Arus kas 6 bulan", legenda_masuk_keluar()),
                  grafik_batang([(lab, v, None) for lab, v in kk.tren_saldo(y, m, 6)], "Saldo akhir bulan",
                                tx("semua akun", 11, warna=redup()))):
            if k:
                bagian.append(k)
        bagian.append(kartu(ft.Row([emoji_ikon("💡", ORANYE, 44), ft.Column([
            tx("Tips hari ini", 13, True), tx(TIPS[hari.toordinal() % len(TIPS)], 12, warna=redup())],
            spacing=2, expand=True)], spacing=12)))
        terakhir = kk.transaksi_bulan(y, m)[:5]
        if terakhir:
            bagian.append(ft.Row([tx("Transaksi terakhir", 16, True),
                                  ft.TextButton("Lihat semua", on_click=lambda e: ke_tab(1))],
                                 alignment=ft.MainAxisAlignment.SPACE_BETWEEN))
            bagian.append(kartu(ft.Column([baris_transaksi(x) for x in terakhir], spacing=0),
                                padding=ft.padding.symmetric(vertical=4, horizontal=2)))
        return [head, isi(*bagian)]

    # ============================================================ RENCANA: anggaran, target, berulang
    def form_anggaran(kategori_awal=None):
        st = {"kat": kategori_awal}
        batas = isian_uang("Batas per bulan (isi 0 untuk menghapus)", kk.d["anggaran"].get(kategori_awal, ""))

        def sesudah():
            batas.value = str(kk.d["anggaran"].get(st["kat"], ""))
        grid, _ = grid_kategori(lambda: "keluar", st, sesudah)

        def simpan():
            if not st["kat"]:
                raise ValueError("Pilih kategori.")
            kk.set_anggaran(st["kat"], parse_uang(batas.value, boleh_nol=True))
            info("Anggaran disimpan ✔")
        form("Atur anggaran", [tx("Pilih kategori", 12, True, redup()), grid, batas], simpan, emoji="🎯", warna=UNGU)

    def kartu_anggaran(x, ringkas=False):
        kat = kk.info_kategori("keluar", x["kategori"])
        lewat = x["sisa"] < 0
        warna = MERAH if x["persen"] >= 1 else ORANYE if x["persen"] >= 0.8 else HIJAU
        status = "Lewat batas" if x["persen"] >= 1 else "Hampir habis" if x["persen"] >= 0.8 else "Aman"
        isi_k = ft.Column([
            ft.Row([emoji_ikon(kat["emoji"], kat["warna"], 40), ft.Column([
                tx(x["kategori"], 14, True), tx(f"{rp(x['terpakai'])} dari {rp(x['batas'])}", 12, warna=redup())],
                spacing=0, expand=True), label_status(status, warna)], spacing=10),
            bar(x["persen"], warna),
            tx(f"Lewat {rp(-x['sisa'])}" if lewat else f"Sisa {rp(x['sisa'])} • terpakai {x['persen'] * 100:.0f}%",
               12, True, warna)], spacing=10)
        return kartu(isi_k, klik=None if ringkas else (lambda e, k=x["kategori"]: form_anggaran(k)))

    def kartu_503020(y, m):
        a = kk.analisis_503020(y, m)
        if a["masuk"] <= 0:
            return kartu(ft.Row([emoji_ikon("⚖️", PRIMER, 44), ft.Column([
                tx("Analisis 50 / 30 / 20", 14, True),
                tx("Catat pemasukan bulan ini untuk melihat pembagian kebutuhan, keinginan, dan tabungan.", 12,
                   warna=redup())], spacing=2, expand=True)], spacing=12))
        baris = []
        for emoji, nama, p, ideal, maks in (("🏠", "Kebutuhan", a["p_kebutuhan"], 50, True),
                                            ("🎉", "Keinginan", a["p_keinginan"], 30, True),
                                            ("💰", "Tabungan", a["p_tabungan"], 20, False)):
            baik = (p <= ideal) if maks else (p >= ideal)
            warna = HIJAU if baik else ORANYE
            baris.append(ft.Column([
                ft.Row([tx(f"{emoji} {nama}", 13, True), tx(f"{p:.0f}% • ideal {'≤' if maks else '≥'}{ideal}%", 12, True, warna)],
                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN), bar(max(p, 0) / 100, warna, 8)], spacing=4))
        return kartu(ft.Column([tx("⚖️ Analisis 50 / 30 / 20", 15, True), *baris], spacing=12))

    def form_target(t=None):
        st = {"emoji": t["emoji"] if t else "🎯"}
        nama = isian("Nama target (mis. Umroh, Motor, Dana Darurat)", t["nama"] if t else "")
        jumlah = isian_uang("Jumlah target", t["target"] if t else "")
        tenggat = isian("Target tercapai tanggal (opsional, HH-BB-TTTT)",
                        tampil_tanggal(t["tenggat"]).replace("/", "-") if t and t["tenggat"] else "")
        emoji_baris = pilih_pil([(e, "", PRIMER, e) for e in EMOJI_TARGET], st, "emoji")

        def simpan():
            tg = parse_tanggal(tenggat.value) if (tenggat.value or "").strip() else ""
            if t:
                kk.ubah_target(t["id"], nama.value or "", parse_uang(jumlah.value), tg, st["emoji"])
            else:
                kk.tambah_target(nama.value or "", parse_uang(jumlah.value), tg, st["emoji"])
            info("Target disimpan ✔")
        form("Ubah target" if t else "Target baru", [nama, tx("Pilih ikon", 12, True, redup()), emoji_baris, jumlah, tenggat],
             simpan, emoji="🐷", warna=HIJAU, hapus_fn=(lambda: kk.hapus_target(t["id"])) if t else None,
             hapus_pesan="Hapus target ini?")

    def form_setor(t):
        sisa = max(t["target"] - t["terkumpul"], 0)
        jumlah = isian_uang("Jumlah setoran")
        tgl = isian_tgl()
        akun = pilihan("Ambil dari akun (opsional)", opsi_akun_opsional("(jangan kurangi saldo akun)"), "-")

        def simpan():
            kk.setor_target(t["id"], parse_uang(jumlah.value), parse_tanggal(tgl.value), nilai_opsional(akun))
            info("Setoran tercatat ✔")
        form(f"Setor ke {t['nama']}", [tx(f"Kurang {rp(sisa)} lagi menuju target", 12, warna=redup()), jumlah, tgl, akun],
             simpan, "Setor", emoji=t["emoji"], warna=HIJAU)

    def form_tarik(t):
        jumlah = isian_uang("Jumlah yang ditarik")

        def simpan():
            kk.tarik_target(t["id"], parse_uang(jumlah.value))
            info("Dana ditarik dari target ✔")
        form(f"Tarik dari {t['nama']}", [tx(f"Terkumpul {rp(t['terkumpul'])}", 12, warna=redup()), jumlah],
             simpan, "Tarik", emoji=t["emoji"], warna=ORANYE)

    def form_berulang():
        st = {"jenis": "keluar", "kat": None, "frek": "bulanan"}
        nama = isian("Nama (mis. Netflix, Gaji, Cicilan motor)")
        jumlah = isian_uang("Jumlah")
        akun = pilihan("Akun", opsi_akun(), kk.d["akun"][0]["id"])
        mulai = isian_tgl("Tanggal mulai / jatuh tempo pertama (HH-BB-TTTT)")
        grid, render_kat = grid_kategori(lambda: st["jenis"], st)

        def ganti_jenis():
            st["kat"] = None
            render_kat()
        jenis_baris = pilih_pil([("keluar", "Pengeluaran", MERAH, None), ("masuk", "Pemasukan", HIJAU, None)], st, "jenis",
                                ganti_jenis)
        frek_baris = pilih_pil([(k, v, BIRU, None) for k, v in FREKUENSI.items()], st, "frek")

        def simpan():
            kk.tambah_berulang(nama.value or "", st["jenis"], parse_uang(jumlah.value), akun.value, st["kat"] or "",
                               st["frek"], parse_tanggal(mulai.value))
            kk.proses_berulang()
            info("Transaksi berulang disimpan ✔")
        form("Transaksi berulang", [nama, jenis_baris, jumlah, tx("Kategori", 12, True, redup()), grid, akun,
                                    tx("Diulang setiap", 12, True, redup()), frek_baris, mulai,
                                    tx("Jika tanggal mulai sudah lewat, transaksi susulan dibuat otomatis.", 11, warna=redup())],
             simpan, emoji="🔁", warna=BIRU)

    def bulanan_setara(b):
        faktor = {"harian": 30, "mingguan": 52 / 12, "bulanan": 1, "tahunan": 1 / 12}[b["frekuensi"]]
        return b["jumlah"] * faktor

    def view_rencana():
        y, m = s["y"], s["m"]
        sub = s["rencana"]
        tabs = sub_tab([("anggaran", "Anggaran", "🎯"), ("target", "Target", "🐷"), ("berulang", "Berulang", "🔁")],
                       "rencana")
        if sub == "anggaran":
            status = kk.status_anggaran(y, m)
            bawah = [nav_bulan()]
            if status:
                tb = sum(x["batas"] for x in status)
                tp = sum(x["terpakai"] for x in status)
                bawah += [tx(f"{rp(tp)} dari {rp(tb)}", 18, True, PUTIH), bar(tp / tb, PUTIH, 8),
                          tx(f"Sisa anggaran: {rp(tb - tp)}" if tb >= tp else f"Melebihi anggaran {rp(tp - tb)}", 12,
                             warna=buram(PUTIH, 0.9))]
            head = header("Rencana", "Anggaran, target, dan tagihan rutin", bawah=ft.Column(bawah, spacing=8))
            konten = [tabs, kartu_503020(y, m)]
            if status:
                konten.append(tx("Ketuk kartu untuk mengubah anggaran", 12, warna=redup()))
                konten += [kartu_anggaran(x) for x in status]
            else:
                konten.append(kosong("🎯", "Belum ada anggaran", "Tetapkan batas belanja per kategori agar pengeluaran terkendali.",
                                     "Buat anggaran", lambda: form_anggaran()))
        elif sub == "target":
            total = sum(x["terkumpul"] for x in kk.d["target"])
            head = header("Rencana", "Anggaran, target, dan tagihan rutin", bawah=ft.Column([
                tx("Total terkumpul di semua target", 12, warna=buram(PUTIH, 0.85)),
                teks_angka(total, 28, True, PUTIH)], spacing=2))
            konten = [tabs]
            rata = kk.rata_pengeluaran(y, m)
            if rata > 0:
                ideal = rata * 6
                saldo = max(kk.total_saldo() + kk.total_investasi(), 0)
                persen = saldo / ideal
                konten.append(kartu(ft.Column([
                    ft.Row([ft.Text("🛟", size=22), tx("Dana darurat Anda", 15, True, PUTIH)], spacing=8),
                    tx(f"Rata-rata pengeluaran: {rp(rata)}/bulan • ideal 6 bulan: {rp(ideal)}", 12, warna=buram(PUTIH, 0.9)),
                    bar(persen, PUTIH, 9),
                    tx(f"Aset likuid + investasi {rp(saldo)} • {min(persen * 100, 999):.0f}% dari ideal", 12, True, PUTIH)],
                    spacing=8), gradien_=gradien(1)))
            for t in kk.d["target"]:
                persen = t["terkumpul"] / t["target"] if t["target"] else 0
                warna = HIJAU if persen >= 1 else BIRU
                persen_txt = nilai_anim(tx("0%", 13, True, warna), persen, lambda v: f"{v * 100:.0f}%")
                kolom = [tx(f"{t['emoji']} {t['nama']}", 15, True),
                         tx(f"{rp(t['terkumpul'])} dari {rp(t['target'])}", 12, warna=redup())]
                if persen >= 1:
                    kolom.append(label_status("🎉 Target tercapai", HIJAU))
                elif t["tenggat"]:
                    try:
                        tg = datetime.strptime(t["tenggat"], "%Y-%m-%d").date()
                        bln = max((tg.year - hari.year) * 12 + tg.month - hari.month, 1)
                        kolom.append(tx(f"Sampai {tampil_tanggal(t['tenggat'])}: menabung ±{rp((t['target'] - t['terkumpul']) / bln)}/bulan",
                                        12, True, ORANYE))
                    except ValueError:
                        pass
                konten.append(kartu(ft.Column([
                    ft.Row([cincin(persen, warna, 66, 7, persen_txt), ft.Column(kolom, spacing=4, expand=True)], spacing=14),
                    ft.Row([tombol("Setor", ft.Icons.ADD, lambda e, t=t: form_setor(t), HIJAU, tonal=True),
                            ft.TextButton("Tarik", on_click=lambda e, t=t: form_tarik(t)),
                            ft.TextButton("Ubah", on_click=lambda e, t=t: form_target(t))], wrap=True)], spacing=8)))
            if not kk.d["target"]:
                konten.append(kosong("🐷", "Belum ada target tabungan", "Buat target seperti Umroh, kendaraan, atau dana pendidikan.",
                                     "Buat target", lambda: form_target()))
        else:
            aktif = [b for b in kk.d["berulang"] if b.get("aktif", True)]
            keluar_rutin = sum(bulanan_setara(b) for b in aktif if b["jenis"] == "keluar")
            masuk_rutin = sum(bulanan_setara(b) for b in aktif if b["jenis"] == "masuk")
            head = header("Rencana", "Anggaran, target, dan tagihan rutin", bawah=ft.Row([
                mini_ringkas("Masuk rutin/bln", masuk_rutin, ft.Icons.SOUTH_WEST),
                mini_ringkas("Keluar rutin/bln", keluar_rutin, ft.Icons.NORTH_EAST)], spacing=10))
            konten = [tabs, tx("Transaksi berulang dicatat otomatis saat jatuh tempo (gaji, langganan, cicilan).", 12,
                               warna=redup())]
            for b in kk.d["berulang"]:
                kat = kk.info_kategori(b["jenis"], b["kategori"])
                nxt = kk.berikutnya(b)
                selisih = (nxt - hari).days
                ket = ("Dijeda" if not b.get("aktif", True) else
                       f"Berikutnya {tampil_tanggal(nxt.isoformat())} ({'hari ini' if selisih == 0 else f'{selisih} hari lagi'})")

                def ganti(e, b=b):
                    kk.set_berulang_aktif(b["id"], e.control.value)
                    refresh()
                konten.append(kartu(ft.Column([
                    ft.Row([emoji_ikon(kat["emoji"], kat["warna"], 42), ft.Column([
                        tx(b["nama"], 14, True),
                        tx(f"{rp(b['jumlah'])} • {FREKUENSI[b['frekuensi']]} • {b['kategori']}", 12, warna=redup())],
                        spacing=0, expand=True), ft.Switch(value=b.get("aktif", True), on_change=ganti)], spacing=10),
                    tx(ket, 12, True, WARNA_JENIS[b["jenis"]] if b.get("aktif", True) else redup()),
                    ft.Row([ft.TextButton("Hapus", style=ft.ButtonStyle(color=MERAH), on_click=lambda e, b=b: konfirmasi(
                        f"Hapus \"{b['nama']}\"? Transaksi yang sudah tercatat tetap ada.",
                        lambda: (kk.hapus_berulang(b["id"]), refresh()), "Ya, hapus", MERAH))])], spacing=6)))
            if not kk.d["berulang"]:
                konten.append(kosong("🔁", "Belum ada transaksi berulang", "Catat gaji, langganan, dan cicilan sekali saja. "
                                     "Dompetku mencatatnya otomatis setiap jatuh tempo.", "Tambah transaksi berulang",
                                     lambda: form_berulang()))
        return [head, isi(*konten)]

    # ============================================================ ASET: akun, investasi, hutang
    def form_akun(a=None):
        st = {"tipe": a["tipe"] if a else "bank"}
        nama = isian("Nama akun (mis. BCA, DANA, Dompet)", a["nama"] if a else "")
        saldo = isian_uang("Saldo awal", abs(a["saldo_awal"]) if a else "0")
        limit = isian_uang("Limit kartu (opsional)", a["limit"] if a and a["limit"] else "")

        def sesudah():
            kartu_kredit = st["tipe"] == "kartu_kredit"
            saldo.label = "Tagihan kartu saat ini (utang)" if kartu_kredit else "Saldo awal"
            limit.visible = kartu_kredit
        tipe_baris = pilih_pil([(k, v[0], PRIMER, v[1]) for k, v in TIPE_AKUN.items()], st, "tipe", sesudah)
        sesudah()

        def simpan():
            kartu_kredit = st["tipe"] == "kartu_kredit"
            nilai = parse_uang(saldo.value, boleh_nol=True)
            lim = parse_uang(limit.value, boleh_nol=True) if kartu_kredit and (limit.value or "").strip() else 0
            saldo_awal = -nilai if kartu_kredit else nilai
            if a:
                kk.ubah_akun(a["id"], nama.value or "", st["tipe"], saldo_awal, lim)
            else:
                kk.tambah_akun(nama.value or "", st["tipe"], saldo_awal, lim)
            info("Akun disimpan ✔")
        form("Ubah akun" if a else "Akun baru", [nama, tx("Jenis akun", 12, True, redup()), tipe_baris, saldo, limit],
             simpan, emoji="👛", warna=PRIMER, hapus_fn=(lambda: kk.hapus_akun(a["id"])) if a else None,
             hapus_pesan="Hapus akun ini?")

    def bagian_akun():
        konten = [tx("Ketuk kartu untuk mengubah. Kartu kredit: saldo negatif = tagihan Anda.", 12, warna=redup())]
        for i, a in enumerate(kk.d["akun"]):
            label_tipe, emoji = TIPE_AKUN[a["tipe"]]
            saldo = kk.saldo_akun(a["id"])
            isi_k = [ft.Row([ft.Text(emoji, size=28), ft.Column([
                tx(a["nama"], 15, True, PUTIH), tx(label_tipe, 11, warna=buram(PUTIH, 0.85))], spacing=0, expand=True),
                teks_angka(saldo, 16, True, PUTIH)], spacing=12)]
            if a["tipe"] == "kartu_kredit" and a.get("limit"):
                pakai = max(-saldo, 0)
                isi_k += [bar(pakai / a["limit"], PUTIH, 7),
                          tx(f"Terpakai {rp(pakai)} dari limit {rp(a['limit'])} • sisa limit {rp(max(a['limit'] - pakai, 0))}",
                             11, warna=buram(PUTIH, 0.9))]
            konten.append(ft.Container(padding=16, border_radius=22, gradient=gradien(i), ink=True,
                                       on_click=lambda e, a=a: form_akun(a),
                                       content=ft.Column(isi_k, spacing=8)))
        return konten

    def form_investasi_baru():
        st = {"jenis": "emas"}
        nama = isian("Nama investasi (mis. Emas Antam 10 gr, BBCA)")
        modal = isian_uang("Modal / total dana yang sudah dibeli")
        nilai = isian_uang("Nilai sekarang (kosongkan jika sama dengan modal)")
        jenis_baris = pilih_pil([(k, v[0], PRIMER, v[1]) for k, v in JENIS_INVESTASI.items()], st, "jenis")

        def simpan():
            m = parse_uang(modal.value, boleh_nol=True)
            n = parse_uang(nilai.value, boleh_nol=True) if (nilai.value or "").strip() else m
            kk.tambah_investasi(nama.value or "", st["jenis"], m, n)
            info("Investasi dicatat ✔")
        form("Investasi baru", [nama, tx("Jenis", 12, True, redup()), jenis_baris, modal, nilai], simpan,
             emoji="📈", warna=UNGU)

    def form_ubah_investasi(i):
        st = {"jenis": i["jenis"]}
        nama = isian("Nama investasi", i["nama"])
        modal = isian_uang("Modal", i["modal"])
        jenis_baris = pilih_pil([(k, v[0], PRIMER, v[1]) for k, v in JENIS_INVESTASI.items()], st, "jenis")

        def simpan():
            kk.ubah_investasi(i["id"], nama.value or "", st["jenis"], parse_uang(modal.value, boleh_nol=True))
            info("Investasi diperbarui ✔")
        form("Ubah investasi", [nama, tx("Jenis", 12, True, redup()), jenis_baris, modal], simpan, emoji="📈",
             warna=UNGU, hapus_fn=lambda: kk.hapus_investasi(i["id"]), hapus_pesan="Hapus investasi ini dari daftar?")

    def form_nilai(i):
        nilai = isian_uang("Nilai sekarang", i["nilai"])
        tgl = isian_tgl()

        def simpan():
            kk.perbarui_nilai(i["id"], parse_uang(nilai.value, boleh_nol=True), parse_tanggal(tgl.value))
            info("Nilai diperbarui ✔")
        form(f"Perbarui nilai {i['nama']}", [nilai, tgl], simpan, emoji="🔄", warna=BIRU)

    def form_gerak_investasi(i, topup):
        jumlah = isian_uang("Jumlah")
        tgl = isian_tgl()
        akun = pilihan("Catat ke akun (opsional)", opsi_akun_opsional("(jangan ubah saldo akun)"), "-")

        def simpan():
            if topup:
                kk.topup_investasi(i["id"], parse_uang(jumlah.value), parse_tanggal(tgl.value), nilai_opsional(akun))
                info("Top up dicatat ✔")
            else:
                kk.cairkan_investasi(i["id"], parse_uang(jumlah.value), parse_tanggal(tgl.value), nilai_opsional(akun))
                info("Pencairan dicatat ✔")
        form(("Top up " if topup else "Cairkan ") + i["nama"],
             [tx(f"Nilai sekarang {rp(i['nilai'])}", 12, warna=redup()), jumlah, tgl, akun], simpan,
             "Top up" if topup else "Cairkan", emoji="➕" if topup else "💸", warna=HIJAU if topup else ORANYE)

    def bagian_investasi():
        modal, nilai = kk.total_modal_investasi(), kk.total_investasi()
        pl = nilai - modal
        persen = pl / modal * 100 if modal > 0 else 0
        konten = [kartu(ft.Column([
            tx("Total nilai investasi", 12, warna=buram(PUTIH, 0.85)), teks_angka(nilai, 26, True, PUTIH),
            ft.Row([tx(f"Modal {rp(modal)}", 12, warna=buram(PUTIH, 0.9)),
                    tx(f"{'+' if pl >= 0 else ''}{rp(pl)} ({persen:+.1f}%)", 12, True, "#B9FBC0" if pl >= 0 else "#FFD6D6")],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN)], spacing=4), gradien_=gradien(0))]
        for i in kk.d["investasi"]:
            label_j, emoji = JENIS_INVESTASI[i["jenis"]]
            pl_i = i["nilai"] - i["modal"]
            p_i = pl_i / i["modal"] * 100 if i["modal"] > 0 else 0
            w_i = HIJAU if pl_i >= 0 else MERAH
            riw = [v for _, v in i.get("riwayat", [])][-8:]
            mx = max(riw + [1])
            spark = ft.Row([ft.Container(width=10, height=max(3, int(v / mx * 30)), bgcolor=buram(PRIMER, 0.55),
                                         border_radius=3) for v in riw], spacing=3,
                           vertical_alignment=ft.CrossAxisAlignment.END)
            konten.append(kartu(ft.Column([
                ft.Row([emoji_ikon(emoji, PRIMER, 44), ft.Column([
                    tx(i["nama"], 14, True), tx(f"{label_j} • modal {rp(i['modal'])}", 12, warna=redup())],
                    spacing=0, expand=True), ft.Column([
                        tx(rp(i["nilai"]), 14, True),
                        label_status(f"{'+' if pl_i >= 0 else ''}{p_i:.1f}%", w_i)],
                        spacing=2, horizontal_alignment=ft.CrossAxisAlignment.END)], spacing=10),
                ft.Row([spark, tx(f"{'+' if pl_i >= 0 else ''}{rp(pl_i)}", 12, True, w_i)],
                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.END),
                ft.Row([tombol("Perbarui nilai", ft.Icons.SYNC, lambda e, i=i: form_nilai(i), BIRU, tonal=True),
                        ft.TextButton("Top up", on_click=lambda e, i=i: form_gerak_investasi(i, True)),
                        ft.TextButton("Cairkan", on_click=lambda e, i=i: form_gerak_investasi(i, False)),
                        ft.TextButton("Ubah", on_click=lambda e, i=i: form_ubah_investasi(i))], wrap=True)],
                spacing=8)))
        if not kk.d["investasi"]:
            konten.append(kosong("📈", "Belum ada investasi", "Catat emas, saham, reksa dana, atau kripto Anda dan pantau untung-ruginya.",
                                 "Tambah investasi", form_investasi_baru))
        return konten

    def form_utang():
        st = {"jenis": "hutang"}
        nama = isian("Nama pihak (bank, teman, dll.)")
        total = isian_uang("Jumlah total")
        tempo = isian("Jatuh tempo (opsional, HH-BB-TTTT)")
        cat = isian("Catatan (opsional)")
        jenis_baris = pilih_pil([("hutang", "Hutang (saya berutang)", MERAH, "🏦"),
                                 ("piutang", "Piutang (orang berutang ke saya)", HIJAU, "🤝")], st, "jenis")

        def simpan():
            tg = parse_tanggal(tempo.value) if (tempo.value or "").strip() else ""
            kk.tambah_utang(st["jenis"], nama.value or "", parse_uang(total.value), tg, cat.value or "")
            info("Catatan tersimpan ✔")
        form("Hutang / piutang baru", [jenis_baris, nama, total, tempo, cat], simpan, emoji="🤝", warna=ORANYE)

    def form_bayar(u):
        sisa = u["total"] - u["dibayar"]
        jumlah = isian_uang("Jumlah", sisa)
        tgl = isian_tgl()
        akun = pilihan("Catat ke akun (opsional)", opsi_akun_opsional("(tidak mengubah saldo akun)"), "-")

        def simpan():
            kk.bayar_utang(u["id"], parse_uang(jumlah.value), parse_tanggal(tgl.value), nilai_opsional(akun))
            info("Pembayaran tercatat ✔")
        form("Bayar hutang" if u["jenis"] == "hutang" else "Terima pembayaran",
             [tx(f"Sisa {rp(sisa)}", 12, warna=redup()), jumlah, tgl, akun], simpan, emoji="💸", warna=HIJAU)

    def bagian_hutang():
        hutang, piutang = kk.total_utang()
        konten = [ft.Row([ft.Container(expand=1, content=kartu(ft.Column([
            tx("Sisa hutang saya", 12, warna=redup()), tx(rp(hutang), 15, True, MERAH)], spacing=2))),
            ft.Container(expand=1, content=kartu(ft.Column([
                tx("Sisa piutang", 12, warna=redup()), tx(rp(piutang), 15, True, HIJAU)], spacing=2)))], spacing=12)]
        for u in kk.d["utang"]:
            sisa = u["total"] - u["dibayar"]
            lunas = sisa <= 0
            is_hutang = u["jenis"] == "hutang"
            warna = HIJAU if lunas else (MERAH if is_hutang else BIRU)
            kolom = [ft.Row([emoji_ikon("🏦" if is_hutang else "🤝", warna, 40), ft.Column([
                tx(("Hutang ke " if is_hutang else "Piutang dari ") + u["nama"], 14, True),
                tx(f"Dibayar {rp(u['dibayar'])} dari {rp(u['total'])}", 12, warna=redup())], spacing=0, expand=True),
                label_status("Lunas" if lunas else rp(sisa), warna)], spacing=10),
                bar(u["dibayar"] / u["total"], HIJAU)]
            if u["jatuh_tempo"]:
                kolom.append(tx(f"📅 Jatuh tempo: {tampil_tanggal(u['jatuh_tempo'])}", 12, warna=redup()))
            if u["catatan"]:
                kolom.append(tx(u["catatan"], 12, warna=redup(), italic=True))
            tombol_u = []
            if not lunas:
                tombol_u.append(tombol("Bayar" if is_hutang else "Terima", None, lambda e, u=u: form_bayar(u), HIJAU, tonal=True))
            tombol_u.append(ft.TextButton("Hapus", style=ft.ButtonStyle(color=MERAH), on_click=lambda e, u=u: konfirmasi(
                "Hapus catatan ini?", lambda: (kk.hapus_utang(u["id"]), refresh()), "Ya, hapus", MERAH)))
            kolom.append(ft.Row(tombol_u))
            konten.append(kartu(ft.Column(kolom, spacing=8)))
        if not kk.d["utang"]:
            konten.append(kosong("🤝", "Belum ada catatan", "Catat cicilan, pinjaman bank, atau uang yang Anda pinjamkan.",
                                 "Tambah catatan", form_utang))
        return konten

    def bagian_ringkas():
        kay = kk.kekayaan()
        total = max(kay["aset"], 1)

        def baris_r(emoji, label, nilai, warna):
            return ft.Row([ft.Text(emoji, size=16), tx(label, 13, expand=True),
                           tx(rp(nilai), 13, True, warna)], spacing=8)
        konten = [kartu(ft.Column([
            tx("Aset", 14, True, HIJAU),
            baris_r("💵", "Kas & rekening", kay["akun"], None), baris_r("📈", "Investasi", kay["investasi"], None),
            baris_r("💸", "Piutang", kay["piutang"], None), ft.Divider(height=1),
            baris_r("🧮", "Total aset", kay["aset"], HIJAU),
            tx("Liabilitas", 14, True, MERAH),
            baris_r("🏦", "Hutang", kay["hutang"], None), baris_r("💳", "Saldo minus / kartu kredit", kay["kartu"], None),
            ft.Divider(height=1), baris_r("🧮", "Total liabilitas", kay["liabilitas"], MERAH),
            ft.Divider(height=1), baris_r("✨", "Kekayaan bersih", kay["bersih"], HIJAU if kay["bersih"] >= 0 else MERAH)],
            spacing=8))]
        rasio = kay["liabilitas"] / total
        konten.append(kartu(ft.Column([
            ft.Row([tx("Rasio utang terhadap aset", 13, True),
                    label_status(f"{rasio * 100:.0f}%", HIJAU if rasio <= 0.3 else ORANYE if rasio <= 0.5 else MERAH)],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            bar(rasio, HIJAU if rasio <= 0.3 else ORANYE if rasio <= 0.5 else MERAH, 9),
            tx("Sehat bila ≤ 30%. Semakin kecil semakin aman.", 11, warna=redup())], spacing=8)))
        # alokasi aset
        potongan = []
        if kay["akun"] > 0:
            potongan.append(("Kas & rekening", "💵", kay["akun"], "#12B886"))
        for jenis, (label_j, emoji) in JENIS_INVESTASI.items():
            v = sum(i["nilai"] for i in kk.d["investasi"] if i["jenis"] == jenis)
            if v > 0:
                potongan.append((label_j, emoji, v, "#6C5CE7" if jenis != "emas" else "#F59F00"))
        if kay["piutang"] > 0:
            potongan.append(("Piutang", "💸", kay["piutang"], "#3B82F6"))
        if potongan:
            bagian, legenda = [], []
            for nama_p, emoji, v, warna in potongan:
                persen = v / kay["aset"] * 100
                bagian.append(ft.PieChartSection(v, title=f"{persen:.0f}%" if persen >= 8 else "", color=warna, radius=46,
                                                 title_style=ft.TextStyle(size=11, weight=W.BOLD, color=PUTIH)))
                legenda.append(ft.Row([ft.Container(width=10, height=10, border_radius=5, bgcolor=warna),
                                       ft.Text(emoji, size=13), tx(nama_p, 13, expand=True), tx(rp(v), 12, True)], spacing=8))
            konten.append(kartu(ft.Column([tx("Alokasi aset", 15, True), ft.PieChart(
                sections=bagian, sections_space=2, center_space_radius=44, height=180), *legenda], spacing=8)))
        tren = grafik_batang([(lab, v, None) for lab, v in kk.tren_saldo(s["y"], s["m"], 6)], "Saldo akhir bulan",
                             tx("semua akun", 11, warna=redup()))
        if tren:
            konten.append(tren)
        return konten

    def view_aset():
        kay = kk.kekayaan()
        head = header("Aset", "Kekayaan bersih Anda", bawah=ft.Column([
            teks_angka(kay["bersih"], 30, True, PUTIH),
            ft.Row([mini_ringkas("Aset", kay["aset"], ft.Icons.ACCOUNT_BALANCE),
                    mini_ringkas("Liabilitas", kay["liabilitas"], ft.Icons.CREDIT_CARD_OFF)], spacing=10)], spacing=8))
        tabs = sub_tab([("ringkas", "Ringkasan", "✨"), ("akun", "Akun", "👛"), ("investasi", "Investasi", "📈"),
                        ("hutang", "Hutang", "🤝")], "aset")
        bagian = {"ringkas": bagian_ringkas, "akun": bagian_akun, "investasi": bagian_investasi,
                  "hutang": bagian_hutang}[s["aset"]]()
        return [head, isi(tabs, *bagian)]

    # ============================================================ KALKULATOR
    KALK = [("cicilan", "🏦", "Cicilan Pinjaman / KPR", "Hitung cicilan bulanan & total bunga"),
            ("investasi", "📈", "Proyeksi Investasi", "Nilai tabungan/investasi di masa depan"),
            ("target", "🎯", "Setoran untuk Target", "Berapa harus menabung tiap bulan"),
            ("waktu", "⏳", "Lama Mencapai Target", "Estimasi waktu menuju target"),
            ("darurat", "🛟", "Dana Darurat", "Dana darurat ideal Anda"),
            ("zakat", "🤲", "Zakat", "Zakat maal & penghasilan"),
            ("inflasi", "🎈", "Dampak Inflasi", "Nilai uang di masa depan"),
            ("pensiun", "🏖️", "Dana Pensiun", "Rencanakan hari tua"),
            ("kemampuan", "🧮", "Kemampuan Cicilan", "Batas cicilan sehat 30%"),
            ("a503020", "⚖️", "Alokasi 50/30/20", "Bagi penghasilan dengan bijak")]

    def lama_teks(bulan):
        th, bl = divmod(int(bulan), 12)
        return " ".join(x for x in ((f"{th} tahun" if th else ""), (f"{bl} bulan" if bl else "")) if x) or "0 bulan"

    def spec_kalkulator(kid):
        masuk = kk.ringkasan(s["y"], s["m"])["masuk"]
        rata = kk.rata_pengeluaran(s["y"], s["m"])
        # field: (kunci, label, tipe, bawaan, tambahan)  tipe: uang | uang0 | angka | angka0 | pilih

        def h_cicilan(v):
            if v["metode"] == "flat":
                c = kal.cicilan_flat(v["pokok"], v["bunga"], v["tenor"])
                rows = [("Cicilan per bulan", rp(c["cicilan"]), HIJAU), ("Total pembayaran", rp(c["total_bayar"]), None),
                        ("Total bunga", rp(c["total_bunga"]), MERAH),
                        ("Setara bunga efektif", f"±{c['bunga_efektif_perkiraan']:.1f}% / tahun", ORANYE)]
                return rows, "Bunga flat tampak murah, tetapi bunga efektifnya hampir dua kali lipat."
            c = kal.cicilan_anuitas(v["pokok"], v["bunga"], v["tenor"])
            rows = [("Cicilan per bulan", rp(c["cicilan"]), HIJAU), ("Total pembayaran", rp(c["total_bayar"]), None),
                    ("Total bunga", rp(c["total_bunga"]), MERAH)]
            for b, bunga, pokok, sisa in kal.jadwal_anuitas(v["pokok"], v["bunga"], v["tenor"], 3):
                rows.append((f"Bulan {b}", f"bunga {rp(bunga)} • pokok {rp(pokok)}", None))
            return rows, "Di awal tenor sebagian besar cicilan membayar bunga; porsi pokok membesar seiring waktu."

        def h_investasi(v):
            f = kal.nilai_masa_depan(v["awal"], v["bulanan"], v["return"], v["tahun"])
            return [("Nilai akhir", rp(f["nilai"]), HIJAU), ("Total setoran Anda", rp(f["total_setoran"]), None),
                    ("Keuntungan", rp(f["keuntungan"]), HIJAU)], "Perhitungan bunga majemuk bulanan; hasil nyata bisa berbeda."

        def h_target(v):
            f = kal.setoran_untuk_target(v["target"], v["awal"], v["return"], v["tahun"])
            rows = [("Setoran per bulan", rp(f["setoran"]), HIJAU), ("Selama", f"{f['bulan']} bulan", None)]
            return rows, f["catatan"] or "Disiplin menyetor di awal bulan membantu tercapainya target."

        def h_waktu(v):
            f = kal.waktu_capai_target(v["target"], v["awal"], v["bulanan"], v["return"])
            if not f["tercapai"]:
                return [("Estimasi", "Lebih dari 100 tahun", MERAH)], "Naikkan setoran bulanan agar target lebih terjangkau."
            return [("Estimasi waktu", lama_teks(f["bulan"]), HIJAU)], ""

        def h_darurat(v):
            f = kal.dana_darurat(v["pengeluaran"], v["status"])
            saldo = max(kk.total_saldo(), 0)
            rows = [("Dana darurat ideal", rp(f["dana"]), HIJAU), ("Kelipatan", f"{f['faktor']}× pengeluaran", None),
                    ("Saldo akun Anda", rp(saldo), None),
                    ("Kekurangan", rp(max(f["dana"] - saldo, 0)), MERAH if f["dana"] > saldo else HIJAU)]
            return rows, "Simpan di instrumen mudah dicairkan (tabungan, emas, reksa dana pasar uang)."

        def h_zakat(v):
            if v["jenis"] == "penghasilan":
                f = kal.zakat_penghasilan(v["penghasilan"], v["emas"])
                rows = [("Nisab per bulan", rp(f["nisab_bulanan"]), None),
                        ("Status", "Wajib zakat" if f["wajib"] else "Belum mencapai nisab", HIJAU if f["wajib"] else ORANYE),
                        ("Zakat per bulan", rp(f["zakat"]), HIJAU)]
            else:
                f = kal.zakat_maal(v["harta"], v["emas"])
                rows = [("Nisab (85 gram emas)", rp(f["nisab"]), None),
                        ("Status", "Wajib zakat" if f["wajib"] else "Belum mencapai nisab", HIJAU if f["wajib"] else ORANYE),
                        ("Zakat 2,5%", rp(f["zakat"]), HIJAU)]
            return rows, "Perkiraan saja. Zakat maal berlaku bila harta mencapai nisab dan genap satu tahun (haul). Konsultasikan dengan lembaga zakat."

        def h_inflasi(v):
            f = kal.dampak_inflasi(v["nominal"], v["inflasi"], v["tahun"])
            return [("Biaya yang sama nanti", rp(f["biaya_masa_depan"]), MERAH),
                    ("Daya beli uang sekarang nanti", rp(f["daya_beli"]), ORANYE),
                    ("Kenaikan harga", f"{(f['faktor'] - 1) * 100:.0f}%", None)], "Uang yang hanya disimpan tanpa tumbuh akan kalah oleh inflasi."

        def h_pensiun(v):
            f = kal.kebutuhan_pensiun(v["pengeluaran"], int(round(v["usia"])), int(round(v["pensiun"])),
                                      int(round(v["harapan"])), v["inflasi"], v["return_nabung"], v["return_pensiun"], v["saldo"])
            return [("Pengeluaran bulanan saat pensiun", rp(f["pengeluaran_nanti"]), None),
                    ("Dana pensiun dibutuhkan", rp(f["dana_dibutuhkan"]), ORANYE),
                    ("Saldo Anda nanti (tanpa setoran)", rp(f["saldo_nanti"]), None),
                    ("Kekurangan", rp(f["kekurangan"]), MERAH),
                    ("Setoran per bulan yang diperlukan", rp(f["setoran_bulanan"]), HIJAU)], \
                f"{f['tahun_menuju']} tahun menuju pensiun, {f['lama_pensiun']} tahun masa pensiun. Model sederhana."

        def h_kemampuan(v):
            f = kal.kemampuan_cicilan(v["penghasilan"], v["berjalan"])
            return [("Batas cicilan sehat (30%)", rp(f["batas"]), None),
                    ("Sisa ruang cicilan baru", rp(f["sisa"]), HIJAU if not f["melebihi"] else MERAH),
                    ("Status", "Cicilan Anda sudah melebihi batas!" if f["melebihi"] else "Masih aman", MERAH if f["melebihi"] else HIJAU)], ""

        def h_503020(v):
            f = kal.alokasi_503020(v["penghasilan"])
            return [("🏠 Kebutuhan 50%", rp(f["kebutuhan"]), None), ("🎉 Keinginan 30%", rp(f["keinginan"]), None),
                    ("💰 Tabungan & investasi 20%", rp(f["tabungan"]), HIJAU)], "Sesuaikan porsi dengan kondisi Anda; yang penting konsisten."

        return {
            "cicilan": ([("pokok", "Jumlah pinjaman", "uang", "", None), ("bunga", "Bunga per tahun", "angka0", "9,5", "%"),
                         ("tenor", "Tenor", "angka", "60", "bulan"),
                         ("metode", "Metode bunga", "pilih", "efektif", [("efektif", "Efektif / anuitas (KPR, bank)"),
                                                                          ("flat", "Flat (kredit barang/motor)")])], h_cicilan),
            "investasi": ([("awal", "Setoran awal", "uang0", "0", None), ("bulanan", "Setoran per bulan", "uang0", "", None),
                           ("return", "Perkiraan imbal hasil per tahun", "angka0", "8", "%"),
                           ("tahun", "Jangka waktu", "angka", "10", "tahun")], h_investasi),
            "target": ([("target", "Target dana", "uang", "", None), ("awal", "Dana yang sudah ada", "uang0", "0", None),
                        ("return", "Perkiraan imbal hasil per tahun", "angka0", "5", "%"),
                        ("tahun", "Jangka waktu", "angka", "3", "tahun")], h_target),
            "waktu": ([("target", "Target dana", "uang", "", None), ("awal", "Dana yang sudah ada", "uang0", "0", None),
                       ("bulanan", "Setoran per bulan", "uang0", "", None),
                       ("return", "Perkiraan imbal hasil per tahun", "angka0", "5", "%")], h_waktu),
            "darurat": ([("pengeluaran", "Pengeluaran bulanan", "uang", rata or "", None),
                         ("status", "Status", "pilih", "lajang", [("lajang", "Lajang (6×)"), ("menikah", "Menikah (9×)"),
                                                                  ("anak", "Menikah + anak (12×)")])], h_darurat),
            "zakat": ([("jenis", "Jenis zakat", "pilih", "maal", [("maal", "Zakat maal (harta)"), ("penghasilan", "Zakat penghasilan")]),
                       ("emas", "Harga emas per gram (cek harga hari ini)", "uang", "", None),
                       ("harta", "Total harta (untuk zakat maal)", "uang0", max(kk.kekayaan()["bersih"], 0) or "0", None),
                       ("penghasilan", "Penghasilan bulanan (untuk zakat penghasilan)", "uang0", masuk or "0", None)], h_zakat),
            "inflasi": ([("nominal", "Nominal saat ini", "uang", "", None), ("inflasi", "Inflasi per tahun", "angka0", "4", "%"),
                         ("tahun", "Jangka waktu", "angka", "10", "tahun")], h_inflasi),
            "pensiun": ([("pengeluaran", "Pengeluaran bulanan sekarang", "uang", rata or "", None),
                         ("usia", "Usia sekarang", "angka", "30", "tahun"), ("pensiun", "Usia pensiun", "angka", "55", "tahun"),
                         ("harapan", "Perkiraan usia harapan hidup", "angka", "80", "tahun"),
                         ("inflasi", "Inflasi per tahun", "angka0", "4", "%"),
                         ("return_nabung", "Imbal hasil saat menabung", "angka0", "8", "%"),
                         ("return_pensiun", "Imbal hasil saat pensiun", "angka0", "6", "%"),
                         ("saldo", "Dana pensiun yang sudah ada", "uang0", "0", None)], h_pensiun),
            "kemampuan": ([("penghasilan", "Penghasilan bulanan", "uang", masuk or "", None),
                           ("berjalan", "Total cicilan berjalan", "uang0", "0", None)], h_kemampuan),
            "a503020": ([("penghasilan", "Penghasilan bulanan", "uang", masuk or "", None)], h_503020),
        }[kid]

    def view_kalkulator_menu():
        ubin = [ft.Container(col=6, content=kartu(ft.Column([
            emoji_ikon(emoji, PRIMER, 48), tx(nama, 13, True), tx(ket, 11, warna=redup())], spacing=6),
            klik=lambda e, k=kid: buka_layar("kalkulator", k), padding=16)) for kid, emoji, nama, ket in KALK]
        return [ft.ResponsiveRow(ubin, spacing=12, run_spacing=12)]

    def view_kalkulator_detail(kid):
        fields, handler = spec_kalkulator(kid)
        kontrol, ctrl = [], {}
        for kunci, label, tipe, bawaan, extra in fields:
            if tipe == "pilih":
                c = pilihan(label, extra, bawaan)
            elif tipe in ("uang", "uang0"):
                c = isian_uang(label, bawaan)
            else:
                c = isian_angka(label, bawaan, extra or "")
            ctrl[kunci] = (c, label, tipe)
            kontrol.append(c)
        pesan = tx("", 12, warna=MERAH)
        hasil_kolom = ft.Column(spacing=8)
        hasil_kartu = kartu(hasil_kolom)
        hasil_kartu.visible = False

        def hitung(e):
            try:
                v = {}
                for kunci, (c, label, tipe) in ctrl.items():
                    if tipe == "pilih":
                        v[kunci] = c.value
                    elif tipe in ("uang", "uang0"):
                        v[kunci] = parse_uang(c.value, boleh_nol=(tipe == "uang0"))
                    else:
                        v[kunci] = parse_angka_desimal(c.value, label, boleh_nol=(tipe == "angka0"))
                rows, catatan = handler(v)
            except ValueError as ex:
                pesan.value = str(ex)
                hasil_kartu.visible = False
                page.update()
                return
            pesan.value = ""
            hasil_kolom.controls = [ft.Row([tx(lab, 13, warna=redup(), expand=True), tx(nilai, 14, True, warna)], spacing=10)
                                    for lab, nilai, warna in rows]
            if catatan:
                hasil_kolom.controls.append(tx(catatan, 12, warna=redup(), italic=True))
            hasil_kartu.visible = True
            page.update()
        return [kartu(ft.Column(kontrol + [pesan, tombol("Hitung", ft.Icons.CALCULATE, hitung)], spacing=12)),
                tx("Hasil", 16, True), hasil_kartu]

    # ============================================================ LAPORAN, LENCANA, KATEGORI, CADANGAN, PENGATURAN
    def view_laporan():
        teks = kk.laporan_teks(s["y"], s["m"])

        def salin(e):
            page.set_clipboard(teks)
            info("Laporan disalin. Tempel ke WhatsApp atau catatan.")

        def csv(e):
            info(f"CSV tersimpan: {kk.ekspor_csv_file(s['y'], s['m'])}")
        baris = [ft.Row([tx("Bulan", 12, True, expand=2), tx("Masuk", 12, True, expand=3), tx("Keluar", 12, True, expand=3)])]
        tm = tk = 0
        for b, masuk, keluar in kk.ringkasan_tahun(s["y"]):
            tm, tk = tm + masuk, tk + keluar
            baris.append(ft.Row([tx(NAMA_BULAN[b - 1][:3], 12, expand=2, warna=redup()),
                                 tx(rp(masuk), 12, warna=HIJAU, expand=3), tx(rp(keluar), 12, warna=MERAH, expand=3)]))
        baris.append(ft.Divider(height=1))
        baris.append(ft.Row([tx("Total", 12, True, expand=2), tx(rp(tm), 12, True, expand=3), tx(rp(tk), 12, True, expand=3)]))
        return [ft.Row([tombol("Salin laporan", ft.Icons.COPY, salin), tombol("Ekspor CSV", ft.Icons.TABLE_CHART, csv, garis=True)],
                       wrap=True, alignment=ft.MainAxisAlignment.CENTER),
                kartu(ft.Text(teks, selectable=True, size=12, font_family="monospace")),
                tx(f"Ringkasan tahun {s['y']}", 16, True), kartu(ft.Column(baris, spacing=6))]

    def view_lencana():
        lv = kk.level()
        buka = set(kk.d["badge"])
        angka = nilai_anim(tx("0", 30, True, PUTIH), lv["level"], lambda v: str(max(1, int(round(v)))))
        konten = [kartu(ft.Column([
            ft.Row([ft.Container(width=64, height=64, border_radius=32, bgcolor=buram(PUTIH, 0.2), alignment=TENGAH, content=angka),
                    ft.Column([tx(lv["nama"], 20, True, PUTIH), tx(f"Level {lv['level']} • {lv['xp']} XP", 12, warna=buram(PUTIH, 0.9))],
                              spacing=0, expand=True)], spacing=14),
            bar(lv["progres"], PUTIH, 9),
            tx(f"{lv['berikut'] - lv['xp']} XP lagi ke level berikutnya" if lv["berikut"] else "Level tertinggi! 🎉", 12,
               warna=buram(PUTIH, 0.9)),
            tx(f"🔥 Streak {kk.streak()} hari • rekor {kk.streak_terbaik()} hari", 12, True, PUTIH)], spacing=10),
            gradien_=gradien(0)),
            tx(f"Lencana ({len(buka & {b[0] for b in BADGES})}/{len(BADGES)})", 16, True)]
        ubin = []
        for kode, emoji, nama, deskripsi in BADGES:
            ada = kode in buka
            ikon_badge = ft.Container(content=ft.Text(emoji, size=34), opacity=1 if ada else 0.25)
            ubin.append(ft.Container(col=6, content=kartu(ft.Column([
                ikon_badge, tx(nama, 13, True, None if ada else redup()), tx(deskripsi, 11, warna=redup()),
                label_status("Terbuka ✔" if ada else "🔒 Terkunci", HIJAU if ada else redup())], spacing=4,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER), padding=14)))
        konten.append(ft.ResponsiveRow(ubin, spacing=12, run_spacing=12))
        return konten

    def form_kategori():
        st = {"jenis": "keluar", "emoji": EMOJI_PILIHAN[0], "kelompok": "keinginan"}
        nama = isian("Nama kategori")
        kel_label = tx("Kelompok (untuk analisis 50/30/20)", 12, True, redup())
        kel_baris = pilih_pil([(k, v, PRIMER, None) for k, v in KELOMPOK_LABEL.items()], st, "kelompok")
        emoji_baris = pilih_pil([(e, "", PRIMER, e) for e in EMOJI_PILIHAN], st, "emoji")

        def sesudah_jenis():
            kel_label.visible = kel_baris.visible = st["jenis"] == "keluar"
        jenis_baris = pilih_pil([("keluar", "Pengeluaran", MERAH, None), ("masuk", "Pemasukan", HIJAU, None)], st, "jenis",
                                sesudah_jenis)

        def simpan():
            kk.tambah_kategori(st["jenis"], nama.value or "", st["emoji"],
                               st["kelompok"] if st["jenis"] == "keluar" else "tabungan")
            info("Kategori ditambahkan ✔")
        form("Kategori baru", [jenis_baris, nama, tx("Pilih ikon", 12, True, redup()), emoji_baris, kel_label, kel_baris],
             simpan, emoji="🏷️", warna=PINK)

    def hapus_kat(jenis, nama):
        try:
            kk.hapus_kategori(jenis, nama)
            refresh()
        except ValueError as ex:
            info(str(ex))

    def view_kategori():
        konten = []
        for jenis, label in (("keluar", "pengeluaran"), ("masuk", "pemasukan")):
            konten.append(tx(f"Kategori {label}", 16, True))
            chips = [pil(k["nama"], False, k["warna"], lambda e, j=jenis, n=k["nama"]: konfirmasi(
                f"Hapus kategori \"{n}\"? (hanya bisa jika belum dipakai)", lambda: hapus_kat(j, n), "Ya, hapus", MERAH),
                emoji=k["emoji"]) for k in kk.daftar_kategori(jenis)]
            konten.append(ft.Row(chips, wrap=True, spacing=8, run_spacing=8))
        konten.append(tx("Ketuk sebuah kategori untuk menghapusnya.", 12, warna=redup()))
        return konten

    def view_cadangan():
        kotak = isian("Tempel teks cadangan di sini untuk memulihkan", multiline=True, min_lines=3, max_lines=6)

        def salin(e):
            page.set_clipboard(kk.ekspor_json())
            info("Cadangan disalin. Kirim ke WhatsApp / Email Anda sendiri.")

        def pulihkan(e):
            def lakukan():
                try:
                    kk.impor_json(kotak.value or "")
                except ValueError as ex:
                    info(str(ex))
                    return
                info("Data berhasil dipulihkan ✔")
                refresh()
            konfirmasi("Semua data saat ini akan DIGANTI dengan data cadangan. Lanjutkan?", lakukan, "Ya, pulihkan", ORANYE)

        def csv_semua(e):
            info(f"CSV tersimpan: {kk.ekspor_csv_file()}")

        def reset(e):
            def lakukan():
                kk.reset()
                info("Semua data dihapus.")
                refresh()
            konfirmasi("HAPUS SEMUA DATA? Tindakan ini tidak bisa dibatalkan. Pastikan sudah membuat cadangan.", lakukan,
                       "Ya, hapus semua", MERAH)
        return [
            kartu(ft.Row([emoji_ikon("🔒", PRIMER), ft.Column([
                tx("Data tersimpan offline di perangkat ini", 13, True), tx(kk.path, 10, warna=redup(), selectable=True)],
                spacing=2, expand=True)], spacing=12)),
            tx("Cadangkan", 16, True),
            kartu(ft.Column([tx("Salin seluruh data sebagai teks, lalu simpan di tempat aman.", 12, warna=redup()),
                             tombol("Salin data cadangan", ft.Icons.COPY, salin),
                             tombol("Ekspor semua transaksi (CSV)", ft.Icons.TABLE_CHART, csv_semua, garis=True)], spacing=10)),
            tx("Pulihkan", 16, True),
            kartu(ft.Column([kotak, tombol("Pulihkan dari cadangan", ft.Icons.RESTORE, pulihkan, ORANYE, tonal=True)], spacing=10)),
            tombol("Hapus semua data", ft.Icons.DELETE_FOREVER, reset, MERAH, garis=True)]

    def view_pengaturan():
        nama = isian("Nama panggilan Anda", kk.nama(), max_length=40)

        def simpan_nama(e):
            kk.set_nama(nama.value or "")
            info("Nama disimpan ✔")
            refresh()

        def ganti_gelap(e):
            kk.set_gelap(e.control.value)
            page.theme_mode = ft.ThemeMode.DARK if e.control.value else ft.ThemeMode.LIGHT
            refresh()

        def ganti_sembunyi(e):
            kk.set_sembunyi(e.control.value)
            refresh()

        def atur_pin(e):
            pin = isian("PIN baru (4-6 angka)", password=True, can_reveal_password=True,
                        keyboard_type=ft.KeyboardType.NUMBER, max_length=6)
            form("Atur PIN", [pin], lambda: kk.set_pin(pin.value or ""), emoji="🔒", warna=ORANYE)

        def hapus_pin(e):
            kk.set_pin("")
            refresh()
        return [
            kartu(ft.Column([nama, tombol("Simpan nama", ft.Icons.SAVE, simpan_nama)], spacing=10)),
            kartu(ft.Row([emoji_ikon("🌙", UNGU), tx("Mode gelap", 15, True, expand=True),
                          ft.Switch(value=kk.d["pengaturan"]["gelap"], on_change=ganti_gelap)], spacing=12)),
            kartu(ft.Row([emoji_ikon("🙈", BIRU), ft.Column([tx("Sembunyikan saldo", 15, True),
                                                           tx("Angka diganti titik-titik di layar", 11, warna=redup())],
                                                          spacing=0, expand=True),
                          ft.Switch(value=sembunyi(), on_change=ganti_sembunyi)], spacing=12)),
            kartu(ft.Column([ft.Row([emoji_ikon("🔐", ORANYE), ft.Column([
                tx("Kunci PIN", 15, True), tx("Aktif" if kk.punya_pin() else "Belum aktif", 12, warna=redup())],
                spacing=0, expand=True), tombol("Ubah PIN" if kk.punya_pin() else "Aktifkan", None, atur_pin, ORANYE, tonal=True)],
                spacing=12)] + ([ft.TextButton("Matikan kunci PIN", on_click=hapus_pin)] if kk.punya_pin() else []), spacing=4)),
            tx("Jika lupa PIN, data tidak bisa dibuka. Buat cadangan secara berkala.", 12, warna=redup())]

    def view_tentang():
        return [kartu(ft.Column([
            ft.Container(content=ft.Text("👛", size=38), width=76, height=76, border_radius=24, gradient=GRADIEN_UTAMA,
                         alignment=TENGAH),
            tx("Dompetku", 22, True), tx("Versi 1.0", 12, warna=redup()),
            tx("Aplikasi keuangan pribadi untuk mencatat transaksi, anggaran, target, investasi, hutang, dan "
               "kekayaan bersih. Semua data tersimpan offline di perangkat Anda.", 13, text_align=ft.TextAlign.CENTER),
            tx("Dibuat dengan Python + Flet.", 12, warna=redup())], spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER), padding=24)]

    def view_menu():
        lv = kk.level()
        nama = kk.nama()
        profil = kartu(ft.Row([
            ft.Container(width=56, height=56, border_radius=28, gradient=GRADIEN_UTAMA, alignment=TENGAH,
                         content=tx((nama[:1].upper() if nama else "😎"), 22, True, PUTIH)),
            ft.Column([tx(nama or "Isi nama Anda", 16, True), tx(f"Level {lv['level']} • {lv['nama']}", 12, warna=redup()),
                       tx(f"🏅 {len(kk.d['badge'])}/{len(BADGES)} lencana • 🔥 {kk.streak()} hari", 11, warna=redup())],
                      spacing=1, expand=True), ft.Icon(ft.Icons.CHEVRON_RIGHT, color=redup())], spacing=14),
            klik=lambda e: buka_layar("pengaturan"))
        item = [("kalkulator", "🧮", ORANYE, "Kalkulator"), ("laporan", "📊", BIRU, "Laporan"),
                ("lencana", "🏅", UNGU, "Lencana & Level"), ("kategori", "🏷️", PINK, "Kategori"),
                ("cadangan", "💾", HIJAU, "Cadangan & Data"), ("pengaturan", "⚙️", "#64748B", "Pengaturan"),
                ("tentang", "ℹ️", "#0EA5E9", "Tentang")]
        ubin = [ft.Container(col=6, content=kartu(ft.Column([emoji_ikon(emoji, warna, 50), tx(nama_i, 14, True)], spacing=10),
                                                  klik=lambda e, k=k: buka_layar(k), padding=18))
                for k, emoji, warna, nama_i in item]
        if kk.punya_pin():
            ubin.append(ft.Container(col=6, content=kartu(ft.Column([emoji_ikon("🔒", MERAH, 50), tx("Kunci sekarang", 14, True)],
                                                                    spacing=10), klik=lambda e: tampil_kunci(), padding=18)))
        return [header("Menu", "Semua fitur Dompetku"), isi(profil, ft.ResponsiveRow(ubin, spacing=12, run_spacing=12))]

    # ============================================================ NAVIGASI & RENDER
    VIEW_TAB = [view_beranda, view_transaksi, view_rencana, view_aset, view_menu]
    VIEW_LAYAR = {"laporan": view_laporan, "lencana": view_lencana, "kategori": view_kategori,
                  "cadangan": view_cadangan, "pengaturan": view_pengaturan, "tentang": view_tentang}

    def fab_saat_ini():
        if s["layar"]:
            return ("Kategori", form_kategori) if s["layar"] == "kategori" else None
        tab = s["tab"]
        if tab in (0, 1):
            return ("Catat", lambda: form_transaksi())
        if tab == 2:
            return {"anggaran": ("Anggaran", lambda: form_anggaran()), "target": ("Target", lambda: form_target()),
                    "berulang": ("Berulang", lambda: form_berulang())}[s["rencana"]]
        if tab == 3:
            return {"ringkas": None, "akun": ("Akun", lambda: form_akun()), "investasi": ("Investasi", form_investasi_baru),
                    "hutang": ("Catatan", form_utang)}[s["aset"]]
        return None

    def kembali(e=None):
        if s["layar"] == "kalkulator" and s["kalk"]:
            s["kalk"] = None
        else:
            s["layar"] = None
        refresh()

    def tampil_badge():
        baru, s["badge"] = s["badge"][:3], []
        if not baru:
            return
        besar = ft.Container(content=ft.Text(baru[0]["emoji"], size=80), scale=0, alignment=TENGAH,
                             animate_scale=ft.Animation(800, ft.AnimationCurve.ELASTIC_OUT))
        konfeti = [ft.Container(content=ft.Text(e, size=26), scale=0,
                                animate_scale=ft.Animation(500, ft.AnimationCurve.BOUNCE_OUT))
                   for e in ("🎉", "✨", "🎊", "⭐", "🎉")]
        extra = [tx(f"{b['emoji']} {b['nama']}", 13, True) for b in baru[1:]]
        dlg = ft.AlertDialog(
            shape=ft.RoundedRectangleBorder(radius=28),
            content=ft.Container(width=min(300, lebar_dialog()), content=ft.Column([
                ft.Row(konfeti, alignment=ft.MainAxisAlignment.SPACE_AROUND), besar,
                tx("Lencana baru!", 14, warna=redup()), tx(baru[0]["nama"], 22, True),
                tx(baru[0]["deskripsi"], 13, warna=redup(), text_align=ft.TextAlign.CENTER), *extra],
                tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8)),
            actions=[ft.FilledButton("Mantap! 🎊", on_click=lambda e: page.close(dlg),
                                     style=ft.ButtonStyle(bgcolor=PRIMER, color=PUTIH))],
            actions_alignment=ft.MainAxisAlignment.CENTER)
        page.open(dlg)

        def animasikan():
            try:
                jeda(0.15)
                besar.scale = 1
                page.update()
                for c in konfeti:
                    jeda(0.09)
                    c.scale = 1
                    page.update()
            except Exception:
                pass
        if hasattr(page, "run_thread"):
            page.run_thread(animasikan)
        else:
            animasikan()

    def refresh():
        s["gen"] += 1
        gen = s["gen"]
        anim["muncul"], anim["nilai"] = [], []
        kk.proses_berulang()
        s["badge"] += kk.cek_badge()
        page.bgcolor = bg_halaman()
        if page.navigation_bar:
            page.navigation_bar.bgcolor = bg_kartu()
        layar = s["layar"]
        if layar:
            judul_l, sub_l = JUDUL_LAYAR[layar]
            kiri = ft.IconButton(ft.Icons.ARROW_BACK_IOS_NEW, icon_color=PUTIH, on_click=kembali)
            if layar == "kalkulator" and s["kalk"]:
                _, emoji_k, nama_k, ket_k = next(x for x in KALK if x[0] == s["kalk"])
                head = header(f"{emoji_k} {nama_k}", ket_k, kiri=kiri)
                bagian = view_kalkulator_detail(s["kalk"])
            else:
                head = header(judul_l, sub_l, kiri=kiri, bawah=nav_bulan() if layar == "laporan" else None)
                bagian = view_kalkulator_menu() if layar == "kalkulator" else VIEW_LAYAR[layar]()
            body.controls = [head, isi(*bagian)]
        else:
            body.controls = VIEW_TAB[s["tab"]]()
        aksi = fab_saat_ini()
        fab = None
        if aksi:
            fab = ft.FloatingActionButton(icon=ft.Icons.ADD, text=aksi[0], bgcolor=PRIMER, foreground_color=PUTIH,
                                          on_click=lambda e, a=aksi[1]: a(), scale=0,
                                          animate_scale=ft.Animation(600, ft.AnimationCurve.BOUNCE_OUT))
        page.floating_action_button = fab
        page.update()
        ml, nl = anim["muncul"], anim["nilai"]
        anim["muncul"], anim["nilai"] = [], []
        if hasattr(page, "run_thread"):
            page.run_thread(jalankan_animasi, gen, ml, nl, fab)
        else:
            jalankan_animasi(gen, ml, nl, fab)
        if s["badge"]:
            tampil_badge()

    def ganti_tab(e):
        s["tab"], s["layar"], s["kalk"] = e.control.selected_index, None, None
        refresh()

    def bangun_ui():
        page.clean()
        page.navigation_bar = ft.NavigationBar(
            selected_index=s["tab"], on_change=ganti_tab, height=68, indicator_color=buram(PRIMER, 0.22),
            bgcolor=bg_kartu(), label_behavior=ft.NavigationBarLabelBehavior.ALWAYS_SHOW,
            destinations=[
                ft.NavigationBarDestination(icon=ft.Icons.HOME_OUTLINED, selected_icon=ft.Icons.HOME, label="Beranda"),
                ft.NavigationBarDestination(icon=ft.Icons.RECEIPT_LONG_OUTLINED, selected_icon=ft.Icons.RECEIPT_LONG, label="Transaksi"),
                ft.NavigationBarDestination(icon=ft.Icons.FLAG_OUTLINED, selected_icon=ft.Icons.FLAG, label="Rencana"),
                ft.NavigationBarDestination(icon=ft.Icons.ACCOUNT_BALANCE_WALLET_OUTLINED, selected_icon=ft.Icons.ACCOUNT_BALANCE_WALLET, label="Aset"),
                ft.NavigationBarDestination(icon=ft.Icons.GRID_VIEW_ROUNDED, selected_icon=ft.Icons.GRID_VIEW_ROUNDED, label="Menu")])
        page.add(ft.SafeArea(expand=True, bottom=False, content=body))
        refresh()

    # ============================================================ SPLASH & PIN
    def splash():
        page.clean()
        page.navigation_bar = None
        page.floating_action_button = None
        page.bgcolor = PRIMER
        logo = ft.Container(width=124, height=124, border_radius=38, bgcolor=buram(PUTIH, 0.18), alignment=TENGAH,
                            content=ft.Text("👛", size=66), scale=0.2, opacity=0,
                            animate_scale=ft.Animation(900, ft.AnimationCurve.ELASTIC_OUT),
                            animate_opacity=ft.Animation(500, ft.AnimationCurve.EASE_OUT))
        nama = tx("Dompetku", 32, True, PUTIH, opacity=0, offset=ft.Offset(0, 0.4),
                  animate_opacity=ft.Animation(600, ft.AnimationCurve.EASE_OUT),
                  animate_offset=ft.Animation(600, ft.AnimationCurve.EASE_OUT_CUBIC))
        slogan = tx("Keuangan pribadi, lebih tertata", 13, warna=buram(PUTIH, 0.85), opacity=0,
                    animate_opacity=ft.Animation(700, ft.AnimationCurve.EASE_OUT))
        page.add(ft.Container(expand=True, gradient=GRADIEN_UTAMA, content=ft.Column(
            [logo, nama, slogan], alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=14)))
        page.update()
        jeda(0.15)
        logo.scale, logo.opacity = 1, 1
        page.update()
        jeda(0.45)
        nama.opacity, nama.offset = 1, ft.Offset(0, 0)
        page.update()
        jeda(0.3)
        slogan.opacity = 1
        page.update()
        jeda(0.7)

    def tampil_kunci():
        page.clean()
        page.navigation_bar = None
        page.floating_action_button = None
        page.bgcolor = PRIMER
        buf = {"v": ""}
        titik = ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=12)
        pesan = tx("", 13, True, "#FFD6D6")

        def gambar():
            n = max(4, len(buf["v"]))
            titik.controls = [ft.Container(width=14, height=14, border_radius=7, bgcolor=PUTIH if i < len(buf["v"]) else buram(PUTIH, 0.3),
                                           animate=ft.Animation(150)) for i in range(n)]

        def coba(e=None):
            if kk.cek_pin(buf["v"]):
                s["layar"] = None
                bangun_ui()
            else:
                pesan.value = "PIN salah, coba lagi."
                buf["v"] = ""
                gambar()
                page.update()

        def tekan(d):
            if len(buf["v"]) < 6:
                buf["v"] += d
                pesan.value = ""
                gambar()
                page.update()
                if kk.cek_pin(buf["v"]):
                    coba()

        def hapus(e=None):
            buf["v"] = buf["v"][:-1]
            gambar()
            page.update()

        def tombol_angka(isi_t, aksi, ikon=False):
            return ft.Container(width=74, height=74, border_radius=37, bgcolor=buram(PUTIH, 0.16), alignment=TENGAH, ink=True,
                                on_click=aksi, content=ft.Icon(isi_t, color=PUTIH, size=26) if ikon else tx(isi_t, 26, True, PUTIH))

        def baris_angka(*angka):
            return ft.Row([tombol_angka(a, lambda e, a=a: tekan(a)) for a in angka], alignment=ft.MainAxisAlignment.CENTER, spacing=18)
        gambar()
        page.add(ft.SafeArea(expand=True, content=ft.Container(expand=True, gradient=GRADIEN_UTAMA, content=ft.Column([
            tx("🔒", 46), tx("Dompetku", 22, True, PUTIH), tx("Masukkan PIN untuk membuka", 13, warna=buram(PUTIH, 0.85)),
            ft.Container(height=6), titik, pesan, ft.Container(height=6),
            baris_angka("1", "2", "3"), baris_angka("4", "5", "6"), baris_angka("7", "8", "9"),
            ft.Row([tombol_angka(ft.Icons.BACKSPACE, hapus, True), tombol_angka("0", lambda e: tekan("0")),
                    tombol_angka(ft.Icons.CHECK, coba, True)], alignment=ft.MainAxisAlignment.CENTER, spacing=18)],
            alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=14))))
        page.update()

    # ============================================================ MULAI
    kk.cek_badge()          # lencana yang sudah ada tidak memunculkan dialog saat aplikasi dibuka
    splash()
    if kk.punya_pin():
        tampil_kunci()
    else:
        bangun_ui()


if __name__ == "__main__":
    ft.app(main)
