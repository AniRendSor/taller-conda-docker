"""Compara los ID seleccionados del TSV con los encabezados FASTA."""
import argparse
import csv
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--tabla", type=Path, default=Path("datos/muestras.tsv"))
p.add_argument("--fasta", type=Path, default=Path("datos/secuencias.fasta"))
p.add_argument("--min-bp", type=int, default=500)
p.add_argument("--salida", type=Path, required=True)
a = p.parse_args()
if a.min_bp < 0:
    p.error("--min-bp debe ser no negativo")
try:
    with a.tabla.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if not {"id", "longitud_bp", "qc"}.issubset(reader.fieldnames or []):
            raise ValueError("Faltan columnas en el TSV")
        selected = {row["id"] for row in reader
                    if row["qc"] == "pass" and int(row["longitud_bp"]) >= a.min_bp}
    with a.fasta.open(encoding="utf-8") as f:
        ids = {line[1:].split()[0] for line in f if line.startswith(">")}
    a.salida.parent.mkdir(parents=True, exist_ok=True)
    with a.salida.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("indicador", "valor"))
        writer.writerows((("min_bp", a.min_bp), ("seleccionados", len(selected)),
                          ("comunes", len(selected & ids)), ("faltantes", len(selected - ids))))
        for sample_id in sorted(selected - ids):
            writer.writerow(("id_faltante", sample_id))
except (OSError, ValueError, IndexError) as exc:
    p.exit(2, f"Error: {exc}\n")
print(f"Salida: {a.salida}")
