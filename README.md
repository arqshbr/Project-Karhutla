# Karhutla Hotspot Analyzer

Analisis perbandingan kompleksitas algoritma **iteratif** dan **rekursif** untuk
menyaring data hotspot kebakaran hutan dan lahan (Karhutla) berdasarkan nilai
`confidence`.

## Struktur folder

```
hotspot-karhutla/
├── output/                     # dibuat otomatis oleh program
│   ├── benchmark_terbaik.csv
│   ├── benchmark_rata_rata.csv
│   ├── benchmark_terburuk.csv
│   ├── grafik_terbaik.png
│   ├── grafik_rata_rata.png
│   ├── grafik_terburuk.png
│   ├── stress_rekursif.csv
│   └── dashboard.html
├── .gitignore
├── algoritma.py                # algoritma iteratif & rekursif
├── benchmark.py                # data, pengukuran waktu, 3 kasus, stress test
├── visualisasi.py              # tabel terminal, grafik PNG, dashboard HTML
├── main.py                     # antarmuka utama (menu)
├── test_algoritma.py           # unit test
├── hotspot_karhutla.csv        # dataset contoh (10.000 baris)
├── requirements.txt
└── README.md
```

## Cara menjalankan (Windows / VS Code)

1. Ekstrak ZIP, lalu buka foldernya di VS Code (**File → Open Folder**).
2. Buka **Terminal → New Terminal**, lalu jalankan:

```bash
python -m pip install -r requirements.txt
python main.py
```

Menjalankan unit test:

```bash
python -m unittest test_algoritma.py -v
```

Jika `hotspot_karhutla.csv` dihapus, program otomatis membuat dataset simulasi
10.000 baris saat dijalankan.

## Menu aplikasi

| No | Menu | Output |
|----|------|--------|
| 1 | Jalankan algoritma iteratif | jumlah hotspot & running time |
| 2 | Jalankan algoritma rekursif | jumlah hotspot & running time |
| 3 | Tabel perbandingan running time | tabel + validasi hasil sama |
| 4 | Grafik running time (3 kasus) | `benchmark_*.csv`, `grafik_*.png` |
| 5 | Stress test kedalaman rekursi | `stress_rekursif.csv` |
| 6 | Dashboard HTML | `dashboard.html` (dibuka otomatis di browser) |
| 7 | Informasi data | jumlah data & statistik confidence |

## Analisis algoritma

| Algoritma | Relasi rekurens | Waktu | Kedalaman stack | Pemanggilan fungsi |
|-----------|-----------------|-------|-----------------|--------------------|
| Iteratif | – | O(n) | O(1) | 1 |
| Rekursif divide & conquer | T(n) = 2T(n/2) + O(1) | O(n) | O(log n) | 2n − 1 |
| Rekursif linear (pembanding) | T(n) = T(n−1) + O(1) | O(n) | O(n) | n + 1 |

- Rekursif divide & conquer diselesaikan dengan **Teorema Master**
  (a = 2, b = 2, f(n) = O(1), kasus 1) sehingga hasilnya O(n).
- Walaupun kelas kompleksitasnya sama, rekursif lebih lambat karena
  *overhead* sekitar 2n pemanggilan fungsi di Python.
- Rekursi linear gagal (`RecursionError`) saat n mendekati batas rekursi
  Python (default 1000). Divide & conquer tetap aman karena kedalamannya
  hanya sekitar log₂ n (≈ 15 untuk 10.000 data).

### Kasus terbaik, rata-rata, terburuk

| Kasus | Kondisi | Operasi `append` |
|-------|---------|------------------|
| Terbaik | tidak ada hotspot yang lolos (threshold > 100) | 0 |
| Rata-rata | sebagian lolos (threshold dari pengguna) | sebagian dari n |
| Terburuk | semua hotspot lolos (threshold = 0) | n |

Ketiga kasus tetap **Θ(n)** karena setiap data selalu diperiksa tepat sekali.
Yang berbeda hanya jumlah operasi `append`, sehingga selisih waktunya kecil.

## Pengukuran waktu

- Memakai `time.perf_counter()`.
- Untuk input kecil, fungsi dijalankan berulang dalam satu pengukuran (seperti
  `timeit`) agar tidak didominasi noise.
- Diulang 7 kali dan diambil **median**; garbage collector dimatikan sementara.
- Angka dapat berbeda antarperangkat dan antarpercobaan.

## Catatan data

`hotspot_karhutla.csv` adalah **data simulasi**, bukan data resmi kejadian
Karhutla. Dataset lain (misalnya dari NASA FIRMS) dapat dipakai selama memiliki
kolom `confidence` bernilai numerik 0–100.
