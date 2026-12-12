"""
benchmark.py
Persiapan data, pengukuran running time, benchmark kasus terbaik /
rata-rata / terburuk, dan stress test kedalaman rekursi.
"""

import csv
import gc
import os
import random
import sys
import time
from datetime import date, timedelta
from statistics import median

from algoritma import (
    iterative_filter,
    recursion_depth_dc,
    recursion_depth_linear,
    run_recursive,
    run_recursive_linear,
)

OUTPUT_DIR = "output"
REPEAT = 7               # jumlah pengulangan pengukuran (diambil median)
MIN_DURATION = 0.005     # tiap pengukuran minimal 5 ms agar tidak "noise"

# Definisi kasus untuk algoritma penyaringan:
# jumlah operasi append bergantung pada berapa data yang lolos filter.
CASES = {
    "terbaik": {
        "judul": "Kasus Terbaik",
        "keterangan": "tidak ada hotspot yang lolos (threshold > 100)",
        "threshold": 101,
    },
    "rata_rata": {
        "judul": "Kasus Rata-rata",
        "keterangan": "sebagian hotspot lolos (threshold dari pengguna)",
        "threshold": None,  # diisi threshold pilihan pengguna
    },
    "terburuk": {
        "judul": "Kasus Terburuk",
        "keterangan": "semua hotspot lolos (threshold = 0)",
        "threshold": 0,
    },
}


# ---------------------------------------------------------------------------
# PERSIAPAN DATA
# ---------------------------------------------------------------------------
def output_path(filename):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    return os.path.join(OUTPUT_DIR, filename)


def load_hotspot_data(filename):
    """Membaca data CSV dan memvalidasi kolom confidence (angka 0-100)."""
    if not os.path.exists(filename):
        raise FileNotFoundError(f"File '{filename}' tidak ditemukan.")

    records = []
    with open(filename, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames or "confidence" not in reader.fieldnames:
            raise ValueError(
                "CSV wajib memiliki kolom bernama 'confidence'. "
                "Contoh header: latitude,longitude,acq_date,confidence"
            )

        for row_number, row in enumerate(reader, start=2):
            try:
                confidence = float(row["confidence"])
            except (TypeError, ValueError):
                raise ValueError(
                    f"Nilai confidence pada baris {row_number} bukan angka."
                )
            if not 0 <= confidence <= 100:
                raise ValueError(
                    f"Nilai confidence pada baris {row_number} harus 0-100."
                )
            row["confidence"] = confidence
            records.append(row)

    if not records:
        raise ValueError("File CSV tidak memiliki data hotspot.")
    return records


def generate_simulated_data(filename, total_rows=10000, seed=42):
    """
    Membuat dataset SIMULASI hotspot Karhutla (bukan data resmi) dengan
    format latitude, longitude, acq_date, confidence, satellite.
    Seed tetap agar hasil bisa direproduksi.
    """
    rng = random.Random(seed)
    start_date = date(2026, 8, 1)
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            ["latitude", "longitude", "acq_date", "confidence", "satellite"]
        )
        for _ in range(total_rows):
            writer.writerow([
                f"{rng.uniform(-9.2, -8.0):.4f}",
                f"{rng.uniform(110.0, 111.8):.4f}",
                (start_date + timedelta(days=rng.randint(0, 30))).isoformat(),
                rng.randint(0, 100),
                rng.choice(["MODIS", "VIIRS"]),
            ])
    return filename


def summarize(data):
    values = [row["confidence"] for row in data]
    return {
        "jumlah": len(values),
        "minimum": min(values),
        "maksimum": max(values),
        "rata_rata": sum(values) / len(values),
        "kolom": list(data[0].keys()),
    }


# ---------------------------------------------------------------------------
# PENGUKURAN WAKTU
# ---------------------------------------------------------------------------
def measure_time(function, data, threshold, repeat=REPEAT):
    """
    Mengukur running time satu kali eksekusi (dalam detik).

    Untuk input kecil, satu eksekusi terlalu cepat (mikrodetik) sehingga
    hasilnya didominasi noise. Karena itu fungsi dijalankan berkali-kali
    dalam satu pengukuran (seperti modul timeit), lalu dibagi jumlahnya.
    Pengukuran diulang beberapa kali dan diambil MEDIAN. Garbage
    collector dimatikan sementara selama pengukuran.
    """
    loops = 1
    while True:
        start = time.perf_counter()
        for _ in range(loops):
            function(data, threshold)
        if time.perf_counter() - start >= MIN_DURATION:
            break
        loops *= 2

    gc_was_enabled = gc.isenabled()
    gc.disable()
    try:
        durations = []
        for _ in range(repeat):
            start = time.perf_counter()
            for _ in range(loops):
                function(data, threshold)
            durations.append((time.perf_counter() - start) / loops)
    finally:
        if gc_was_enabled:
            gc.enable()
    return median(durations)


def build_sizes(maximum):
    """Daftar input size yang tersebar sampai nilai maksimum."""
    candidates = [1, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000,
                  10000, 20000, 50000, 100000]
    sizes = {size for size in candidates if size <= maximum}
    for fraction in (0.25, 0.5, 0.75):
        point = int(maximum * fraction)
        if point >= 1:
            sizes.add(point)
    sizes.add(maximum)
    return sorted(sizes)


# ---------------------------------------------------------------------------
# BENCHMARK PER KASUS
# ---------------------------------------------------------------------------
def run_benchmark(data, threshold, progress=True):
    """
    Mengukur iteratif vs rekursif untuk beberapa input size.
    Mengembalikan list dict: input_size, lolos, iteratif_ms, rekursif_ms, rasio.
    """
    results = []
    for size in build_sizes(len(data)):
        subset = data[:size]
        it_ms = measure_time(iterative_filter, subset, threshold) * 1000
        rec_ms = measure_time(run_recursive, subset, threshold) * 1000
        results.append({
            "input_size": size,
            "lolos": len(iterative_filter(subset, threshold)),
            "iteratif_ms": it_ms,
            "rekursif_ms": rec_ms,
            "rasio": rec_ms / it_ms if it_ms > 0 else 0.0,
        })
        if progress:
            print(f"    n = {size:<8} selesai")
    return results


def run_all_cases(data, user_threshold, progress=True):
    """Menjalankan benchmark untuk kasus terbaik, rata-rata, dan terburuk."""
    all_results = {}
    for key, case in CASES.items():
        threshold = user_threshold if case["threshold"] is None \
            else case["threshold"]
        if progress:
            print(f"\n  {case['judul']} — {case['keterangan']}:")
        all_results[key] = {
            "judul": case["judul"],
            "keterangan": case["keterangan"],
            "threshold": threshold,
            "hasil": run_benchmark(data, threshold, progress),
        }
    return all_results


def save_benchmark_csv(results, filename):
    path = output_path(filename)
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["input_size", "hotspot_lolos", "iteratif_ms",
                         "rekursif_ms", "rasio_rekursif_per_iteratif"])
        for row in results:
            writer.writerow([row["input_size"], row["lolos"],
                             f"{row['iteratif_ms']:.6f}",
                             f"{row['rekursif_ms']:.6f}",
                             f"{row['rasio']:.3f}"])
    return path


# ---------------------------------------------------------------------------
# STRESS TEST KEDALAMAN REKURSI
# ---------------------------------------------------------------------------
def run_stress_test(data, threshold):
    """
    Membandingkan rekursi divide and conquer (kedalaman O(log n)) dengan
    rekursi linear (kedalaman O(n)). Rekursi linear gagal (RecursionError)
    saat kedalamannya melewati batas rekursi Python.
    """
    limit = sys.getrecursionlimit()
    candidates = [10, 100, 500, 900, 990, 1000, 2000, 5000, 10000,
                  50000, 100000]
    sizes = sorted({s for s in candidates if s <= len(data)} | {len(data)})

    results = []
    for size in sizes:
        subset = data[:size]
        row = {
            "input_size": size,
            "kedalaman_dc": recursion_depth_dc(size),
            "kedalaman_linear": recursion_depth_linear(size),
            "status_dc": "OK",
            "status_linear": "OK",
        }
        try:
            run_recursive(subset, threshold)
        except RecursionError:
            row["status_dc"] = "RecursionError"
        try:
            run_recursive_linear(subset, threshold)
        except RecursionError:
            row["status_linear"] = "RecursionError"
        results.append(row)
    return limit, results


def save_stress_csv(results, filename="stress_rekursif.csv"):
    path = output_path(filename)
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["input_size", "kedalaman_divide_conquer",
                         "status_divide_conquer", "kedalaman_linear",
                         "status_linear"])
        for row in results:
            writer.writerow([row["input_size"], row["kedalaman_dc"],
                             row["status_dc"], row["kedalaman_linear"],
                             row["status_linear"]])
    return path
