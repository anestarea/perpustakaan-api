"""
============================================================
MODUL OOP: Kelas Buku dan Turunannya
============================================================
Modul ini menerapkan 3 pilar OOP sekaligus (tugas minimal 2):

1. ENCAPSULATION
   Atribut stok dibuat "privat" (_stok) dan hanya bisa dibaca
   lewat @property. Setter-nya memvalidasi nilai terlebih dahulu,
   sehingga stok tidak akan pernah bisa minus dari luar kelas.

2. INHERITANCE (Pewarisan)
   BukuCetak dan BukuDigital mewarisi semua atribut & method dari
   kelas induk Buku, lalu menambahkan data spesifik masing-masing
   (lokasi_rak untuk cetak, format_file untuk digital).

3. POLYMORPHISM (Banyak Bentuk)
   Method deskripsi() dan hitung_denda() "bentuknya sama" tetapi
   PERILAKUNYA BERBEDA untuk tiap jenis buku. Kode pemanggil
   tidak perlu if-else untuk membedakan jenis buku.
"""


class Buku:
    """Kelas induk (parent class) untuk semua koleksi perpustakaan."""

    # Atribut kelas: nilai default yang berlaku untuk semua objek Buku
    MAKS_HARI_PINJAM = 7          # buku boleh dipinjam 7 hari
    TARIF_DENDA_PER_HARI = 1000   # denda Rp1.000 per hari keterlambatan

    def __init__(self, id_buku: int, judul: str, penulis: str,
                 tahun: int, stok: int):
        # Atribut objek: milik masing-masing buku
        self.id_buku = id_buku
        self.judul = judul
        self.penulis = penulis
        self.tahun = tahun
        self._stok = stok           # tanda "_" = konvensi atribut privat
        self.jumlah_dipinjam = 0

    # ----------------- ENCAPSULATION -----------------
    @property
    def stok(self) -> int:
        """Gerbang untuk MEMBACA stok dari luar kelas."""
        return self._stok

    @stok.setter
    def stok(self, nilai: int) -> None:
        """Gerbang untuk MENGUBAH stok: divalidasi dulu, tidak boleh minus."""
        if nilai < 0:               # percabangan + operator perbandingan
            raise ValueError("Stok tidak boleh minus")
        self._stok = nilai

    # ------------- POLYMORPHISM (versi umum) -------------
    def deskripsi(self) -> str:
        """Deskripsi singkat buku (versi umum, akan dioverride subclass)."""
        return (f"[{self.id_buku}] {self.judul} - {self.penulis} "
                f"({self.tahun}) | stok sisa: {self.stok}")

    def hitung_denda(self, hari_terlambat: int) -> int:
        """Hitung denda = jumlah hari terlambat x tarif per hari.
        (operator aritmatika + percabangan)"""
        if hari_terlambat <= 0:
            return 0
        return hari_terlambat * self.TARIF_DENDA_PER_HARI

    def ke_kamus(self) -> dict:
        """Konversi objek ke dictionary agar mudah diubah menjadi JSON."""
        return {
            "id": self.id_buku,
            "judul": self.judul,
            "penulis": self.penulis,
            "tahun": self.tahun,
            "jenis": "umum",
            "stok": self.stok,
            "sedang_dipinjam": self.jumlah_dipinjam,
            "maks_hari_pinjam": self.MAKS_HARI_PINJAM,
        }


class BukuCetak(Buku):
    """
    Buku fisik (punya lokasi rak).
    INHERITANCE: mewarisi kelas Buku, memakai super().__init__().
    """

    def __init__(self, id_buku: int, judul: str, penulis: str,
                 tahun: int, stok: int, lokasi_rak: str):
        super().__init__(id_buku, judul, penulis, tahun, stok)  # konstruktor induk
        self.lokasi_rak = lokasi_rak

    def deskripsi(self) -> str:
        """OVERRIDE method induk -> contoh POLYMORPHISM."""
        return super().deskripsi() + f" | cetak, rak {self.lokasi_rak}"

    def ke_kamus(self) -> dict:
        """OVERRIDE: tambahkan data khas buku cetak."""
        data = super().ke_kamus()
        data["jenis"] = "cetak"
        data["lokasi_rak"] = self.lokasi_rak
        return data


class BukuDigital(Buku):
    """
    Buku digital / e-book.
    Aturan berbeda: pinjam maksimal 3 hari, denda lebih murah,
    dan denda dibatasi maksimal Rp2.000.
    """

    # OVERRIDE atribut kelas (variasi perilaku antar subclass)
    MAKS_HARI_PINJAM = 3
    TARIF_DENDA_PER_HARI = 500

    def __init__(self, id_buku: int, judul: str, penulis: str,
                 tahun: int, stok: int, format_file: str = "PDF"):
        super().__init__(id_buku, judul, penulis, tahun, stok)
        self.format_file = format_file

    def deskripsi(self) -> str:
        """OVERRIDE method induk -> contoh POLYMORPHISM."""
        return super().deskripsi() + f" | digital ({self.format_file})"

    def hitung_denda(self, hari_terlambat: int) -> int:
        """OVERRIDE: buku digital punya batas denda maksimal Rp2.000."""
        denda = super().hitung_denda(hari_terlambat)
        if denda > 2000:
            return 2000
        return denda

    def ke_kamus(self) -> dict:
        """OVERRIDE: tambahkan data khas buku digital."""
        data = super().ke_kamus()
        data["jenis"] = "digital"
        data["format_file"] = self.format_file
        return data
