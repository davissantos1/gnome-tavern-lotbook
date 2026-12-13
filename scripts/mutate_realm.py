#!/usr/bin/env python3
"""Mutation testing for the Lotbook realm (Brain/Tools/Mutacao.py only handles Python).

Each mutant changes one selected operator, removes one selected statement, or
increments one integer constant in lotbook.gno. This is not an exhaustive mutation
model. Mutants that do not compile are excluded; timeouts are inconclusive and
fail the run rather than counting as killed.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REALM = ROOT / "realms" / "lotbook"
OPERATORS = {">=": ">", "<=": "<", "==": "!=", "!=": "==", "&&": "||", "||": "&&",
             " > ": " >= ", " < ": " <= ", " + ": " - ", " - ": " + ", "++": "--"}
STATEMENTS = re.compile(
    r"^\s*(panic\(|addPending\(|bk\.SendCoins\(|delete\(|validateLotText\(|requireUser\(|"
    r"(lot|entry|pending|lots|sealedBids|bidHistory)(\.\w+|\[[^\]]*\])+\s*(=|\+=|-=)[^=])")
LITERALS = re.compile(r'"(\\.|[^"\\])*"|`[^`]*`|\'(\\.|[^\'\\])*\'|//.*')


def mutants(source):
    """Yield (line number, description, mutated source)."""
    lines = source.split("\n")
    for index, line in enumerate(lines):
        masked = LITERALS.sub(lambda match: "_" * len(match.group(0)), line)

        def changed(new_line):
            return "\n".join(lines[:index] + [new_line] + lines[index + 1:])

        for old, new in OPERATORS.items():
            for match in re.finditer(re.escape(old), masked):
                yield index + 1, f"{old.strip()} -> {new.strip()}", changed(
                    line[:match.start()] + new + line[match.end():])
        if STATEMENTS.match(masked) and masked.count("(") == masked.count(")") and not masked.rstrip().endswith("{"):
            yield index + 1, f"remove: {line.strip()}", changed("")
        constant = re.match(r"^(const \w+(?: \w+)? = )(\d+)$", line)
        if constant:
            yield index + 1, f"constant: {line}", changed(f"{constant.group(1)}{int(constant.group(2)) + 1}")


def mutation_environment(base_env=None):
    """Use the configured pinned Gno installation when one is provided."""
    env = dict(os.environ if base_env is None else base_env)
    tool_root = Path(env.get("GNO_INSTALL_ROOT") or (Path.home() / ".gno"))
    env["PATH"] = f"{tool_root / 'bin'}:{env['PATH']}"
    env.setdefault("GNOROOT", str(tool_root / "src"))
    env["GOMAXPROCS"] = "4"
    return env


def run_suite(directory):
    env = mutation_environment()
    try:
        result = subprocess.run(["gno", "test", "."], cwd=directory, env=env, capture_output=True,
                                text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return "timeout"
    output = result.stdout + result.stderr
    if result.returncode == 0:
        return "survived"
    if "gnoTypeCheckError" in output or "gnoPreprocessError" in output:
        return "invalid"
    if "FAIL" in output or "failed:" in output:
        return "killed"
    return "error"


def mutation_score(killed, survived):
    """Return the kill percentage, or zero when no valid mutants were measured."""
    valid = killed + survived
    return 100.0 * killed / valid if valid else 0.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minimum", type=float, default=80.0)
    args = parser.parse_args()
    source = (REALM / "lotbook.gno").read_text(encoding="utf-8")
    results = {"killed": 0, "survived": 0, "invalid": 0, "timeout": 0, "error": 0}
    with tempfile.TemporaryDirectory(prefix="lotbook-mutants-") as temporary:
        directory = Path(temporary)
        shutil.copytree(REALM, directory, dirs_exist_ok=True)
        if run_suite(directory) != "survived":
            sys.exit("the unmodified suite does not pass; aborting")
        for number, description, mutated in mutants(source):
            (directory / "lotbook.gno").write_text(mutated, encoding="utf-8")
            outcome = run_suite(directory)
            results[outcome] += 1
            if outcome == "survived":
                print(f"SURVIVED lotbook.gno:{number}  {description}", flush=True)
    valid = results["killed"] + results["survived"]
    score = mutation_score(results["killed"], results["survived"])
    print(f"mutants {valid} valid, {results['killed']} killed, {results['survived']} survived, "
          f"{results['invalid']} invalid, {results['timeout']} timed out, {results['error']} errors -> {score:.1f}%")
    passed = valid > 0 and score >= args.minimum and results["timeout"] == 0 and results["error"] == 0
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
