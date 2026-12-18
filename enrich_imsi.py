#!/usr/bin/env python3
"""
Enriquece a saida do tshark (IMSI/MCC/MNC) com nome de pais e operadora,
em tempo real. Le uma tabela MCC-MNC em JSON (formato cavoq/mcc-mnc-list:
registros com mcc, mnc, countryName, brand, operator).

Uso:
  tshark -i lo -l -f "udp port 4729" -Y "e212.assoc.imsi" \
    -T fields -e frame.number -e e212.assoc.imsi \
    -e e212.assoc.mcc -e e212.assoc.mnc -E separator=, \
  | python3 -u enrich_imsi.py mcc-mnc-list.json
"""
import sys
import json

if len(sys.argv) < 2:
    sys.exit("uso: enrich_imsi.py <tabela.json>")

with open(sys.argv[1], encoding="utf-8") as f:
    records = json.load(f)

# monta o indice (mcc, mnc) -> (pais, operadora)
lookup = {}
for r in records:
    mcc = str(r.get("mcc") or "").strip()
    mnc = str(r.get("mnc") or "").strip()
    if not (mcc and mnc):
        continue
    name = r.get("operator") or r.get("brand") or "?"
    country = r.get("countryName") or r.get("country") or "?"
    lookup[(mcc, mnc)] = (country, name)


def find(mcc, mnc):
    # tenta variacoes de zero a esquerda (ex.: "6" vs "06" vs "006")
    candidates = {mnc, mnc.zfill(2), mnc.zfill(3), mnc.lstrip("0")}
    for m in candidates:
        hit = lookup.get((mcc, m))
        if hit:
            return hit
    return ("?", "?")


print("frame,imsi,mcc,mnc,pais,operadora", flush=True)

for line in sys.stdin:
    line = line.rstrip("\n")
    if not line:
        continue
    parts = line.split(",")
    while len(parts) < 4:
        parts.append("")
    frame, imsi, mcc, mnc = parts[0], parts[1], parts[2].strip(), parts[3].strip()
    country, operator = find(mcc, mnc)
    print(f"{frame},{imsi},{mcc},{mnc},{country},{operator}", flush=True)
