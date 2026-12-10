"""Valida mensagem de commit no padrão Conventional Commits (docs/protocolo/08).

Uso (hook commit-msg do pre-commit): check_commit_msg.py <arquivo-da-mensagem>
Só biblioteca padrão. Merge, revert automático do git e fixup!/squash! são isentos.
"""
from __future__ import annotations
import re
import sys
from pathlib import Path
TIPOS = ('feat', 'fix', 'docs', 'style', 'refactor', 'perf', 'test', 'build', 'ci', 'chore', 'revert')
HEADER = re.compile(f"^({'|'.join(TIPOS)})(\\([a-z0-9][a-z0-9._/-]*\\))?(!)?: (\\S.*)$")
MAX = 72
ISENTOS = ('Merge ', 'Revert "', 'fixup! ', 'squash! ', 'amend! ')

def validate(msg: str) -> list[str]:
    lines = [ln for ln in msg.splitlines() if not ln.startswith('#')]
    while lines and (not lines[-1].strip()):
        lines.pop()
    if not lines or not lines[0].strip():
        return ['mensagem vazia']
    head = lines[0]
    if head.startswith(ISENTOS):
        return []
    erros = []
    if len(head) > MAX:
        erros.append(f'primeira linha com {len(head)} caracteres (máximo {MAX})')
    m = HEADER.match(head)
    if not m:
        erros.append(f"formato inválido; use `tipo(escopo)?: descrição` com tipo em {', '.join(TIPOS)}")
    elif head.endswith('.'):
        erros.append('descrição não termina com ponto')
    if len(lines) > 1 and lines[1].strip():
        erros.append('a segunda linha deve ser em branco (corpo separado do título)')
    return erros

def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print('uso: check_commit_msg.py <arquivo>', file=sys.stderr)
        return 2
    erros = validate(Path(argv[0]).read_text(encoding='utf-8'))
    for e in erros:
        print(f'commit-msg: {e}', file=sys.stderr)
    if erros:
        print('Veja docs/protocolo/08_Commits_E_Documentacao.md', file=sys.stderr)
    return 1 if erros else 0
if __name__ == '__main__':
    sys.exit(main())