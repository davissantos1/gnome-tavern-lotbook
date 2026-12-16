#!/usr/bin/env python3
"""Gate de qualidade por nível (N0-N3). Só biblioteca padrão.

Lê o nível em QUALIDADE.md (linha `nivel: N2`) e roda as verificações
determinísticas que o protocolo exige. Reprova com código 1 se algo obrigatório
falhar. Nunca chama modelo de IA.

Modos:
  --staged   rápido, para o pre-commit: segredos no staged e regra TDD
  --push     para o pre-push: regra TDD em todos os commits ainda não enviados
  --full     (padrão) tudo, sem executar make
  --run      além de --full, executa make test/lint/security (e mutation em N3)
  --report   nunca reprova (código 0); usado para auditar projetos antigos
  --json     saída em JSON
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from dataclasses import dataclass, asdict
from datetime import date, datetime
from pathlib import Path

LEVELS = ("N0", "N1", "N2", "N3")
SRC_HINTS = ("src/", "app/", "lib/", "backend/", "server/", "frontend/src/", "cmd/", "pkg/", "realms/")
TEST_HINTS = ("tests/", "test/", "__tests__/", "spec/", "e2e/")
TEST_SUFFIX = ("_test.py", "_test.go", "_test.gno", ".test.ts", ".test.tsx", ".test.js", ".spec.ts", ".spec.js", "Test.java")
CLAIM_RE = re.compile(r"\b(passou|passed|validad[oa]|aprovad[oa]|100\s?%|pronto|conclu[ií]d[oa])\b", re.I)
EVIDENCE_RE = re.compile(r"`[^`]+`|\[(SIMULADO|N[ÃA]O MEDIDO)\]|evid[êe]ncia:", re.I)
PLACEHOLDER_RE = re.compile(r"<preencher>|\bTODO\b|\bTBD\b", re.I)
MUTATION_TIMEOUT = 3600
RELEASE_FINDING_ALLOWLIST = {
    ("2026-11-24_pre-envio-24-11_agy.md", "REV-08"): "eeb4e4e3525b488ff335f101ea06f7a2e1584b637919de00e0c4702967730c7e",
}


@dataclass
class Result:
    id: str
    nome: str
    status: str  # PASS FAIL WARN SKIP
    detalhe: str = ""


def sh(args, cwd, timeout=900, env=None):
    try:
        child_env = dict(os.environ if env is None else env)
        if env is None:
            child_env.pop("GH_TOKEN", None)
            child_env.pop("GITHUB_TOKEN", None)
        p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=child_env)
        return p.returncode, (p.stdout + p.stderr).strip()
    except FileNotFoundError:
        return 127, f"{args[0]}: não encontrado"
    except subprocess.TimeoutExpired:
        return 124, "tempo esgotado"


def level_of(root: Path) -> str | None:
    f = root / "QUALIDADE.md"
    if not f.exists():
        return None
    m = re.search(r"^nivel:\s*(N[0-3])\b", f.read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else None


def at_least(level: str, minimo: str) -> bool:
    return LEVELS.index(level) >= LEVELS.index(minimo)


def is_test(path: str) -> bool:
    return path.startswith(TEST_HINTS) or "/tests/" in path or path.endswith(TEST_SUFFIX)


def is_src(path: str) -> bool:
    if is_test(path):
        return False
    return path.startswith(SRC_HINTS) and not path.endswith((".md", ".txt", ".json", ".yml", ".yaml", ".toml"))


def tdd_rule(files: list[str], level: str, label: str) -> Result:
    src = [f for f in files if is_src(f)]
    tests = [f for f in files if is_test(f)]
    if not src:
        return Result("TDD", f"TDD ({label})", "PASS", "sem mudança em código de produção")
    if tests:
        return Result("TDD", f"TDD ({label})", "PASS", f"{len(src)} arquivo(s) de código com {len(tests)} de teste")
    if os.environ.get("NO_TEST_REASON"):
        return Result("TDD", f"TDD ({label})", "WARN", "exceção declarada: " + os.environ["NO_TEST_REASON"])
    status = "FAIL" if at_least(level, "N2") else "WARN"
    return Result("TDD", f"TDD ({label})", status, f"código mudou sem teste: {', '.join(src[:3])}")


def check_files(root: Path, level: str) -> list[Result]:
    need = {
        "N0": ["QUALIDADE.md", "AGENTS.md", "SECURITY.md", ".gitignore", ".ai-memory.toml"],
        "N1": [".github/workflows/ci.yml", "Makefile", ".pre-commit-config.yaml"],
        "N2": ["docs/threat-model.md", "docs/risk-register.md", ".github/workflows/security.yml"],
        "N3": ["docs/STATUS.md", "docs/protocolo/04_Revisao_Cruzada.md"],
    }
    out = []
    sub = is_subproject(root)
    # em subprojeto de monorepo, CI/hooks/Makefile ficam no repositório raiz
    raiz_only = {".github/workflows/ci.yml", ".github/workflows/security.yml", ".pre-commit-config.yaml"}
    for lv in LEVELS:
        if not at_least(level, lv):
            continue
        for f in need[lv]:
            ok = (root / f).exists()
            if not ok and sub and f in raiz_only:
                out.append(Result(f"ARQ-{f}", f"arquivo {f}", "WARN", "subprojeto: coberto pelo repositório raiz?"))
                continue
            out.append(Result(f"ARQ-{f}", f"arquivo {f}", "PASS" if ok else "FAIL", "" if ok else f"exigido em {lv}"))
    if at_least(level, "N3"):
        adr = [f for f in (root / "docs" / "adr").glob("*.md") if f.name.lower() not in ("template.md", "readme.md") and not f.name.startswith("0001-record")] if (root / "docs" / "adr").exists() else []
        out.append(Result("ARQ-adr", "ADRs registrados", "PASS" if len(adr) >= 2 else "FAIL", f"{len(adr)} ADR(s); N3 exige decisões registradas"))
    return out


def toplevel(root: Path) -> Path | None:
    code, out = sh(["git", "rev-parse", "--show-toplevel"], root)
    return Path(out).resolve() if code == 0 and out else None


def is_subproject(root: Path) -> bool:
    top = toplevel(root)
    return top is not None and top != root.resolve()


def check_git(root: Path) -> list[Result]:
    out = []
    code, _ = sh(["git", "rev-parse", "--git-dir"], root)
    if code != 0:
        return [Result("GIT", "repositório git", "FAIL", "não é repositório git")]
    out.append(Result("GIT", "repositório git", "PASS"))
    code, url = sh(["git", "remote", "get-url", "origin"], root)
    ok = code == 0 and "github.com" in url
    if ok:
        out.append(Result("GH", "remoto no GitHub", "PASS", url))
    elif is_subproject(root):
        out.append(Result("GH", "remoto no GitHub", "WARN", "subprojeto de monorepo sem remoto (política atual do Work); decidir se ganha repo próprio"))
    else:
        out.append(Result("GH", "remoto no GitHub", "FAIL", "sem remoto origin no GitHub"))
    code, tracked = sh(["git", "ls-files", ".env", ".env.ci", "*.pem", "*.key"], root)
    bad = [t for t in tracked.splitlines() if t and not t.endswith(".example")]
    out.append(Result("ENV", "segredos fora do git", "PASS" if not bad else "FAIL", ", ".join(bad)))
    return out


def check_secrets(root: Path, level: str, staged: bool) -> Result:
    if not shutil.which("gitleaks"):
        return Result("SEG-gitleaks", "gitleaks", "FAIL" if at_least(level, "N2") else "WARN", "gitleaks não instalado")
    if staged:
        cmd = ["gitleaks", "protect", "--staged", "--no-banner"]
    elif is_subproject(root):
        # subprojeto: varre só a pasta (a varredura do histórico do monorepo inteiro é do repositório raiz)
        cmd = ["gitleaks", "detect", "--no-git", "--source", ".", "--no-banner", "--redact"]
    else:
        cmd = ["gitleaks", "detect", "--no-banner", "--redact"]
    tmp_cfg = None
    if (root / ".gitleaks.toml").exists():
        cmd += ["--config", ".gitleaks.toml"]
    elif is_subproject(root) and not staged:
        import tempfile
        tmp_cfg = tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False)
        tmp_cfg.write('[extend]\nuseDefault = true\n[allowlist]\npaths = [\'\'\'(^|/)(data|dados|datasets|models|artifacts|outputs?|\\.venv|venv|node_modules|\\.cache|\\.tmp|__pycache__)/\'\'\', \'\'\'(^|/)\\.env(\\..+)?$\'\'\']\n')
        tmp_cfg.close()
        cmd += ["--config", tmp_cfg.name]
    code, out = sh(cmd, root)
    if tmp_cfg:
        os.unlink(tmp_cfg.name)
    return Result("SEG-gitleaks", "varredura de segredos" + (" (staged)" if staged else " (pasta)" if is_subproject(root) else " (histórico)"),
                  "PASS" if code == 0 else "FAIL", "" if code == 0 else out[-300:])


def check_placeholders(root: Path, level: str) -> list[Result]:
    out = []
    docs = ["docs/threat-model.md", "docs/risk-register.md"] if at_least(level, "N2") else []
    for d in docs:
        f = root / d
        if f.exists():
            txt = f.read_text(encoding="utf-8")
            miss = bool(PLACEHOLDER_RE.search(txt))
            out.append(Result(f"PH-{d}", f"{d} preenchido", "FAIL" if miss else "PASS", "ainda tem <preencher>/TODO" if miss else ""))
    rr = root / "docs" / "risk-register.md"
    if rr.exists() and at_least(level, "N2"):
        m = re.search(r"[Úú]ltima revis[aã]o:\s*(\d{4}-\d{2}-\d{2})", rr.read_text(encoding="utf-8"))
        limite = 90 if level == "N3" else 180
        if not m:
            out.append(Result("RISCO-data", "revisão de riscos datada", "FAIL", "falta 'Última revisão: AAAA-MM-DD'"))
        else:
            dias = (date.today() - datetime.strptime(m.group(1), "%Y-%m-%d").date()).days
            out.append(Result("RISCO-data", "revisão de riscos em dia", "PASS" if dias <= limite else "FAIL", f"{dias} dias (limite {limite})"))
    return out


def check_reviews(root: Path, defer_release_gates: bool = False) -> Result:
    d = root / "docs" / "reviews"
    files = [f for f in d.glob("*.md") if f.name.upper() != "TEMPLATE.MD"] if d.exists() else []
    if not files:
        return Result("REV", "revisão cruzada arquivada", "FAIL", "nenhuma revisão em docs/reviews/")
    problemas = []
    adiados_release = []
    for f in files:
        t = f.read_text(encoding="utf-8")
        b = re.search(r"^construtor:\s*(\S+)", t, re.M | re.I)
        r = re.search(r"^revisor:\s*(\S+)", t, re.M | re.I)
        if not b or not r:
            problemas.append(f"{f.name}: faltam construtor/revisor")
        elif b.group(1).lower() == r.group(1).lower():
            problemas.append(f"{f.name}: revisor igual ao construtor")
        # Keep preamble text and every heading-delimited finding; do not silently
        # discard findings before the first heading.
        headings = list(re.finditer(r"^#{3,6}\s+(.*)$", t, re.M))
        blocos: list[tuple[str | None, str]] = []
        if not headings:
            blocos.append((None, t))
        else:
            if headings[0].start() > 0:
                blocos.append((None, t[:headings[0].start()]))
            for index, heading in enumerate(headings):
                end = headings[index + 1].start() if index + 1 < len(headings) else len(t)
                finding_id = re.match(r"\[([A-Z]+-\d+)\]", heading.group(1))
                blocos.append((finding_id.group(1) if finding_id else None, t[heading.start():end]))
        finding_counts: dict[str, int] = {}
        for finding_id, _ in blocos:
            if finding_id:
                finding_counts[finding_id] = finding_counts.get(finding_id, 0) + 1

        # Per finding block: only the exact, unique, pre-reviewed release blocker
        # may be deferred by CI.
        for finding_id, bloco in blocos:
            critical_open = _has_critical_open_labels(bloco)
            explicitly_release_gated = re.search(r"^Gate:\s*release\s*$", bloco, re.M | re.I)
            exact_allowlisted_finding = (
                finding_id is not None
                and finding_counts.get(finding_id) == 1
                and RELEASE_FINDING_ALLOWLIST.get((f.name, finding_id))
                == hashlib.sha256(bloco.encode("utf-8")).hexdigest()
            )
            if critical_open:
                if defer_release_gates and explicitly_release_gated and exact_allowlisted_finding:
                    adiados_release.append(f.name)
                else:
                    finding_label = f" [{finding_id}]" if finding_id else ""
                    problemas.append(f"{f.name}{finding_label}: critical/high finding OPEN")
    detail = "; ".join(problemas)
    if adiados_release and not problemas:
        detail = "adiados para o gate de release: " + ", ".join(sorted(set(adiados_release)))
    return Result("REV", "revisão cruzada válida", "FAIL" if problemas else "PASS", detail)


def _has_critical_open_labels(block: str) -> bool:
    severity = re.compile(r"(?:Severidade|Severity)\s*[:：]\s*(?:Cr[ií]tic\w*|Alt[oa]\w*|Critical|High)\b", re.I)
    status = re.compile(r"Status\s*[:：]\s*(?:ABERTO|OPEN)\b", re.I)
    has_severity = False
    has_status = False
    fence_marker = None
    for raw_line in block.splitlines():
        line = unicodedata.normalize(
            "NFKC", "".join(char for char in raw_line if unicodedata.category(char) != "Cf")
        ).strip()
        fence = re.match(r"^(`{3,}|~{3,})", line)
        if fence:
            marker = fence.group(1)
            if fence_marker is None:
                fence_marker = marker[0]
            elif marker[0] == fence_marker and re.fullmatch(re.escape(marker[0]) + r"{3,}\s*", line):
                fence_marker = None
            continue
        if fence_marker is not None:
            continue
        # Normalize Markdown label decoration and common list/quote/table prefixes.
        line = line.replace("**", "").replace("__", "").replace("`", "")
        line = line.replace("*", "").replace("_", "").replace("：", ":").strip()
        prefix = re.compile(
            r"^(?:[-+•‣⁃‐‑‒–—○◦▪▫□■◆◇▶·»›→]\s+|\d+[.)]\s+|[A-Za-z][.)]\s+|"
            r"\([A-Za-z0-9]+\)\s+|\[[A-Za-z0-9]+\]\s+)"
        )
        while True:
            previous = line
            line = line.lstrip()
            line = re.sub(r"^(?:\s*>\s*|\s*\|\s*)+", "", line)
            line = re.sub(r"^#{1,}\s*", "", line)
            if match := prefix.match(line):
                line = line[match.end():]
            else:
                while line and unicodedata.category(line[0])[0] in "PSM":
                    line = line[1:]
            if line == previous:
                break
        label_line = re.match(r"^(?:Severidade|Severity|Status)\s*:", line, re.I)
        if label_line:
            has_severity = has_severity or bool(severity.search(line))
            has_status = has_status or bool(status.search(line))
        if has_severity and has_status:
            return True
    if fence_marker is not None:
        return True
    # Also recognize both fields on one label-only line, without treating prose examples as findings.
    return has_severity and has_status


def check_status_evidence(root: Path) -> Result:
    f = root / "docs" / "STATUS.md"
    if not f.exists():
        return Result("EVID", "STATUS com evidência", "SKIP")
    ruins = []
    for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if line.lstrip().startswith(("#", "|--", ">")):
            continue
        if CLAIM_RE.search(line) and not EVIDENCE_RE.search(line):
            ruins.append(i)
    return Result("EVID", "STATUS: afirmação com evidência", "PASS" if not ruins else "FAIL",
                  "" if not ruins else f"linhas sem comando/evidência: {ruins[:8]}")


def tipo_of(root: Path) -> str:
    f = root / "QUALIDADE.md"
    m = re.search(r"^tipo:\s*(\w+)", f.read_text(encoding="utf-8"), re.M) if f.exists() else None
    return m.group(1).lower() if m else ""


def check_competicao(root: Path) -> list[Result]:
    """tipo: competicao exige réplica do juiz recente e ledger sem dado de teste no modo real."""
    out = []
    spec, rep = root / "docs" / "juiz.json", root / "docs" / "juiz_replica.json"
    if not spec.exists():
        out.append(Result("JUIZ", "réplica do juiz definida", "FAIL", "docs/juiz.json ausente: métrica local é hipótese"))
    elif not rep.exists():
        out.append(Result("JUIZ", "réplica do juiz executada", "FAIL", "rode Brain/Tools/Replica_Juiz.py"))
    else:
        r = json.loads(rep.read_text(encoding="utf-8"))
        idade = (time.time() - rep.stat().st_mtime) / 86400
        ok = r.get("ok") is True and idade <= 30
        out.append(Result("JUIZ", "réplica do juiz reproduz o oficial", "PASS" if ok else "FAIL", f"ok={r.get('ok')}, {idade:.0f} dias"))
    declared = re.findall(r"^ledger_real:\s*(\S+)", (root / "QUALIDADE.md").read_text(encoding="utf-8"), re.M)
    reais = [root / d for d in declared]
    if not declared:
        reais = [f for f in sorted(root.glob("**/*ledger*.json*"))
                 if re.search(r"live|real|prod", f.name, re.I) and not any(x in f.parts for x in (".venv", "node_modules", ".git"))]
    if not reais:
        out.append(Result("LEDGER", "ledger real sem dado de teste", "PASS", "nenhum ledger real ainda (declare `ledger_real: caminho` em QUALIDADE.md)"))
    for led in reais:
        if not led.exists():
            out.append(Result("LEDGER", f"ledger real {led.relative_to(root)}", "PASS", "ainda não existe"))
            continue
        code, txt = sh([sys.executable, str(Path(__file__).with_name("check_ledger.py")), str(led)], root)
        out.append(Result("LEDGER", f"ledger real {led.relative_to(root)} sem dado de teste", "PASS" if code == 0 else "FAIL", "" if code == 0 else txt[-200:]))
    return out


def check_retro(root: Path, level: str) -> Result:
    d = root / "docs" / "retro"
    files = sorted(f for f in d.glob("*.md") if f.name.upper() != "TEMPLATE.MD") if d.exists() else []
    if not files:
        return Result("RETRO", "retrospectiva", "WARN", "nenhuma retro em docs/retro/")
    idade = (time.time() - files[-1].stat().st_mtime) / 86400
    limite = 35 if level == "N3" else 70
    return Result("RETRO", "retrospectiva recente", "PASS" if idade <= limite else "WARN", f"última há {idade:.0f} dias")


def check_tests_exist(root: Path) -> Result:
    for d in ("tests", "test", "__tests__", "spec"):
        p = root / d
        if p.exists() and any(f.is_file() and f.name.lower() not in ("readme.md", ".gitkeep") for f in p.rglob("*")):
            return Result("TESTES", "existem testes", "PASS", d)
    for pat in ("test_*.py", "*_test.py", "*.test.ts", "*.test.js", "*.spec.ts", "*_test.go", "*_test.gno"):
        for f in root.rglob(pat):
            if not any(x in f.parts for x in (".venv", "venv", "node_modules", ".git", "site-packages")):
                return Result("TESTES", "existem testes", "PASS", str(f.relative_to(root)))
    return Result("TESTES", "existem testes", "FAIL", "nenhum teste encontrado")


def run_make(root: Path, level: str) -> list[Result]:
    targets = ["test", "lint"]
    if at_least(level, "N2"):
        targets.append("security")
    if at_least(level, "N3"):
        targets.append("mutation")
    out = []
    for t in targets:
        code, txt = sh(["make", "-n", t], root)
        if code != 0:
            out.append(Result(f"MAKE-{t}", f"make {t}", "FAIL", "alvo inexistente"))
            continue
        timeout = MUTATION_TIMEOUT if t == "mutation" else 900
        code, txt = sh(["make", t], root, timeout=timeout)
        out.append(Result(f"MAKE-{t}", f"make {t}", "PASS" if code == 0 else "FAIL", "" if code == 0 else txt[-300:]))
    return out


def check_remote_ci(root: Path, workflow_self: bool = False, required: bool = True) -> Result:
    """Require green remote CI, or validate the explicitly selected current Actions run."""
    script = root / "scripts" / "ci_status.py"
    if not script.exists():
        status = "FAIL" if required else "WARN"
        return Result("CI-remoto", "CI remoto verde", status, "scripts/ci_status.py missing")
    args = [sys.executable, str(script)]
    actions = os.environ.get("GITHUB_ACTIONS") == "true"
    event = os.environ.get("GITHUB_EVENT_NAME", "")
    ref = os.environ.get("GITHUB_REF", "")
    if workflow_self:
        required_context = ("GITHUB_RUN_ID", "GITHUB_REPOSITORY", "GITHUB_SHA")
        if not actions or event not in {"push", "pull_request"} or any(not os.environ.get(k) for k in required_context):
            return Result("CI-remoto", "CI remoto verde", "FAIL", "workflow_self requires a valid GitHub Actions run context")
        expected_sha = os.environ["GITHUB_SHA"].lower()
        if not re.fullmatch(r"[0-9a-f]{40}", expected_sha):
            return Result("CI-remoto", "CI remoto verde", "FAIL", "GitHub Actions supplied an invalid GITHUB_SHA")
        code, sha = sh(["git", "rev-parse", "HEAD"], root)
        if code != 0 or not re.fullmatch(r"[0-9a-f]{40}", sha) or sha.lower() != expected_sha:
            return Result("CI-remoto", "CI remoto verde", "FAIL", "checked-out HEAD does not match GITHUB_SHA")
        if event == "pull_request":
            return Result("CI-remoto", "CI remoto verde", "PASS", "current pull_request Actions run; ship waits for its result")
        if ref == "refs/heads/main":
            args += ["--sha", sha, "--branch", f"ci/{sha[:12]}"]
        else:
            branch_match = re.fullmatch(r"refs/heads/ci/([0-9a-f]{12})", ref)
            if not branch_match or branch_match.group(1) != sha[:12]:
                return Result("CI-remoto", "CI remoto verde", "FAIL", "push must target the ci/<exact-sha-prefix> branch")
            return Result("CI-remoto", "CI remoto verde", "PASS", "current ci/<sha> Actions run; ship waits for its result")
    elif actions and event == "push" and ref == "refs/heads/main":
        code, sha = sh(["git", "rev-parse", "HEAD"], root)
        if code != 0 or not re.fullmatch(r"[0-9a-f]{40}", sha):
            return Result("CI-remoto", "CI remoto verde", "FAIL", "cannot determine exact main-push commit SHA")
        args += ["--sha", sha, "--branch", f"ci/{sha[:12]}"]
    else:
        args += ["--branch", "main"]
    code, out = sh(args, root, timeout=120, env=dict(os.environ))
    if code == 0:
        return Result("CI-remoto", "CI remoto verde", "PASS", out)
    status = "FAIL" if required else "WARN"
    return Result("CI-remoto", "CI remoto verde", status, out or f"ci_status exit {code}: result is not green")


def git_files(root: Path, args: list[str]) -> list[str]:
    code, out = sh(["git"] + args, root)
    return [l for l in out.splitlines() if l] if code == 0 else []


def collect(root: Path, mode: str, run: bool) -> tuple[str | None, list[Result]]:
    level = level_of(root)
    if level is None:
        return None, [Result("NIVEL", "nível declarado", "FAIL", "QUALIDADE.md ausente ou sem 'nivel: N0..N3'")]
    res: list[Result] = [Result("NIVEL", "nível declarado", "PASS", level)]
    if mode == "staged":
        res.append(check_secrets(root, level, staged=True))
        res.append(tdd_rule(git_files(root, ["diff", "--cached", "--name-only"]), level, "commit"))
        return level, res
    if mode == "push":
        up = "@{u}..HEAD"
        code, _ = sh(["git", "rev-parse", "@{u}"], root)
        files = git_files(root, ["diff", "--name-only", up]) if code == 0 else git_files(root, ["diff", "--name-only", "HEAD~20", "HEAD"])
        res.append(tdd_rule(files, level, "push"))
        res.append(check_secrets(root, level, staged=False))
        return level, res
    ci_mode = mode == "ci"
    res += check_git(root)
    if (root / ".git").exists() and not is_subproject(root):
        res.append(check_remote_ci(root, workflow_self=ci_mode, required=at_least(level, "N1")))
    res += check_files(root, level)
    res.append(check_secrets(root, level, staged=False))
    if at_least(level, "N1"):
        res.append(check_tests_exist(root))
    res += check_placeholders(root, level)
    if at_least(level, "N2"):
        res.append(check_retro(root, level))
    if at_least(level, "N3"):
        res.append(check_reviews(root, defer_release_gates=ci_mode))
        res.append(check_status_evidence(root))
    if tipo_of(root) == "competicao":
        res += check_competicao(root)
    if run or ci_mode:
        res += run_make(root, level)
    return level, res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--staged", action="store_true")
    g.add_argument("--push", action="store_true")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--ci", action="store_true", help="CI gate: run all local checks and defer only findings tagged Gate: release")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--root", default=".")
    a = ap.parse_args(argv)
    if a.ci and (a.staged or a.push or a.report):
        ap.error("--ci cannot be combined with --staged, --push, or --report")
    root = Path(a.root).resolve()
    mode = "staged" if a.staged else "push" if a.push else "ci" if a.ci else "full"
    level, res = collect(root, mode, a.run or a.ci)
    fails = [r for r in res if r.status == "FAIL"]
    if a.json:
        print(json.dumps({"projeto": root.name, "nivel": level, "falhas": len(fails), "resultados": [asdict(r) for r in res]}, ensure_ascii=False, indent=1))
    else:
        print(f"== Gate {root.name} ({level or '?'}) modo={mode} ==")
        for r in res:
            print(f"{r.status:5} {r.nome}" + (f"  -> {r.detalhe}" if r.detalhe else ""))
        print(f"{len(fails)} falha(s), {sum(r.status == 'WARN' for r in res)} aviso(s)")
    return 0 if a.report or not fails else 1


if __name__ == "__main__":
    sys.exit(main())
