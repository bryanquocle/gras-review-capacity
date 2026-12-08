"""Collect FDA GRAS response letters and parse received / filed dates.

Usage:  python -I collect_letters.py <data_dir>
Reads <data_dir>/GRAS_inventory_2026-11-02.csv (closed notices with no filing date, i.e. ~2017 on), saves letters to <data_dir>/letters/GRN_NNNN.pdf and
writes <data_dir>/letter_dates.csv. Resume-safe: notices already in letter_dates.csv are skipped.
Polite: one request every ~1.5 s.
"""
import csv, html, pathlib, re, subprocess, sys, time
import pdfplumber

DATA = pathlib.Path(sys.argv[1])
LET = DATA / "letters"
OUT = DATA / "letter_dates.csv"
PAGE = "https://www.hfpappexternal.fda.gov/scripts/fdcc/index.cfm?set=GRASNotices&id={}"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
COLS = ["grn", "status", "letter_url", "received", "filed"]
MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}"


def fetch(url, dest):
    r = subprocess.run(["curl", "-sL", "--max-time", "90", "-A", UA, "-o", str(dest), "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    time.sleep(1.5)
    return r.stdout.strip()


def letter_link(page_html):
    # the first link after the "FDA's Letter" label on the notice page
    i = page_html.find("FDA&#39;s Letter")
    i = i if i >= 0 else page_html.find("FDA's Letter")
    if i < 0:
        return None
    m = re.search(r'href="([^"]+)"', page_html[i:i + 3000])
    return html.unescape(m.group(1)) if m else None


def dates(pdf):
    with pdfplumber.open(pdf) as p:
        t = " ".join((pg.extract_text() or "") for pg in p.pages[:2])
    t = re.sub(r"\s+", " ", t)
    rec = re.search(r"We received .{0,250}? on (" + MONTH + ")", t, re.I)
    fil = re.search(r"filed it on (" + MONTH + ")", t, re.I)
    return (rec.group(1) if rec else "", fil.group(1) if fil else "")


def main():
    LET.mkdir(parents=True, exist_ok=True)
    tmp = DATA / "_page.tmp"
    done = set()
    if OUT.exists():
        done = {r["grn"] for r in csv.DictReader(open(OUT, encoding="utf-8"))}
    else:
        csv.writer(open(OUT, "w", newline="", encoding="utf-8")).writerow(COLS)
    inv = list(csv.DictReader(open(DATA / f"GRAS_inventory_{__import__('os').environ.get('GRAS_DATE','2026-11-02')}.csv", encoding="utf-8")))
    grns = [re.search(r"\d+", r["GRAS Notice (GRN) No."]).group() for r in inv
            if r["Date of closure"].strip() and not r["Date of filing"].strip()]
    # pending notices have no letter yet; notices up to ~GRN 700 already carry a filing date in the inventory
    todo = [g for g in grns if g not in done]
    print(f"{len(grns)} closed notices, {len(todo)} to collect", flush=True)
    for n, g in enumerate(todo, 1):
        row = dict.fromkeys(COLS, "")
        row["grn"] = g
        try:
            code = fetch(PAGE.format(g), tmp)
            page = tmp.read_text(encoding="utf-8", errors="replace") if code == "200" else ""
            url = letter_link(page)
            if not url:
                row["status"] = f"no_letter_link (page HTTP {code})"
            else:
                row["letter_url"] = url
                pdf = LET / f"GRN_{int(g):04d}.pdf"
                if not pdf.exists():
                    fetch(url, pdf)
                if pdf.exists() and pdf.read_bytes()[:5] == b"%PDF-":
                    row["received"], row["filed"] = dates(pdf)
                    row["status"] = "ok" if row["received"] or row["filed"] else "no_dates_found"
                else:
                    pdf.unlink(missing_ok=True)
                    row["status"] = "letter_not_pdf"
        except Exception as e:
            row["status"] = f"error: {type(e).__name__}: {str(e)[:80]}"
        with open(OUT, "a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=COLS).writerow(row)
        if n % 25 == 0:
            print(f"{n}/{len(todo)} done", flush=True)
    tmp.unlink(missing_ok=True)
    rows = list(csv.DictReader(open(OUT, encoding="utf-8")))
    print("finished:", {s: sum(r["status"] == s for r in rows) for s in sorted({r["status"] for r in rows})})


if __name__ == "__main__":
    main()
