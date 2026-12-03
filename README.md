# 📚 API Perpustakaan — Edisi Expert

![CI](https://github.com/Anestarea/perpustakaan-api/actions/workflows/ci.yml/badge.svg)

Proyek Tugas Terstruktur: **Implementasi Fundamental Pemrograman, Arsitektur API, dan Containerization (Docker)**

##  Identitas Mahasiswa

| | |
|---|---|
| **Nama** | `ANESTA REA PRATAMA PUTRI` |
| **NIM** | `2371020054` |
| **Kelas** | `7D` |

- Gudang GitHub: [github.com/anestarea/perpustakaan-api](https://github.com/anestarea/perpustakaan-api)
- Tutorial Video (Google Drive): [(https://drive.google.com/drive/folders/1GHR9P58RQdoHirooM5S6besP1JHbhEJK)]

---

##  Deskripsi Aplikasi

REST API untuk mengelola perpustakaan sederhana: menambah/mengubah/menghapus buku,
meminjam, mengembalikan dengan **perhitungan denda keterlambatan otomatis**, pencarian,
filter, sorting, pagination, dan statistik koleksi.

**Kebijakan pinjam berbeda per jenis buku (contoh Polymorphism):**

| Jenis | Maks pinjam | Denda/hari | Batas denda |
|---|---|---|---|
| Buku Cetak | 7 hari | Rp1.000 | tanpa batas |
| Buku Digital | 3 hari | Rp500 | maks Rp2.000 |

> **Catatan:** data disimpan **in-memory** (list & dict) sesuai ketentuan tugas,
> sehingga data kembali ke data contoh setiap kali aplikasi/container di-restart.

##  Fitur Level Expert

| Fitur | Lokasi / Bukti |
|---|---|
| **Antarmuka Web (frontend)** | `app/static/index.html` — buka `http://localhost:8000/` |
| **48 automated test** (unit + integration, pytest) | `tests/` — jalankan `pytest -v` |
| **CI otomatis** (GitHub Actions) | `.github/workflows/ci.yml` — badge hijau di atas |
| **Arsitektur modular** (routers terpisah per fitur) | `app/routers/` |
| **Dependency injection** | `Depends(get_perpus)` di semua endpoint |
| **Konfigurasi via environment variable** | `app/settings.py` + `docker-compose.yml` |
| **Middleware logging + request-ID + durasi** | `app/main.py` (header `X-Request-ID`) |
| **Exception handler global terpusat** | `app/main.py` — 400/404/409/500 di satu tempat |
| **Pagination, filter, sorting** | `GET /buku?...` |
| **Health check + uptime** | `GET /health` (dipakai `HEALTHCHECK` Docker) |
| **Docker multi-stage + non-root user** | `Dockerfile` — image kecil & aman |

##  Teknologi

- **Python 3.12** + **FastAPI** + **Uvicorn** + **Pydantic**
- **pytest** untuk automated testing
- **GitHub Actions** untuk CI
- **Docker** multi-stage build
- Penyimpanan sementara: `dict` (koleksi) & `list` (riwayat transaksi)

##  Arsitektur

```
  CLIENT (browser / Postman / aplikasi lain)
     │  HTTP request (JSON)
     ▼
  ┌─────────────────────────────────────────────┐
  │ MIDDLEWARE (log, X-Request-ID, durasi)      │
  ├─────────────────────────────────────────────┤
  │ ROUTERS   app/routers/  (lapisan API)       │
  │     │  Depends(get_perpus) - inject data    │
  │     ▼                                       │
  │ DOMAIN    app/domain/   (OOP + logika)      │
  │     │  sukses → 200/201                     │
  │     │  gagal  → custom exception            │
  │     ▼                                       │
  │ EXCEPTION HANDLER GLOBAL (terpusat)         │
  │  400 │ 404 │ 409 │ 422 │ 500                │
  └─────────────────────────────────────────────┘
     │  HTTP response (JSON)
     ▼
  CLIENT
```

## Struktur Proyek

```
perpustakaan-api/
├── app/
│   ├── main.py           # FastAPI app: middleware + exception handler global
│   ├── settings.py       # Konfigurasi via environment variable
│   ├── models.py         # Skema JSON (Pydantic) + validasi tipe otomatis
│   ├── database.py       # Penyimpanan in-memory + dependency (get_perpus)
│   ├── static/
│   │   └── index.html    # Antarmuka web (HTML+CSS+JS murni, tanpa framework)
│   ├── routers/
│   │   ├── umum.py       # / , /health , /statistik
│   │   ├── buku.py       # CRUD /buku + pagination/filter/sort
│   │   └── transaksi.py  # pinjam, kembali, riwayat
│   └── domain/
│       ├── items.py      # OOP: Buku, BukuCetak, BukuDigital (3 pilar)
│       └── library.py    # Logika bisnis: CRUD, pinjam, denda, statistik
├── tests/
│   ├── conftest.py       # Fixture: instance baru + TestClient per tes
│   ├── test_domain.py    # Unit test OOP & logika bisnis
│   └── test_api.py       # Integration test endpoint & error handling
├── .github/workflows/ci.yml   # CI: pytest otomatis setiap push
├── requirements.txt      # Dependensi produksi
├── requirements-dev.txt  # Dependensi testing (pytest, httpx)
├── Dockerfile            # Multi-stage build + non-root + HEALTHCHECK
├── docker-compose.yml    # 1 perintah: docker compose up
└── README.md
```

##  Cara Menjalankan

### Cara 1 — Tanpa Docker (development)

```bash
cd perpustakaan-api
python -m venv .venv

.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS/Linux

pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Cara 2 — Dengan Docker

```bash
docker build -t api-perpustakaan .
docker run -p 8000:8000 api-perpustakaan
# atau lebih singkat:
docker compose up
```

Buka **http://localhost:8000/docs** untuk dokumentasi interaktif (Swagger UI).

### Menjalankan Test

```bash
pip install -r requirements-dev.txt
pytest -v          # hasil: 48 passed
```

Test juga berjalan OTOMATIS di GitHub Actions setiap kali push (lihat badge CI).

## Dokumentasi Endpoint

| Method | Endpoint | Keterangan | Sukses | Error |
|---|---|---|---|---|
| GET | `/` | **Antarmuka Web (HTML/CSS/JS murni)** | 200 | — |
| GET | `/api-info` | Info API & daftar endpoint (JSON) | 200 | — |
| GET | `/health` | Cek API hidup (+uptime, versi) | 200 | — |
| GET | `/buku` | Daftar + `q`, `jenis`, `urutkan`, `arah`, `halaman`, `jumlah_per_halaman` | 200 | 400, 422 |
| GET | `/buku/{id}` | Detail 1 buku | 200 | 404 |
| POST | `/buku` | Tambah buku | 201 | 400, 422 |
| PUT | `/buku/{id}` | Ubah sebagian data buku | 200 | 400, 404, 422 |
| DELETE | `/buku/{id}` | Hapus buku | 200 | 404 |
| POST | `/buku/{id}/pinjam` | Pinjam buku | 201 | 400, 404, 409, 422 |
| POST | `/buku/{id}/kembali` | Kembalikan + hitung denda | 200 | 400, 404 |
| GET | `/riwayat` | Riwayat semua transaksi | 200 | — |
| GET | `/statistik` | Ringkasan koleksi | 200 | — |

### Contoh pagination + sorting

```
GET /buku?halaman=2&jumlah_per_halaman=2&urutkan=tahun&arah=turun
```
```json
{
  "data": [ ...2 buku... ],
  "meta": { "halaman": 2, "jumlah_per_halaman": 2, "total_data": 6, "total_halaman": 3 }
}
```

### Contoh respons error (error handling terpusat)

| Skenario | Status | Respons |
|---|---|---|
| `GET /buku/99` (id tidak ada) | 404 | `{"detail": "Buku dengan id 99 tidak ditemukan"}` |
| `POST /buku` judul kosong | 400 | `{"detail": "Judul tidak boleh kosong"}` |
| `POST /buku` tahun 1700 | 400 | `{"detail": "Tahun harus angka antara 1900 sampai 2100"}` |
| `POST /buku` tahun: `"abc"` | 422 | error tipe otomatis Pydantic |
| `GET /buku?urutkan=haha` | 400 | `{"detail": "Parameter urutkan hanya boleh: id, judul, ...}` |
| `GET /buku?halaman=0` | 422 | otomatis dari `Query(ge=1)` |
| Pinjam saat stok 0 | 409 | `{"detail": "Stok buku '...' habis, tidak bisa dipinjam"}` |
| Error tak terduga | 500 | `{"detail": "Terjadi kesalahan internal..."}` (tanpa stack trace) |

## Peta Ketentuan Tugas → Lokasi Kode

| Ketentuan | Implementasi |
|---|---|
| Variabel, tipe data, operator | `app/domain/library.py` (`tambah_buku`, `kembalikan_buku`, `statistik`) |
| Percabangan (if-else) | Validasi di `library.py`; denda di `items.py`; parameter query di `routers/buku.py` |
| Perulangan (for) | `ambil_semua()`, `kembalikan_buku()`, `statistik()`, `isi_data_contoh()` |
| Struktur data list & dict | `Perpustakaan._koleksi` (dict), `Perpustakaan._riwayat` (list) |
| **Encapsulation** | `items.py`: atribut privat `_stok` + `@property`/setter dengan validasi |
| **Inheritance** | `items.py`: `BukuCetak` & `BukuDigital` mewarisi `Buku` (`super().__init__`) |
| **Polymorphism** | `items.py`: `deskripsi()` & `hitung_denda()` dioverride tiap subclass |
| REST API + JSON | `app/routers/*` (FastAPI), seluruh respons JSON |
| Error handling | Exception handler global terpusat (`main.py`) + try-catch (`library.py`) + custom exception |
| Status code informatif | 200/201/400/404/409/422/500 (dites otomatis oleh 48 test) |
| Dockerfile valid & efisien | Multi-stage + layer cache + non-root + HEALTHCHECK |
| docker-compose.yml | `docker-compose.yml` dengan environment & healthcheck (nilai tambah) |
| Commit bertahap | 12+ commit dengan pesan deskriptif (lihat tab Commits) |

##  Video Tutorial

Video demonstrasi (10–15 menit) tersedia di Google Drive:
**`[TEMPEL LINK DI SINI — akses "Anyone with the link"]`**

Struktur video: (a) Pembukaan & identitas, (b) Penjelasan kode & GitHub (+pytest),
(c) Arsitektur & simulasi error (+middleware & pagination), (d) Demo `docker build`
& `docker run` (+penjelasan multi-stage & healthcheck).
