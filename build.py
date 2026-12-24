"""Compile the public edition from the authoritative, editable main.typ."""
import sys, subprocess, os
from pathlib import Path
import typst

os.chdir(Path(__file__).resolve().parent)
if '--figures' in sys.argv:
    subprocess.run([sys.executable, 'figures.py'], check=True)
pdf, warnings = typst.compile_with_warnings('main.typ')
for warning in warnings:
    print(warning, file=sys.stderr)
Path('Report.pdf').write_bytes(pdf)
print('Report.pdf', len(pdf), 'bytes,', len(warnings), 'warnings')
