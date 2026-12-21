"""
visualisasi.py
Tabel di terminal, grafik matplotlib (PNG), dan dashboard HTML.
"""

import html
import json
import os
from datetime import datetime

import matplotlib.pyplot as plt

from algoritma import count_recursive_calls
from benchmark import CASES, REPEAT, output_path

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


# ---------------------------------------------------------------------------
# DASHBOARD HTML
# ---------------------------------------------------------------------------
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]


def _ribuan(n):
    """Format angka ribuan gaya Indonesia: 10000 -> 10.000."""
    return f"{n:,}".replace(",", ".")


def create_dashboard(all_results, stress_limit, stress_results, info,
                     user_threshold, filename="dashboard.html"):
    """Membuat dashboard HTML mandiri (tanpa internet) di folder output."""
    payload = {
        key: {
            "judul": value["judul"],
            "keterangan": value["keterangan"],
            "threshold": value["threshold"],
            "hasil": value["hasil"],
        }
        for key, value in all_results.items()
    }

    largest = all_results["rata_rata"]["hasil"][-1]
    n_max = largest["input_size"]
    avg_ratio = sum(r["rasio"] for r in all_results["rata_rata"]["hasil"]
                    if r["input_size"] >= 100) / max(1, sum(
                        1 for r in all_results["rata_rata"]["hasil"]
                        if r["input_size"] >= 100))
    first_fail = next((r["input_size"] for r in stress_results
                       if r["status_linear"] != "OK"), None)
    max_dc_depth = max(r["kedalaman_dc"] for r in stress_results)

    stress_rows = "".join(
        f"<tr><td>{_ribuan(r['input_size'])}</td><td>{r['kedalaman_dc']}</td>"
        f"<td class='{'ok' if r['status_dc'] == 'OK' else 'fail'}'>"
        f"{'✔ OK' if r['status_dc'] == 'OK' else '✖ ' + r['status_dc']}</td>"
        f"<td>{_ribuan(r['kedalaman_linear'])}</td>"
        f"<td class='{'ok' if r['status_linear'] == 'OK' else 'fail'}'>"
        f"{'✔ OK' if r['status_linear'] == 'OK' else '✖ ' + r['status_linear']}"
        "</td></tr>"
        for r in stress_results
    )

    now = datetime.now()
    template = _DASHBOARD_TEMPLATE
    replacements = {
        "__DATA__": json.dumps(payload),
        "__WAKTU__": f"{now.day} {BULAN[now.month - 1]} {now.year}, "
                     f"{now:%H:%M}",
        "__JUMLAH__": _ribuan(info["jumlah"]),
        "__THRESHOLD__": f"{user_threshold:g}",
        "__NMAX__": _ribuan(n_max),
        "__IT_MS__": f"{largest['iteratif_ms']:.3f}".replace(".", ","),
        "__REC_MS__": f"{largest['rekursif_ms']:.3f}".replace(".", ","),
        "__RASIO__": f"{avg_ratio:.1f}".replace(".", ","),
        "__LIMIT__": _ribuan(stress_limit),
        "__FAIL__": _ribuan(first_fail) if first_fail else "tidak terjadi",
        "__DCDEPTH__": str(max_dc_depth),
        "__STRESS_ROWS__": stress_rows,
        "__REPEAT__": str(REPEAT),
        "__CASE_NOTES__": "".join(
            f"<li><b>{html.escape(c['judul'])}</b>: "
            f"{html.escape(c['keterangan'])}</li>" for c in CASES.values()
        ),
    }
    for placeholder, value in replacements.items():
        template = template.replace(placeholder, value)

    path = output_path(filename)
    with open(path, "w", encoding="utf-8") as file:
        file.write(template)
    return os.path.abspath(path)


_DASHBOARD_TEMPLATE = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dashboard Analisis Kompleksitas — Hotspot Karhutla</title>
<style>
  :root {
    --surface: #ffffff; --page: #f6f6f4; --text: #191919; --muted: #666666;
    --grid: #e6e6e6; --border: #e2e2de;
    --it: #257de0; --rec: #f47230; --ok: #008a17; --fail: #dc3c3d;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --surface: #191919; --page: #111111; --text: #efefef; --muted: #9c9c9c;
      --grid: #2e2e2e; --border: #2e2e2e;
      --it: #338ced; --rec: #e76624; --ok: #0aac23; --fail: #eb6263;
    }
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: "Segoe UI", system-ui, sans-serif;
         background: var(--page); color: var(--text); line-height: 1.5; }
  .wrap { max-width: 1120px; margin: 0 auto; padding: 32px 20px 48px; }
  header h1 { margin: 0 0 4px; font-size: 26px; }
  header p { margin: 0; color: var(--muted); font-size: 14px; }
  .tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
           gap: 12px; margin: 24px 0; }
  .tile, .card { background: var(--surface); border: 1px solid var(--border);
                 border-radius: 10px; padding: 16px 18px; }
  .tile .label { font-size: 12px; color: var(--muted); text-transform: uppercase;
                 letter-spacing: .04em; }
  .tile .value { font-size: 28px; font-weight: 600; margin-top: 4px; }
  .tile .sub { font-size: 13px; color: var(--muted); }
  .card { margin-bottom: 16px; }
  .card h2 { margin: 0 0 4px; font-size: 18px; }
  .card .desc { margin: 0 0 12px; color: var(--muted); font-size: 14px; }
  .tabs { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 12px; }
  .tabs button { border: 1px solid var(--border); background: transparent;
                 color: var(--text); padding: 6px 14px; border-radius: 999px;
                 cursor: pointer; font: inherit; font-size: 14px; }
  .tabs button[aria-pressed="true"] { background: var(--text); color: var(--surface);
                                      border-color: var(--text); }
  .legend { display: flex; gap: 18px; font-size: 13px; margin-bottom: 6px; }
  .legend span::before { content: ""; display: inline-block; width: 14px; height: 3px;
                         border-radius: 2px; margin-right: 6px; vertical-align: middle;
                         background: var(--c); }
  .chart { position: relative; }
  svg text { fill: var(--muted); font-size: 12px; }
  .tooltip { position: absolute; pointer-events: none; background: var(--surface);
             border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px;
             font-size: 13px; box-shadow: 0 4px 14px rgba(0,0,0,.12);
             opacity: 0; transition: opacity .1s; white-space: nowrap; }
  .tooltip .sw { display: inline-block; width: 10px; height: 10px; border-radius: 3px;
                 margin-right: 6px; vertical-align: -1px; }
  table { width: 100%; border-collapse: collapse; font-size: 14px;
          font-variant-numeric: tabular-nums; }
  th, td { padding: 7px 10px; text-align: right; border-bottom: 1px solid var(--grid); }
  th:first-child, td:first-child { text-align: left; }
  th { font-weight: 600; color: var(--muted); font-size: 12px;
       text-transform: uppercase; letter-spacing: .03em; }
  td.ok { color: var(--ok); } td.fail { color: var(--fail); font-weight: 600; }
  .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  @media (max-width: 800px) { .grid2 { grid-template-columns: 1fr; } }
  ul { margin: 6px 0; padding-left: 20px; font-size: 14px; }
  code { font-size: 13px; }
  footer { color: var(--muted); font-size: 12px; margin-top: 24px; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Analisis Perbandingan Kompleksitas Algoritma</h1>
    <p>Iteratif vs Rekursif pada pengolahan data hotspot Karhutla ·
       dibuat __WAKTU__</p>
  </header>

  <section class="tiles">
    <div class="tile"><div class="label">Jumlah data</div>
      <div class="value">__JUMLAH__</div><div class="sub">baris hotspot</div></div>
    <div class="tile"><div class="label">Iteratif (n = __NMAX__)</div>
      <div class="value">__IT_MS__ ms</div><div class="sub">kasus rata-rata</div></div>
    <div class="tile"><div class="label">Rekursif (n = __NMAX__)</div>
      <div class="value">__REC_MS__ ms</div><div class="sub">kasus rata-rata</div></div>
    <div class="tile"><div class="label">Rekursif lebih lambat</div>
      <div class="value">≈ __RASIO__×</div><div class="sub">rata-rata untuk n ≥ 100</div></div>
  </section>

  <section class="card">
    <h2>Grafik running time</h2>
    <p class="desc">Median dari __REPEAT__ pengulangan. Arahkan kursor ke grafik untuk
      melihat angka tiap input size.</p>
    <div class="tabs" role="group" aria-label="Pilih kasus"></div>
    <div class="legend">
      <span style="--c: var(--it)">Iteratif — O(n)</span>
      <span style="--c: var(--rec)">Rekursif (divide &amp; conquer) — O(n)</span>
    </div>
    <div class="chart" id="chart"><div class="tooltip" id="tip"></div></div>
  </section>

  <section class="card">
    <h2>Tabel hasil benchmark</h2>
    <p class="desc" id="table-desc"></p>
    <table id="bench-table">
      <thead><tr><th>Input size</th><th>Hotspot lolos</th><th>Iteratif (ms)</th>
        <th>Rekursif (ms)</th><th>Rasio rek / it</th></tr></thead>
      <tbody></tbody>
    </table>
  </section>

  <section class="card">
    <h2>Stress test kedalaman rekursi</h2>
    <p class="desc">Batas rekursi Python: __LIMIT__. Rekursi linear mulai gagal di
      n = __FAIL__, sedangkan divide &amp; conquer paling dalam hanya __DCDEPTH__ level.</p>
    <table>
      <thead><tr><th>Input size</th><th>Kedalaman D&amp;C</th><th>Status D&amp;C</th>
        <th>Kedalaman linear</th><th>Status linear</th></tr></thead>
      <tbody>__STRESS_ROWS__</tbody>
    </table>
  </section>

  <section class="grid2">
    <div class="card">
      <h2>Analisis kompleksitas</h2>
      <table>
        <thead><tr><th>Algoritma</th><th>Waktu</th><th>Stack</th><th>Pemanggilan</th></tr></thead>
        <tbody>
          <tr><td>Iteratif</td><td>O(n)</td><td>O(1)</td><td>1</td></tr>
          <tr><td>Rekursif D&amp;C</td><td>O(n)</td><td>O(log n)</td><td>2n − 1</td></tr>
          <tr><td>Rekursif linear</td><td>O(n)</td><td>O(n)</td><td>n + 1</td></tr>
        </tbody>
      </table>
      <ul>
        <li>Rekursif D&amp;C: <code>T(n) = 2T(n/2) + O(1)</code> → Teorema Master
            (a = 2, b = 2) → <b>O(n)</b>.</li>
        <li>Kelas kompleksitas sama, tetapi rekursif lebih lambat karena
            overhead ±2n pemanggilan fungsi.</li>
      </ul>
    </div>
    <div class="card">
      <h2>Definisi kasus</h2>
      <ul>__CASE_NOTES__</ul>
      <p class="desc" style="margin-top:8px">Batas confidence kasus rata-rata:
        __THRESHOLD__. Ketiga kasus tetap Θ(n) karena setiap data selalu diperiksa;
        yang berbeda hanya jumlah operasi <code>append</code>.</p>
    </div>
  </section>

  <footer>Data hotspot adalah data contoh/simulasi, bukan data resmi kejadian Karhutla.
    Angka running time bergantung pada perangkat.</footer>
</div>

<script>
const DATA = __DATA__;
const keys = Object.keys(DATA);
let current = "rata_rata";

const tabs = document.querySelector(".tabs");
keys.forEach(k => {
  const b = document.createElement("button");
  b.textContent = DATA[k].judul;
  b.onclick = () => { current = k; render(); };
  b.dataset.key = k;
  tabs.appendChild(b);
});

function fmt(v) { return v.toLocaleString("id-ID", { maximumFractionDigits: 4 }); }

function niceMax(v) {
  const p = Math.pow(10, Math.floor(Math.log10(v)));
  for (const m of [1, 2, 2.5, 5, 10]) if (m * p >= v) return m * p;
  return 10 * p;
}

function render() {
  tabs.querySelectorAll("button").forEach(b =>
    b.setAttribute("aria-pressed", b.dataset.key === current));
  const c = DATA[current], rows = c.hasil;
  document.getElementById("table-desc").textContent =
    c.judul + " — " + c.keterangan + " (threshold " + c.threshold + ").";
  document.querySelector("#bench-table tbody").innerHTML = rows.map(r =>
    `<tr><td>${r.input_size.toLocaleString("id-ID")}</td>
     <td>${r.lolos.toLocaleString("id-ID")}</td>
     <td>${r.iteratif_ms.toFixed(6)}</td><td>${r.rekursif_ms.toFixed(6)}</td>
     <td>${r.rasio.toFixed(2)}×</td></tr>`).join("");
  drawChart(rows);
}

function drawChart(rows) {
  const box = document.getElementById("chart");
  box.querySelectorAll("svg").forEach(s => s.remove());
  const W = box.clientWidth || 900, H = 340, m = { t: 12, r: 36, b: 44, l: 64 };
  const xMax = niceMax(rows[rows.length - 1].input_size);
  const yMax = niceMax(Math.max(...rows.map(r => Math.max(r.iteratif_ms, r.rekursif_ms))));
  const x = v => m.l + v / xMax * (W - m.l - m.r);
  const y = v => H - m.b - v / yMax * (H - m.t - m.b);
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("width", W); svg.setAttribute("height", H);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "Grafik running time iteratif dan rekursif");
  const el = (tag, attrs, text) => {
    const e = document.createElementNS(ns, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    svg.appendChild(e); return e;
  };
  for (let i = 0; i <= 5; i++) {
    const v = yMax * i / 5;
    el("line", { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v),
                 stroke: "var(--grid)", "stroke-width": 1 });
    el("text", { x: m.l - 8, y: y(v) + 4, "text-anchor": "end" }, fmt(v));
    const xv = xMax * i / 5;
    el("text", { x: x(xv), y: H - m.b + 18, "text-anchor": "middle" },
       xv.toLocaleString("id-ID"));
  }
  el("text", { x: (W + m.l) / 2, y: H - 6, "text-anchor": "middle" },
     "Input size n (jumlah data hotspot)");
  el("text", { x: 14, y: (H - m.b) / 2, "text-anchor": "middle",
               transform: `rotate(-90 14 ${(H - m.b) / 2})` }, "Running time (ms)");

  const series = [["iteratif_ms", "var(--it)", "Iteratif"],
                  ["rekursif_ms", "var(--rec)", "Rekursif"]];
  series.forEach(([key, color]) => {
    el("polyline", { points: rows.map(r => `${x(r.input_size)},${y(r[key])}`).join(" "),
                     fill: "none", stroke: color, "stroke-width": 2,
                     "stroke-linejoin": "round", "stroke-linecap": "round" });
    rows.forEach(r => el("circle", { cx: x(r.input_size), cy: y(r[key]), r: 4,
                   fill: color, stroke: "var(--surface)", "stroke-width": 2 }));
  });

  const cross = el("line", { y1: m.t, y2: H - m.b, stroke: "var(--muted)",
                             "stroke-width": 1, "stroke-dasharray": "3 3", opacity: 0 });
  const overlay = el("rect", { x: m.l, y: m.t, width: W - m.l - m.r,
                               height: H - m.t - m.b, fill: "transparent" });
  const tip = document.getElementById("tip");
  overlay.addEventListener("mousemove", ev => {
    const rect = svg.getBoundingClientRect();
    const px = ev.clientX - rect.left;
    let best = rows[0];
    rows.forEach(r => { if (Math.abs(x(r.input_size) - px) < Math.abs(x(best.input_size) - px)) best = r; });
    const cx = x(best.input_size);
    cross.setAttribute("x1", cx); cross.setAttribute("x2", cx); cross.setAttribute("opacity", 1);
    tip.innerHTML = `<b>n = ${best.input_size.toLocaleString("id-ID")}</b><br>` +
      series.map(([k, col, name]) =>
        `<span class="sw" style="background:${col}"></span>${name}: ${fmt(best[k])} ms`).join("<br>") +
      `<br>Rasio: ${best.rasio.toLocaleString("id-ID", { maximumFractionDigits: 2 })}×`;
    tip.style.opacity = 1;
    const left = cx + 14 + 200 > W ? cx - 214 : cx + 14;
    tip.style.left = left + "px"; tip.style.top = (m.t + 10) + "px";
  });
  overlay.addEventListener("mouseleave", () => { tip.style.opacity = 0; cross.setAttribute("opacity", 0); });
  box.appendChild(svg);
}

window.addEventListener("resize", render);
render();
</script>
</body>
</html>
"""
