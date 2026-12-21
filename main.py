"""
main.py
KARHUTLA HOTSPOT ANALYZER — antarmuka utama (menu).
Analisis Perbandingan Kompleksitas Algoritma Iteratif dan Rekursif.

Jalankan: python main.py
"""

import os
import webbrowser
from pathlib import Path

from algoritma import iterative_filter, run_recursive
from benchmark import (
    REPEAT,
    generate_simulated_data,
    load_hotspot_data,
    measure_time,
    run_all_cases,
    run_stress_test,
    save_benchmark_csv,
    save_stress_csv,
    summarize,
)
from visualisasi import (
    create_dashboard,
    print_benchmark_table,
    print_comparison_table,
    print_stress_table,
    save_case_graph,
    show_all_cases,
)

# Jalankan relatif terhadap folder file ini, agar CSV & folder output
# selalu ditemukan walaupun terminal dibuka di folder lain.
os.chdir(Path(__file__).resolve().parent)

DATA_FILE = "hotspot_karhutla.csv"

# Menyimpan hasil terakhir agar dashboard tidak perlu mengukur ulang
last_run = {"cases": None, "threshold": None, "stress": None}


# ---------------------------------------------------------------------------
# INPUT
# ---------------------------------------------------------------------------
def ask_int(prompt, low, high):
    """Meminta bilangan bulat dalam rentang [low, high]; ulangi jika salah."""
    while True:
        try:
            value = int(input(prompt).strip())
        except ValueError:
            print("  Input harus berupa bilangan bulat.")
            continue
        if low <= value <= high:
            return value
        print(f"  Nilai harus berada di antara {low} dan {high}.")


def ask_float(prompt, low, high):
    """Meminta bilangan desimal dalam rentang [low, high]; ulangi jika salah."""
    while True:
        try:
            value = float(input(prompt).strip().replace(",", "."))
        except ValueError:
            print("  Input harus berupa angka.")
            continue
        if low <= value <= high:
            return value
        print(f"  Nilai harus berada di antara {low} dan {high}.")


def ask_parameters(data):
    input_size = ask_int(f"Masukkan input size (1-{len(data)}): ", 1, len(data))
    threshold = ask_float("Masukkan batas confidence (0-100): ", 0, 100)
    return data[:input_size], threshold


# ---------------------------------------------------------------------------
# MENU
# ---------------------------------------------------------------------------
def show_main_menu():
    print("\n" + "=" * 58)
    print("             KARHUTLA HOTSPOT ANALYZER")
    print("       Analisis Algoritma Iteratif dan Rekursif")
    print("=" * 58)
    print("1. Jalankan algoritma iteratif")
    print("2. Jalankan algoritma rekursif")
    print("3. Tampilkan tabel perbandingan running time")
    print("4. Tampilkan grafik running time (terbaik/rata-rata/terburuk)")
    print("5. Stress test kedalaman rekursi")
    print("6. Buat dashboard HTML")
    print("7. Lihat informasi data")
    print("0. Keluar")
    print("-" * 58)


def menu_single(name, function, data):
    subset, threshold = ask_parameters(data)
    result = function(subset, threshold)
    elapsed = measure_time(function, subset, threshold)
    print(f"\nAlgoritma {name} menemukan {len(result)} dari "
          f"{len(subset)} hotspot dengan confidence ≥ {threshold:g}.")
    print(f"Running time: {elapsed * 1000:.6f} ms "
          f"(median dari {REPEAT} pengulangan)")
    if result:
        print("Contoh hasil:", result[0])


def menu_table(data):
    subset, threshold = ask_parameters(data)
    iterative_result = iterative_filter(subset, threshold)
    recursive_result = run_recursive(subset, threshold)

    print("\nMengukur running time, mohon tunggu...")
    iterative_seconds = measure_time(iterative_filter, subset, threshold)
    recursive_seconds = measure_time(run_recursive, subset, threshold)

    print_comparison_table(
        iterative_seconds, recursive_seconds,
        len(iterative_result), len(recursive_result),
        len(subset), threshold,
    )
    print("Validasi hasil     :",
          "SAMA (kedua algoritma menghasilkan data identik)"
          if iterative_result == recursive_result else "BERBEDA")


def benchmark_all_cases(data):
    """Menjalankan benchmark 3 kasus, mencetak tabel, menyimpan CSV & PNG."""
    subset, threshold = ask_parameters(data)
    print("\nMenjalankan benchmark 3 kasus, mohon tunggu...")
    all_results = run_all_cases(subset, threshold)

    for key, case_result in all_results.items():
        print_benchmark_table(
            f"{case_result['judul'].upper()} — {case_result['keterangan']}",
            case_result["hasil"],
        )
        csv_path = save_benchmark_csv(case_result["hasil"],
                                      f"benchmark_{key}.csv")
        png_path = save_case_graph(key, case_result)
        print(f"  Disimpan: {csv_path}, {png_path}")

    last_run["cases"] = all_results
    last_run["threshold"] = threshold
    return all_results


def menu_graph(data):
    all_results = benchmark_all_cases(data)
    show_all_cases(all_results)


def menu_stress(data):
    threshold = ask_float("Masukkan batas confidence (0-100): ", 0, 100)
    print("\nMenjalankan stress test, mohon tunggu...")
    limit, results = run_stress_test(data, threshold)
    print_stress_table(limit, results)
    print(f"Hasil disimpan sebagai: {save_stress_csv(results)}")
    last_run["stress"] = (limit, results)


def menu_dashboard(data):
    if last_run["cases"] is None:
        print("\nBelum ada hasil benchmark, jalankan benchmark dulu.")
        benchmark_all_cases(data)
    if last_run["stress"] is None:
        print("\nMenjalankan stress test kedalaman rekursi...")
        limit, results = run_stress_test(data, last_run["threshold"])
        save_stress_csv(results)
        last_run["stress"] = (limit, results)

    limit, stress_results = last_run["stress"]
    path = create_dashboard(last_run["cases"], limit, stress_results,
                            summarize(data), last_run["threshold"])
    print(f"\nDashboard berhasil dibuat: {path}")
    try:
        webbrowser.open(Path(path).as_uri())
        print("Dashboard dibuka di browser.")
    except Exception:
        print("Buka file tersebut secara manual di browser.")


def menu_info(data):
    info = summarize(data)
    print("\nINFORMASI DATA")
    print(f"Jumlah seluruh data : {info['jumlah']}")
    print("Kolom yang tersedia :", ", ".join(info["kolom"]))
    print(f"Confidence minimum  : {info['minimum']:g}")
    print(f"Confidence maksimum : {info['maksimum']:g}")
    print(f"Confidence rata-rata: {info['rata_rata']:.2f}")
    print("Contoh 3 data pertama:")
    for row in data[:3]:
        print("  ", row)


def prepare_data():
    if not os.path.exists(DATA_FILE):
        print(f"\nFile '{DATA_FILE}' tidak ditemukan.")
        print("Membuat dataset simulasi 10.000 baris...")
        generate_simulated_data(DATA_FILE, 10000)
    return load_hotspot_data(DATA_FILE)


def main():
    try:
        data = prepare_data()
    except (FileNotFoundError, ValueError) as error:
        print(f"\nGagal memuat data: {error}")
        return

    print(f"\nBerhasil memuat {len(data)} data hotspot dari {DATA_FILE}.")

    actions = {
        "1": lambda: menu_single("ITERATIF", iterative_filter, data),
        "2": lambda: menu_single("REKURSIF", run_recursive, data),
        "3": lambda: menu_table(data),
        "4": lambda: menu_graph(data),
        "5": lambda: menu_stress(data),
        "6": lambda: menu_dashboard(data),
        "7": lambda: menu_info(data),
    }

    while True:
        show_main_menu()
        choice = input("Pilih menu (0-7): ").strip()

        if choice == "0":
            print("Terima kasih. Program selesai.")
            break

        action = actions.get(choice)
        if action is None:
            print("Pilihan tidak tersedia. Silakan pilih menu 0-7.")
            continue
        action()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan.")
