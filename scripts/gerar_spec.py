#!/usr/bin/env python3
"""Compatibilidade com a antiga verificação do SPEC, agora modular e somente leitura."""

from __future__ import annotations

import argparse
from pathlib import Path

from verificar_documentacao import main as verify


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Executa a verificação documental")
    mode.add_argument("--write", action="store_true", help="Opção retirada após a modularização")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    if args.write:
        parser.error("O SPEC é um mapa editado em Markdown. Use verificar_documentacao.py.")
    return verify(["--root", str(args.root)])


if __name__ == "__main__":
    raise SystemExit(main())
