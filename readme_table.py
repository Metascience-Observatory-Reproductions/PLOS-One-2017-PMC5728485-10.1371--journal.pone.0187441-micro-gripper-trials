"""Print the README's published-vs-generated table (first two and last row of each variable) from compare.csv."""
import csv
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).resolve().parent / "compare.csv", encoding="utf-8")))
by = {}
for r in rows:
    by.setdefault(r["variable"], []).append(r)
print("<table>")
print("<tr><th>variable</th><th>row</th><th>draw (0-based)</th><th>published</th><th>generated</th><th>difference</th></tr>")
for name, rs in by.items():
    for r in rs[:2] + [None] + rs[-1:]:
        if r is None:
            print(f'<tr><td colspan="6">rows 3–{len(rs) - 1} of {name} in compare.csv</td></tr>')
            continue
        print(f"<tr><td>{name}</td><td>{r['row']}</td><td>{r['draw']}</td><td>{r['published']}</td>"
              f"<td>{r['generated']}</td><td>{r['diff']}</td></tr>")
print("</table>")
