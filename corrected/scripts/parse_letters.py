"""Re-parse the saved GRAS response letters (no downloading).

Usage:  python -I parse_letters.py <data_dir>
Reads <data_dir>/letters/GRN_NNNN.pdf and <data_dir>/letter_dates.csv (for letter URLs and status),
writes <data_dir>/letter_dates_v2.csv with:
  received       date FDA received the notice itself
  filed          date FDA filed the notice
  cease_request  date FDA received a request to cease evaluation (ceased notices only)
Fixes v1: "We received the request on X" in cease letters is not the notice receipt date, and some PDFs
render the "fi" ligature as "(cid:1)".
"""
import csv, pathlib, re, sys
import pdfplumber

DATA = pathlib.Path(sys.argv[1])
MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}"


def text(pdf):
    with pdfplumber.open(pdf) as p:
        t = " ".join((pg.extract_text() or "") for pg in p.pages[:2])
    return re.sub(r"\s+", " ", t.replace("(cid:1)", "fi").replace("ﬁ", "fi"))


def parse(t):
    rec = ""
    for m in re.finditer(r"We received (.{0,250}?) on (" + MONTH + ")", t, re.I):
        if "notice" in m.group(1).lower() and not any(w in m.group(1).lower() for w in ("request", "amendment", "supplement")):
            rec = m.group(2)
            break
    fil = re.search(r"filed (?:it|the notice|this notice)? ?on (" + MONTH + ")", t, re.I)
    cease = re.search(r"received (?:the|this|your) request on (" + MONTH + ")", t, re.I)
    return rec, fil.group(1) if fil else "", cease.group(1) if cease else ""


def main():
    old = list(csv.DictReader(open(DATA / "letter_dates.csv", encoding="utf-8")))
    out = []
    for r in old:
        pdf = DATA / "letters" / f"GRN_{int(r['grn']):04d}.pdf"
        row = {"grn": r["grn"], "letter_url": r["letter_url"], "received": "", "filed": "", "cease_request": ""}
        if pdf.exists():
            row["received"], row["filed"], row["cease_request"] = parse(text(pdf))
            row["status"] = "ok" if row["filed"] or row["received"] else "no_dates_found"
        else:
            row["status"] = r["status"]
        out.append(row)
    cols = ["grn", "status", "letter_url", "received", "filed", "cease_request"]
    with open(DATA / "letter_dates_v2.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    n = len(out)
    print(f"{n} letters | filed {sum(bool(r['filed']) for r in out)} | received {sum(bool(r['received']) for r in out)} "
          f"| cease_request {sum(bool(r['cease_request']) for r in out)} | no filed date: "
          f"{[r['grn'] for r in out if not r['filed']]}")


if __name__ == "__main__":
    main()
