"""Warna, gradien, dan konten visual untuk Dompetku."""
import flet as ft

PRIMER = "#6C5CE7"
PRIMER_TERANG = "#9B8CFF"
PRIMER_GELAP = "#352BA8"
HIJAU = "#12B886"
MERAH = "#F0455A"
BIRU = "#3B82F6"
ORANYE = "#F59F00"
UNGU = "#B44CE6"
PINK = "#F06595"
PUTIH = "#FFFFFF"

GRADIEN_UTAMA = ft.LinearGradient(begin=ft.alignment.top_left, end=ft.alignment.bottom_right,
                                  colors=[PRIMER_TERANG, PRIMER, PRIMER_GELAP])
PASANGAN_GRADIEN = [("#7F6DFF", "#3D2FB8"), ("#12B886", "#0B6E55"), ("#FF8A5B", "#C2410C"),
                    ("#4FACFE", "#1D4ED8"), ("#F06595", "#9D174D"), ("#FFB020", "#B45309")]


def gradien(i):
    a, b = PASANGAN_GRADIEN[i % len(PASANGAN_GRADIEN)]
    return ft.LinearGradient(begin=ft.alignment.top_left, end=ft.alignment.bottom_right, colors=[a, b])


WARNA_JENIS = {"masuk": HIJAU, "keluar": MERAH, "transfer": BIRU}
IKON_JENIS = {"masuk": ft.Icons.ADD_CIRCLE, "keluar": ft.Icons.REMOVE_CIRCLE, "transfer": ft.Icons.SWAP_HORIZ}
LABEL_JENIS = {"masuk": "Pemasukan", "keluar": "Pengeluaran", "transfer": "Transfer"}
WARNA_NADA = {"baik": HIJAU, "netral": BIRU, "waspada": ORANYE}

EMOJI_PILIHAN = ["🍜", "🛒", "🚗", "🏠", "💡", "📱", "💳", "🏥", "🎓", "🛡️", "🤲", "👕", "🎮", "☕", "📺",
                 "🎁", "✈️", "💰", "🧾", "🐱", "🐶", "👶", "💄", "🏋️", "📚", "🎵", "🍔", "⛽", "🔧", "🌱",
                 "🏖️", "🎂", "💊", "🧴", "🚌", "🏍️", "🎯", "🏆", "💍", "🖥️", "🧸", "🛠️", "🌟", "❤️"]
EMOJI_TARGET = ["🎯", "🏠", "🚗", "🏍️", "✈️", "💍", "🎓", "📱", "💻", "🏖️", "🛡️", "👶", "🕋", "🏥", "🎁", "🌟"]

TIPS = [
    "Catat pengeluaran segera setelah terjadi. 10 detik hari ini menghemat 10 menit nanti.",
    "Aturan 50/30/20: 50% kebutuhan, 30% keinginan, 20% tabungan & investasi.",
    "Bayar diri sendiri dulu: sisihkan tabungan begitu gajian, bukan dari sisa uang.",
    "Dana darurat ideal: 6× pengeluaran bulanan (lajang), 9–12× bila sudah berkeluarga.",
    "Tunda membeli barang keinginan 24 jam. Banyak yang ternyata tidak jadi dibeli.",
    "Lunasi hutang berbunga tinggi (kartu kredit, pinjol) lebih dulu.",
    "Cicilan total sebaiknya tidak lebih dari 30% penghasilan.",
    "Pisahkan rekening tabungan dari rekening belanja agar tidak tergoda.",
    "Langganan digital yang jarang dipakai? Batalkan. Cek daftar tagihan berulang Anda.",
    "Investasi rutin kecil lebih baik daripada menunggu modal besar.",
    "Diversifikasi: jangan menaruh seluruh uang di satu jenis aset.",
    "Naik gaji? Naikkan tabungan lebih dulu, bukan gaya hidup.",
    "Tinjau laporan bulanan 15 menit setiap awal bulan. Kebiasaan kecil, dampak besar.",
    "Kebocoran terbesar sering datang dari hal kecil yang rutin: jajan, ongkir, langganan.",
]
