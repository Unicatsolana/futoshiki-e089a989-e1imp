# Futoshiki e1 perbaikan

SCORING (dari RULES.txt): terukur performa CPU, paid 3. Lolos semua
hidden test (10 file, 8-32 puzzle, N 4-8, cap 1,9 dtk/test) lalu CPU
terkecil menang (trimmed mean, net kontrol do-nothing). Jawaban
dibandingkan angka per angka, solusi unik. Repo maks 1 MiB, Python
3.13 stdlib, baca /input/<id>.in tulis /output/<id>.out.

3 penentu skor terbesar:
1. Kebenaran di semua hidden test (gagal satu = di bawah semua yang
   lolos, tanpa hadiah).
2. CPU total: deduksi bitmask + bound inequality lewat sel kosong
   (plain backtracking dan cek-tetangga-terisi saja lewat cap menurut
   RULES; referensi 1,68 dtk CPU total 10 test di mesin uji mereka).
3. Overhead per node search: propagate/hidden-singles berulang di
   tiap cabang; startup Python ikut terhitung.

Tanggungan angka: board belum ada = belum terbukti. Angka referensi
di RULES bukan cutoff board kita. Lokal hanya cek valid/tidak crash
dan kesamaan output, bukan ukuran skor.

Satu variabel diubah: dedup antrean propagate (bytearray inqueue).
Profile lokal practice: propagate tottime terbesar, sel yang sama
diantrekan berkali-kali dan tiap pop singleton memindai 14 peer.
Sel yang sudah menunggu tidak diantrekan lagi; pop membaca mask
terkini jadi satu kunjungan menutup semua shrink sejak diantrekan,
shrink sesudah kunjungan mengantrekan lagi. Deduksi persis sama,
solver tidak berubah kebenarannya.
