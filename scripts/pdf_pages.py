#!/usr/bin/env python3
"""Turn a PDF into text with '=== PAGE n ===' markers so every fact can carry a page number.

  pdf_pages.py refs/datasheets/bq25756.pdf            -> refs/datasheets/txt/bq25756.txt
  pdf_pages.py <pdf> <first> <last>                   -> print those pages to stdout
"""
import pathlib
import subprocess
import sys

pdf = pathlib.Path(sys.argv[1])
args = ["pdftotext", "-layout"]
first = 1
if len(sys.argv) == 4:
    first = int(sys.argv[2])
    args += ["-f", sys.argv[2], "-l", sys.argv[3]]
text = subprocess.run(args + [str(pdf), "-"], capture_output=True, text=True, check=True).stdout
pages = text.split("\f")
out = "".join(f"\n=== PAGE {first + i} ===\n{p}" for i, p in enumerate(pages) if p.strip())
if len(sys.argv) == 4:
    print(out)
else:
    dst = pdf.parent / "txt" / (pdf.stem + ".txt")
    dst.parent.mkdir(exist_ok=True)
    dst.write_text(out)
    print(dst, len(pages), "pages")
