"""
test_algoritma.py
Unit test untuk membuktikan kebenaran algoritma.

Jalankan: python -m unittest test_algoritma.py -v
"""

import math
import random
import sys
import unittest

from algoritma import (
    count_recursive_calls,
    iterative_filter,
    recursion_depth_dc,
    recursive_filter,
    run_recursive,
    run_recursive_linear,
)


def make_data(confidences):
    return [{"id": i, "confidence": float(c)} for i, c in enumerate(confidences)]


class TestKebenaranFilter(unittest.TestCase):
    """Iteratif dan rekursif harus menghasilkan data yang sama persis."""

    def test_data_kosong(self):
        self.assertEqual(iterative_filter([], 50), [])
        self.assertEqual(run_recursive([], 50), [])

    def test_satu_data_lolos(self):
        data = make_data([80])
        self.assertEqual(iterative_filter(data, 50), data)
        self.assertEqual(run_recursive(data, 50), data)

    def test_satu_data_tidak_lolos(self):
        data = make_data([20])
        self.assertEqual(iterative_filter(data, 50), [])
        self.assertEqual(run_recursive(data, 50), [])

    def test_batas_sama_dengan_threshold_ikut_lolos(self):
        data = make_data([49.9, 50, 50.1])
        expected = [data[1], data[2]]
        self.assertEqual(iterative_filter(data, 50), expected)
        self.assertEqual(run_recursive(data, 50), expected)

    def test_semua_lolos(self):
        data = make_data([60, 70, 80, 90, 100])
        self.assertEqual(run_recursive(data, 0), data)
        self.assertEqual(iterative_filter(data, 0), data)

    def test_tidak_ada_yang_lolos(self):
        data = make_data([10, 20, 30])
        self.assertEqual(run_recursive(data, 100), [])
        self.assertEqual(iterative_filter(data, 100), [])

    def test_urutan_hasil_terjaga(self):
        data = make_data([90, 10, 95, 20, 99])
        result = run_recursive(data, 50)
        self.assertEqual([row["id"] for row in result], [0, 2, 4])

    def test_data_acak_iteratif_sama_dengan_rekursif(self):
        rng = random.Random(123)
        for n in [2, 3, 7, 64, 100, 1000, 4097]:
            data = make_data(rng.randint(0, 100) for _ in range(n))
            for threshold in [0, 25, 50, 75, 100]:
                with self.subTest(n=n, threshold=threshold):
                    self.assertEqual(iterative_filter(data, threshold),
                                     run_recursive(data, threshold))

    def test_rekursi_linear_sama_untuk_n_kecil(self):
        rng = random.Random(7)
        data = make_data(rng.randint(0, 100) for _ in range(200))
        self.assertEqual(run_recursive_linear(data, 60),
                         iterative_filter(data, 60))


class TestKasusBenchmark(unittest.TestCase):
    """Kasus terbaik/terburuk harus menghasilkan 0 dan n data lolos."""

    def setUp(self):
        rng = random.Random(1)
        self.data = make_data(rng.randint(0, 100) for _ in range(500))

    def test_kasus_terbaik_tidak_ada_yang_lolos(self):
        from benchmark import CASES
        threshold = CASES["terbaik"]["threshold"]
        self.assertEqual(iterative_filter(self.data, threshold), [])
        self.assertEqual(run_recursive(self.data, threshold), [])

    def test_kasus_terburuk_semua_lolos(self):
        from benchmark import CASES
        threshold = CASES["terburuk"]["threshold"]
        self.assertEqual(len(iterative_filter(self.data, threshold)), 500)
        self.assertEqual(len(run_recursive(self.data, threshold)), 500)


class TestAnalisisKompleksitas(unittest.TestCase):
    """Membuktikan klaim jumlah pemanggilan dan kedalaman rekursi."""

    def _hitung_pemanggilan_dan_kedalaman(self, n):
        import algoritma
        original = algoritma.recursive_filter
        counter = {"calls": 0, "depth": 0, "max_depth": 0}

        def wrapped(*args):
            counter["calls"] += 1
            counter["depth"] += 1
            counter["max_depth"] = max(counter["max_depth"], counter["depth"])
            try:
                return original(*args)
            finally:
                counter["depth"] -= 1

        algoritma.recursive_filter = wrapped
        try:
            wrapped(make_data([50] * n), 0, 0, n, [])
        finally:
            algoritma.recursive_filter = original
        return counter["calls"], counter["max_depth"]

    def test_jumlah_pemanggilan_2n_minus_1(self):
        for n in [1, 2, 5, 16, 100, 1000]:
            with self.subTest(n=n):
                calls, _ = self._hitung_pemanggilan_dan_kedalaman(n)
                self.assertEqual(calls, 2 * n - 1)
                self.assertEqual(calls, count_recursive_calls(n))

    def test_kedalaman_log_n(self):
        for n in [1, 2, 5, 16, 100, 1000]:
            with self.subTest(n=n):
                _, depth = self._hitung_pemanggilan_dan_kedalaman(n)
                self.assertEqual(depth, recursion_depth_dc(n))
                self.assertLessEqual(depth, math.ceil(math.log2(max(n, 1))) + 1)

    def test_divide_conquer_aman_untuk_data_besar(self):
        data = make_data([70] * 100_000)
        self.assertEqual(len(run_recursive(data, 50)), 100_000)

    def test_rekursi_linear_gagal_di_atas_batas(self):
        n = sys.getrecursionlimit() + 10
        data = make_data([70] * n)
        with self.assertRaises(RecursionError):
            run_recursive_linear(data, 50)


if __name__ == "__main__":
    unittest.main(verbosity=2)
