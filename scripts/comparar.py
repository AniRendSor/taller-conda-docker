"""Compara dos TSV, normalizando finales de línea entre plataformas."""
import argparse
import difflib
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("a", type=Path)
p.add_argument("b", type=Path)
args = p.parse_args()
try:
    a = args.a.read_text(encoding="utf-8").splitlines()
    b = args.b.read_text(encoding="utf-8").splitlines()
except OSError as exc:
    p.exit(2, f"Error: {exc}\n")
if a != b:
    print("\n".join(difflib.unified_diff(a, b, str(args.a), str(args.b), lineterm="")))
    raise SystemExit(1)
print("OK: las filas de ambas salidas coinciden.")
