"""
============================================================
INTEGRATION TEST: menguji endpoint API lewat HTTP (TestClient)
============================================================
Menguji bagian rubrik #2 & #3: arsitektur API, JSON, error
handling (status code), middleware, pagination, dan CI-ready.
"""

from fastapi.testclient import TestClient


# ================= ENDPOINT UMUM =================
def test_health(klien: TestClient):
    r = klien.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert "uptime_detik" in body and "versi" in body


def test_info_api_json(klien: TestClient):
    """Info API (JSON) berpindah ke /api-info karena / kini web UI."""
    r = klien.get("/api-info")
    assert r.status_code == 200
    assert "endpoint" in r.json()


def test_antarmuka_web_html(klien: TestClient):
    """Root / menyajikan halaman web (HTML) antarmuka pengguna."""
    r = klien.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert "Perpustakaan" in r.text


def test_middleware_menyisipkan_header_tracing(klien: TestClient):
    """Setiap response wajib membawa X-Request-ID & durasi proses."""
    r = klien.get("/health")
    assert "X-Request-ID" in r.headers
    assert "X-Process-Time-Ms" in r.headers


# ================= DAFTAR BUKU + PAGINATION =================
def test_daftar_buku(klien: TestClient):
    r = klien.get("/buku")
    assert r.status_code == 200
    body = r.json()
    assert body["meta"]["total_data"] == 6
    assert len(body["data"]) == 6


def test_pencarian_kata_kunci(klien: TestClient):
    r = klien.get("/buku", params={"q": "python"})
    assert r.status_code == 200
    assert r.json()["meta"]["total_data"] == 1


def test_filter_jenis_dan_validasinya(klien: TestClient):
    r = klien.get("/buku", params={"jenis": "digital"})
    assert r.json()["meta"]["total_data"] == 2
    r = klien.get("/buku", params={"jenis": "majalah"})   # tidak valid
    assert r.status_code == 400


def test_pagination(klien: TestClient):
    r = klien.get("/buku", params={"halaman": 2, "jumlah_per_halaman": 2})
    body = r.json()
    assert len(body["data"]) == 2
    assert body["meta"] == {
        "halaman": 2, "jumlah_per_halaman": 2,
        "total_data": 6, "total_halaman": 3,
    }


def test_sorting_naik_dan_turun(klien: TestClient):
    r = klien.get("/buku", params={"urutkan": "tahun", "arah": "naik"})
    tahun = [b["tahun"] for b in r.json()["data"]]
    assert tahun == sorted(tahun)

    r = klien.get("/buku", params={"urutkan": "tahun", "arah": "turun"})
    tahun = [b["tahun"] for b in r.json()["data"]]
    assert tahun == sorted(tahun, reverse=True)


def test_parameter_urutkan_tidak_valid_400(klien: TestClient):
    r = klien.get("/buku", params={"urutkan": "haha"})
    assert r.status_code == 400
    assert "urutkan" in r.json()["detail"]


def test_parameter_halaman_nol_422(klien: TestClient):
    """halaman=0 melanggar Query(ge=1) -> 422 otomatis dari Pydantic."""
    assert klien.get("/buku", params={"halaman": 0}).status_code == 422


# ================= CRUD + ERROR HANDLING =================
def test_detail_buku_404(klien: TestClient):
    r = klien.get("/buku/999")
    assert r.status_code == 404
    assert "999" in r.json()["detail"]


def test_tambah_buku_sukses_201(klien: TestClient):
    r = klien.post("/buku", json={
        "judul": "OOP Itu Mudah", "penulis": "Rina", "tahun": 2024,
        "stok": 5, "jenis": "digital", "format_file": "PDF"})
    assert r.status_code == 201
    assert r.json()["data"]["jenis"] == "digital"


def test_tambah_judul_kosong_400(klien: TestClient):
    r = klien.post("/buku", json={
        "judul": "  ", "penulis": "Rina", "tahun": 2024, "stok": 1})
    assert r.status_code == 400
    assert "Judul" in r.json()["detail"]


def test_tambah_tipe_data_salah_422(klien: TestClient):
    r = klien.post("/buku", json={
        "judul": "A", "penulis": "B", "tahun": "abc", "stok": 1})
    assert r.status_code == 422


def test_update_buku_200_dan_404(klien: TestClient):
    r = klien.put("/buku/4", json={"stok": 7})
    assert r.status_code == 200
    assert r.json()["data"]["stok"] == 7
    assert klien.put("/buku/999", json={"stok": 1}).status_code == 404


def test_update_stok_minus_400(klien: TestClient):
    assert klien.put("/buku/4", json={"stok": -2}).status_code == 400


def test_hapus_buku_200_lalu_404(klien: TestClient):
    assert klien.delete("/buku/6").status_code == 200
    assert klien.delete("/buku/6").status_code == 404    # sudah terhapus


# ================= TRANSAKSI =================
def test_pinjam_201_dan_stok_berkurang(klien: TestClient):
    stok_awal = klien.get("/buku/1").json()["stok"]
    r = klien.post("/buku/1/pinjam", json={"nama_peminjam": "Sari"})
    assert r.status_code == 201
    assert klien.get("/buku/1").json()["stok"] == stok_awal - 1


def test_pinjam_404(klien: TestClient):
    assert klien.post(
        "/buku/999/pinjam", json={"nama_peminjam": "X"}).status_code == 404


def test_pinjam_nama_kosong_400(klien: TestClient):
    assert klien.post(
        "/buku/1/pinjam", json={"nama_peminjam": "  "}).status_code == 400


def test_pinjam_stok_habis_409(klien: TestClient):
    r = klien.post("/buku", json={
        "judul": "Langka", "penulis": "P", "tahun": 2024, "stok": 0})
    id_baru = r.json()["data"]["id"]
    assert klien.post(
        f"/buku/{id_baru}/pinjam",
        json={"nama_peminjam": "Sari"}).status_code == 409


def test_kembali_denda_cetak_3000(klien: TestClient):
    r = klien.post("/buku/2/kembali", json={"nama_peminjam": "Budi Santoso"})
    assert r.status_code == 200
    body = r.json()
    assert body["data"]["denda_rp"] == 3_000
    assert "3.000" in body["pesan"]


def test_kembali_denda_digital_dibatasi_2000(klien: TestClient):
    r = klien.post("/buku/3/kembali", json={"nama_peminjam": "Andi Wijaya"})
    assert r.json()["data"]["denda_rp"] == 2_000


def test_kembali_tanpa_transaksi_aktif_404(klien: TestClient):
    assert klien.post(
        "/buku/1/kembali",
        json={"nama_peminjam": "Orang Asing"}).status_code == 404


def test_riwayat(klien: TestClient):
    r = klien.get("/riwayat")
    assert r.status_code == 200
    assert r.json()["jumlah"] == 2       # dari data contoh


def test_statistik(klien: TestClient):
    r = klien.get("/statistik")
    assert r.status_code == 200
    assert r.json()["total_judul"] == 6
