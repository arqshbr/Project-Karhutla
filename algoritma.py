"""
algoritma.py
Implementasi algoritma penyaringan hotspot Karhutla berdasarkan confidence.

Tiga varian:
1. iterative_filter      : perulangan for              -> O(n), stack O(1)
2. run_recursive         : rekursif divide and conquer -> O(n), stack O(log n)
3. run_recursive_linear  : rekursif linear (pembanding untuk uji kedalaman)
                           -> O(n), stack O(n), gagal untuk n besar
"""

import math


def iterative_filter(data, threshold):
    """
    Menyaring hotspot dengan perulangan.
    Setiap elemen diperiksa tepat sekali -> T(n) = n perbandingan.
    Kompleksitas waktu O(n), ruang tambahan O(1) (di luar hasil).
    """
    selected = []
    for hotspot in data:
        if hotspot["confidence"] >= threshold:
            selected.append(hotspot)
    return selected


def recursive_filter(data, threshold, start, end, selected):
    """
    Menyaring hotspot secara rekursif dengan divide and conquer.
    Rentang data dibagi dua sampai tersisa satu elemen.

    Relasi rekurens : T(n) = 2T(n/2) + O(1)
    Teorema Master  : a = 2, b = 2, f(n) = O(1) -> T(n) = O(n)
    Jumlah pemanggilan fungsi = 2n - 1, kedalaman stack O(log n).
    """
    if start >= end:
        return

    if end - start == 1:
        if data[start]["confidence"] >= threshold:
            selected.append(data[start])
        return

    middle = (start + end) // 2
    recursive_filter(data, threshold, start, middle, selected)
    recursive_filter(data, threshold, middle, end, selected)


def run_recursive(data, threshold):
    """Pembungkus recursive_filter agar pemanggilannya sama seperti iteratif."""
    selected = []
    recursive_filter(data, threshold, 0, len(data), selected)
    return selected


def recursive_linear_filter(data, threshold, index, selected):
    """
    Rekursi linear: periksa satu elemen, lalu panggil diri sendiri untuk
    elemen berikutnya.

    Relasi rekurens : T(n) = T(n-1) + O(1) -> T(n) = O(n)
    Kedalaman stack O(n), sehingga untuk n mendekati batas rekursi Python
    (default 1000) akan terjadi RecursionError.
    Dipakai hanya sebagai PEMBANDING di uji kedalaman rekursi.
    """
    if index >= len(data):
        return
    if data[index]["confidence"] >= threshold:
        selected.append(data[index])
    recursive_linear_filter(data, threshold, index + 1, selected)


def run_recursive_linear(data, threshold):
    selected = []
    recursive_linear_filter(data, threshold, 0, selected)
    return selected


def count_recursive_calls(n):
    """Jumlah pemanggilan recursive_filter (divide and conquer): 2n - 1."""
    return 2 * n - 1 if n > 0 else 1


def recursion_depth_dc(n):
    """Kedalaman maksimum stack divide and conquer: ceil(log2 n) + 1."""
    return math.ceil(math.log2(n)) + 1 if n > 1 else 1


def recursion_depth_linear(n):
    """Kedalaman maksimum stack rekursi linear: n + 1."""
    return n + 1
