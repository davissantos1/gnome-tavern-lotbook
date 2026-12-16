#!/usr/bin/env python3
"""Preflight de publicacao do repositorio (somente leitura, sem rede).

Confere os requisitos materiais para tornar o repositorio publico sem expor
segredos: licenca OSI na raiz, README presente, nenhum arquivo de segredo
versionado, historico de remotos sem credencial embutida e arvore limpa.
Reprova com codigo 1 se qualquer item falhar. Nunca chama modelo de IA.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

SENSITIVE_PATH_RE = re.compile(
    r"(^|/)(secrets/|\.env(\.|$)|keypass$)|\.(key|mnemonic|seed)$", re.I
)
REMOTE_CREDENTIAL_RE = re.compile(r"://[^/\s:@]+:[^/\s@]+@")
PRIVATE_KEY_RE = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
SECRET_ASSIGN_RE = re.compile(
    r"(?i)\b(?:secret|password|passwd|api[_-]?key)\b\s*[:=]\s*[\"']([A-Za-z0-9+/=_-]{24,})[\"']"
)
LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt")


def _git(repo: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git {' '.join(args)} falhou")
    return proc.stdout


def tracked_files(repo: Path) -> list[str]:
    out = _git(repo, "ls-files", "-z")
    return [p for p in out.split("\0") if p]


def license_problem(repo: Path) -> str | None:
    for name in LICENSE_NAMES:
        path = repo / name
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace").strip()
            if len(text) >= 200:
                return None
            return f"{name} curto demais ({len(text)} chars)"
    return "sem arquivo LICENSE na raiz"


def readme_problem(repo: Path) -> str | None:
    path = repo / "README.md"
    if not path.is_file() or path.stat().st_size == 0:
        return "sem README.md"
    return None


def sensitive_path_problem(files: list[str]) -> str | None:
    bad = [p for p in files if SENSITIVE_PATH_RE.search(p)]
    return f"arquivos sensiveis versionados: {', '.join(bad[:3])}" if bad else None


def credential_remote_problem(repo: Path) -> str | None:
    out = _git(repo, "remote", "-v")
    if REMOTE_CREDENTIAL_RE.search(out):
        return "URL de remoto contem credencial embutida"
    return None


def clean_worktree_problem(repo: Path) -> str | None:
    out = _git(repo, "status", "--porcelain")
    return "arvore de trabalho suja" if out.strip() else None


def secret_content_problem(repo: Path, files: list[str]) -> str | None:
    for rel in files:
        path = repo / rel
        if not path.is_file() or path.stat().st_size > 200_000:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if PRIVATE_KEY_RE.search(text):
            return f"bloco de chave privada em {rel}"
        if SECRET_ASSIGN_RE.search(text):
            return f"atribuicao de segredo em {rel}"
    return None


def run_checks(repo: Path) -> list[tuple[str, str | None]]:
    files = tracked_files(repo)
    return [
        ("licenca OSI", license_problem(repo)),
        ("README", readme_problem(repo)),
        ("sem arquivos sensiveis versionados", sensitive_path_problem(files)),
        ("remoto sem credencial", credential_remote_problem(repo)),
        ("sem segredo no conteudo versionado", secret_content_problem(repo, files)),
        ("arvore limpa", clean_worktree_problem(repo)),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    args = parser.parse_args(argv)
    repo = Path(args.root).resolve()
    failures = 0
    for name, problem in run_checks(repo):
        if problem is None:
            print(f"PASS  {name}")
        else:
            failures += 1
            print(f"FAIL  {name}  -> {problem}")
    print(f"{failures} falha(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
