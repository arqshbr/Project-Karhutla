"""
visualisasi.py
Tabel di terminal dan grafik matplotlib (PNG).
"""

import matplotlib.pyplot as plt

from algoritma import count_recursive_calls
from benchmark import REPEAT, output_path

COLOR_ITERATIF = "#257de0"   # biru
COLOR_REKURSIF = "#f47230"   # oranye


# ---------------------------------------------------------------------------
# TABEL TERMINAL
# ---------------------------------------------------------------------------
def print_comparison_table(iterative_seconds, recursive_seconds,
                           iterative_count, recursive_count,
                           total, threshold):
    print("\n" + "=" * 76)
    print("                 TABEL PERBANDINGAN RUNNING TIME")
    print("=" * 76)
    print(f"Jumlah data diuji : {total}")
    print(f"Confidence minimum: {threshold:g}")
    print("-" * 76)
    print(f"{'Algoritma':<12}{'Running Time (ms)':>20}"
          f"{'Hotspot ditemukan':>20}{'Kompleksitas':>16}")
    print("-" * 76)
    print(f"{'Iteratif':<12}{iterative_seconds * 1000:>20.6f}"
          f"{iterative_count:>20}{'O(n)':>16}")
    print(f"{'Rekursif':<12}{recursive_seconds * 1000:>20.6f}"
          f"{recursive_count:>20}{'O(n)':>16}")
    print("=" * 76)

    if iterative_seconds > 0 and recursive_seconds > 0:
        if iterative_seconds < recursive_seconds:
            ratio = recursive_seconds / iterative_seconds
            print(f"Iteratif {ratio:.2f}x lebih cepat daripada rekursif.")
        else:
            ratio = iterative_seconds / recursive_seconds
            print(f"Rekursif {ratio:.2f}x lebih cepat daripada iteratif.")
    print(f"Jumlah pemanggilan fungsi rekursif: {count_recursive_calls(total)}"
          f" (2n - 1); iteratif: 1 pemanggilan dengan {total} putaran loop.")


def print_benchmark_table(title, results):
    print(f"\n{title}")
    print(f"{'Input Size':<12}{'Lolos':>8}{'Iteratif (ms)':>17}"
          f"{'Rekursif (ms)':>17}{'Rasio Rek/It':>15}")
    for row in results:
        print(f"{row['input_size']:<12}{row['lolos']:>8}"
              f"{row['iteratif_ms']:>17.6f}{row['rekursif_ms']:>17.6f}"
              f"{row['rasio']:>14.2f}x")


def print_stress_table(limit, results):
    print("\n" + "=" * 76)
    print("                 STRESS TEST KEDALAMAN REKURSI")
    print("=" * 76)
    print(f"Batas rekursi Python (sys.getrecursionlimit): {limit}")
    print("-" * 76)
    print(f"{'Input Size':<12}{'Kedalaman D&C':>14}{'Status D&C':>16}"
          f"{'Kedalaman Linear':>18}{'Status Linear':>16}")
    print("-" * 76)
    for row in results:
        print(f"{row['input_size']:<12}{row['kedalaman_dc']:>14}"
              f"{row['status_dc']:>16}{row['kedalaman_linear']:>18}"
              f"{row['status_linear']:>16}")
    print("=" * 76)
    print("Divide and conquer: kedalaman O(log n) -> aman untuk data besar.")
    print("Rekursi linear    : kedalaman O(n)     -> gagal saat n mendekati "
          "batas rekursi.")


# ---------------------------------------------------------------------------
# GRAFIK PNG
# ---------------------------------------------------------------------------
def _draw_case(ax, case_result, legend=True):
    results = case_result["hasil"]
    sizes = [row["input_size"] for row in results]
    ax.plot(sizes, [row["iteratif_ms"] for row in results], marker="o",
            markersize=5, linewidth=2, color=COLOR_ITERATIF,
            label="Iteratif — O(n)")
    ax.plot(sizes, [row["rekursif_ms"] for row in results], marker="s",
            markersize=5, linewidth=2, color=COLOR_REKURSIF,
            label="Rekursif (divide & conquer) — O(n)")
    ax.set_xlabel("Input Size n (jumlah data hotspot)")
    ax.set_ylabel("Running Time (milidetik)")
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    ax.grid(True, linestyle="--", alpha=0.4)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    if legend:
        ax.legend(frameon=False)


def save_case_graph(key, case_result):
    """Menyimpan grafik satu kasus ke output/grafik_<kasus>.png."""
    fig, ax = plt.subplots(figsize=(9, 5))
    _draw_case(ax, case_result)
    ax.set_title(f"Running Time — {case_result['judul']}\n"
                 f"({case_result['keterangan']}, median dari {REPEAT} "
                 "pengulangan)", fontsize=11)
    fig.tight_layout()
    path = output_path(f"grafik_{key}.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def show_all_cases(all_results):
    """Menampilkan ketiga kasus berdampingan dalam satu jendela."""
    fig, axes = plt.subplots(1, len(all_results), figsize=(15, 5),
                             sharey=True)
    y_max = max(max(row["iteratif_ms"], row["rekursif_ms"])
                for case in all_results.values() for row in case["hasil"])
    for ax, case_result in zip(axes, all_results.values()):
        _draw_case(ax, case_result, legend=False)
        ax.set_title(f"{case_result['judul']}\n{case_result['keterangan']}",
                     fontsize=10)
    axes[0].set_ylim(0, y_max * 1.08)   # skala sama untuk ketiga panel
    for ax in axes[1:]:
        ax.set_ylabel("")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, 0.93))
    fig.suptitle("Perbandingan Running Time Pengolahan Data Hotspot Karhutla",
                 fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    print("Tutup jendela grafik untuk kembali ke menu aplikasi.")
    plt.show()
    plt.close(fig)
