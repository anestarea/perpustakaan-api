"""
============================================================
REST API PERPUSTAKAAN - EDISI EXPERT (FastAPI)
============================================================
Arsitektur Client-Server (alur SATU request, dari kiri ke kanan):

    CLIENT (browser / Postman / aplikasi lain)
        |  HTTP request (JSON)
        v
    [MIDDLEWARE]  app/main.py
        mencatat log, request-id unik, dan durasi proses
        v
    [ROUTER]  app/routers/*  (lapisan API: routing + dokumentasi otomatis)
        |  Depends(get_perpus) --> dependency injection
        v
    [DOMAIN]  app/domain/*  (logika bisnis + OOP + custom exception)
        |  sukses --> HTTP 200 / 201
        |  gagal  --> raise custom exception
        v
    [EXCEPTION HANDLER GLOBAL]  app/main.py
        menerjemahkan exception menjadi status code informatif
        v
    CLIENT menerima HTTP response (JSON)

Tabel penanganan error (demonstrasikan ini di video!):
    Kasus                                     | Status Code
    ------------------------------------------|------------
    Judul/nama kosong, nilai tidak masuk akal | 400 Bad Request
    ID buku tidak ada                         | 404 Not Found
    Meminjam saat stok 0                      | 409 Conflict
    Tipe data JSON salah (mis. tahun: "abc")  | 422 Unprocessable (otomatis Pydantic)
    Parameter query salah (mis. urutkan=haha) | 400 Bad Request
    Error tak terduga di server               | 500 Internal Server Error
"""

import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app import database
from app.domain.library import (
    BukuTidakDitemukanError,
    StokHabisError,
    ValidasiError,
)
from app.routers import buku, transaksi, umum
from app.settings import settings

# ------------------------------------------------------------
# LOGGING (pengganti print) - tampil di terminal & log Docker
# ------------------------------------------------------------
logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
)
logger = logging.getLogger("perpustakaan")

# ------------------------------------------------------------
# Inisialisasi aplikasi
# ------------------------------------------------------------
app = FastAPI(
    title=settings.nama_aplikasi,
    description="Proyek tugas terstruktur: Fundamental Pemrograman, OOP, "
                "Arsitektur REST API, dan Containerization (Docker). "
                "Edisi expert: router modular, dependency injection, "
                "middleware, pagination, unit test, dan CI.",
    version=settings.versi,
)

database.siapkan_data_awal()
app.include_router(umum.router)
app.include_router(buku.router)
app.include_router(transaksi.router)


# ------------------------------------------------------------
# EXCEPTION HANDLER GLOBAL (error handling TERPUSAT)
# ------------------------------------------------------------
# Setiap custom exception "diterjemahkan" menjadi HTTP status code
# yang tepat di SATU tempat. Ini bentuk yang lebih rapi daripada
# menulis try-catch berulang di setiap route - prinsip DRY
# (Don't Repeat Yourself).
# ------------------------------------------------------------
@app.exception_handler(ValidasiError)
async def tangani_validasi(request: Request, exc: ValidasiError):
    """ValidasiError dari domain -> HTTP 400 Bad Request."""
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(BukuTidakDitemukanError)
async def tangani_tidak_ditemukan(request: Request, exc: BukuTidakDitemukanError):
    """BukuTidakDitemukanError dari domain -> HTTP 404 Not Found."""
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(StokHabisError)
async def tangani_stok_habis(request: Request, exc: StokHabisError):
    """StokHabisError dari domain -> HTTP 409 Conflict."""
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(Exception)
async def tangani_error_internal(request: Request, exc: Exception):
    """Error tak terduga -> HTTP 500 rapi, tanpa stack trace mentah,
    sehingga aplikasi tidak pernah 'crash' di mata client."""
    logger.error(f"Error tak terduga: {exc!r}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Terjadi kesalahan internal pada server "
                      "(Internal Server Error)",
        },
    )


# ------------------------------------------------------------
# MIDDLEWARE: berjalan untuk SETIAP request sebelum & sesudah route
# ------------------------------------------------------------
@app.middleware("http")
async def middleware_logging(request: Request, call_next):
    id_request = uuid.uuid4().hex[:8]          # id unik utk tracing
    mulai = time.perf_counter()

    response = await call_next(request)        # lanjut ke router/domain

    durasi_ms = (time.perf_counter() - mulai) * 1000
    response.headers["X-Request-ID"] = id_request
    response.headers["X-Process-Time-Ms"] = f"{durasi_ms:.1f}"
    logger.info(
        f"[{id_request}] {request.method} {request.url.path}"
        f" -> {response.status_code} ({durasi_ms:.1f} ms)"
    )
    return response
