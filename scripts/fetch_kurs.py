#!/usr/bin/env python3
"""
Ambil kurs pajak mingguan (KMK Nilai Kurs) dari fiskal.kemenkeu.go.id
dan simpan sebagai kurs.json untuk Kalkulator Pajak Barang Impor.

Pemakaian:
  python scripts/fetch_kurs.py                # ambil kurs yang berlaku hari ini (WIB)
  python scripts/fetch_kurs.py --html f.html  # uji parser dengan file HTML lokal
Keluar dengan kode 1 jika gagal, agar kurs.json lama tidak tertimpa data rusak.
"""
import argparse, json, re, sys
from datetime import datetime, timedelta, timezone

import requests
from bs4 import BeautifulSoup

BASE = "https://fiskal.kemenkeu.go.id/informasi-publik/kurs-pajak"
OUT = "kurs.json"
WIB = timezone(timedelta(hours=7))
BULAN = {"januari": 1, "februari": 2, "maret": 3, "april": 4, "mei": 5, "juni": 6, "juli": 7,
         "agustus": 8, "september": 9, "oktober": 10, "november": 11, "desember": 12,
         "jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "agu": 8, "agt": 8,
         "sep": 9, "okt": 10, "nov": 11, "des": 12}
PER_100 = {"JPY"}  # nilai rupiah per 100 unit


def to_num(s):
    s = re.sub(r"[^\d,.\-]", "", s)
    return float(s.replace(".", "").replace(",", "."))


def to_iso(s):
    m = re.match(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", s.strip())
    if not m:
        raise ValueError("tanggal tidak dikenali: " + s)
    return f"{int(m[3]):04d}-{BULAN[m[2].lower()]:02d}-{int(m[1]):02d}"


def parse(html, url):
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    kmk = re.search(r"KMK\s+Nomor\s+([\w./-]+/\d{4})", text, re.I)
    per = re.search(r"Tanggal\s+berlaku\s*:?\s*(\d{1,2}\s+\w+\s+\d{4})\s*[-–s.d]+\s*(\d{1,2}\s+\w+\s+\d{4})", text, re.I)
    if not kmk or not per:
        raise ValueError("nomor KMK / periode tidak ditemukan (struktur halaman berubah?)")

    kurs = {}
    for tr in soup.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
        if len(cells) < 3:
            continue
        row = " ".join(cells)
        code = re.search(r"\(([A-Z]{3})\)", row) or re.search(r"\b([A-Z]{3})\b", " ".join(cells[1:3]))
        if not code:
            continue
        code = code[1]
        nilai = None
        for c in cells[2:]:
            if re.fullmatch(r"[\d.]+,\d{2}", c.split()[0] if c.split() else ""):
                nilai = to_num(c.split()[0]); break
        if nilai is None:
            continue
        nama = re.sub(r"\s*\(?[A-Z]{3}\)?\s*", " ", cells[1]).replace("*", "").strip()
        kurs[code] = {"nama": nama, "nilai": nilai, "per": 100 if code in PER_100 else 1}

    if "USD" not in kurs or len(kurs) < 10:
        raise ValueError(f"tabel kurs tidak lengkap ({len(kurs)} mata uang)")
    if not (5000 < kurs["USD"]["nilai"] < 50000):
        raise ValueError("nilai USD tidak wajar: %s" % kurs["USD"]["nilai"])

    pdf = None
    for a in soup.find_all("a", href=True):
        if a["href"].lower().endswith(".pdf") and "kurs" in a["href"].lower():
            pdf = requests.compat.urljoin(BASE, a["href"]); break

    return {
        "sumber": url,
        "kmk": kmk[1],
        "berlaku_mulai": to_iso(per[1]),
        "berlaku_sampai": to_iso(per[2]),
        "pdf": pdf,
        "diambil": datetime.now(WIB).isoformat(timespec="seconds"),
        "kurs": kurs,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--html")
    ap.add_argument("--date", help="YYYY-MM-DD (default: hari ini WIB)")
    a = ap.parse_args()
    date = a.date or datetime.now(WIB).strftime("%Y-%m-%d")
    url = f"{BASE}?date={date}"
    try:
        if a.html:
            html = open(a.html, encoding="utf-8").read()
        else:
            r = requests.get(url, timeout=40, headers={"User-Agent": "Mozilla/5.0 (kurs-pajak-bridge)"})
            r.raise_for_status()
            html = r.text
        data = parse(html, url)
    except Exception as e:
        print("GAGAL:", e, file=sys.stderr)
        sys.exit(1)

    try:
        old = json.load(open(OUT, encoding="utf-8"))
        if old.get("kmk") == data["kmk"] and old.get("kurs") == data["kurs"]:
            print("Tidak ada perubahan:", data["kmk"]); return
    except FileNotFoundError:
        pass
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("Diperbarui:", data["kmk"], data["berlaku_mulai"], "s.d.", data["berlaku_sampai"], len(data["kurs"]), "mata uang")


if __name__ == "__main__":
    main()
