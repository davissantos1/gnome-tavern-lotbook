#!/usr/bin/env python3
"""Falha se um ledger de envios no modo REAL contiver dado de teste.

Evita o erro do Delphi: registros dry_run contados como envio, texto de fixture virando evidência real.
Aceita JSON (lista, ou objeto com lista em --list-key) ou JSONL.
Uso: check_ledger.py ledger.json [--mode-field modo] [--origin-field origem] [--status-field status]
Retorna 1 se achar violação, 2 se o ledger não puder ser lido.
"""
import argparse, json, sys
from pathlib import Path

REAL = {"real", "live", "producao", "produção", "prod"}
BAD = ("fixture", "dry", "simul", "mock", "teste", "test", "sample", "exemplo")


def load(path: Path, list_key: str):
    txt = path.read_text(encoding="utf-8")
    try:
        data = json.loads(txt)
    except json.JSONDecodeError:
        return [json.loads(l) for l in txt.splitlines() if l.strip()]
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for k in ([list_key] if list_key else []) + ["entries", "envios", "submissions", "records", "items"]:
            if isinstance(data.get(k), list):
                return data[k]
        if {"modo", "origem", "status"} & set(data):
            return [data]  # JSONL de uma linha só
    raise ValueError("formato de ledger não reconhecido")


def violations(entries, mode_f, origin_f, status_f):
    out = []
    for i, e in enumerate(entries):
        if not isinstance(e, dict):
            continue
        modo = str(e.get(mode_f, "")).lower()
        if modo not in REAL:
            # sem campo de modo: status com 'dry' ainda é suspeito se o registro for contado
            if mode_f in e or "dry" not in str(e.get(status_f, "")).lower():
                continue
        origem = str(e.get(origin_f, "")).lower()
        status = str(e.get(status_f, "")).lower()
        motivo = [v for v in BAD if v in origem or v in status]
        if motivo:
            out.append((i, motivo[0], origem or status))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ledger")
    ap.add_argument("--mode-field", default="modo")
    ap.add_argument("--origin-field", default="origem")
    ap.add_argument("--status-field", default="status")
    ap.add_argument("--list-key", default="")
    a = ap.parse_args(argv)
    try:
        entries = load(Path(a.ledger), a.list_key)
    except Exception as ex:
        print(f"erro ao ler ledger: {ex}", file=sys.stderr)
        return 2
    v = violations(entries, a.mode_field, a.origin_field, a.status_field)
    for i, motivo, valor in v:
        print(f"VIOLAÇÃO registro {i}: modo real com origem/status de teste ({motivo}): {valor}")
    print(f"{len(entries)} registros, {len(v)} violação(ões)")
    return 1 if v else 0


if __name__ == "__main__":
    sys.exit(main())
