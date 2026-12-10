#!/usr/bin/env python3
"""Mutation testing for the Lotbook realm (Brain/Tools/Mutacao.py only handles Python).

Each mutant changes one operator or removes one statement in lotbook.gno; the Gno
suite must fail. Mutants that do not compile are excluded from the score.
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


def run_suite(directory):
    env = dict(os.environ, PATH=f"{Path.home()}/.gno/bin:{os.environ['PATH']}",
               GNOROOT=os.environ.get("GNOROOT", f"{Path.home()}/.gno/src"), GOMAXPROCS="4")
    try:
        result = subprocess.run(["gno", "test", "."], cwd=directory, env=env, capture_output=True,
                                text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return "killed"
    output = result.stdout + result.stderr
    if result.returncode == 0:
        return "survived"
    return "invalid" if "gnoTypeCheckError" in output or "gnoPreprocessError" in output else "killed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minimum", type=float, default=80.0)
    args = parser.parse_args()
    source = (REALM / "lotbook.gno").read_text(encoding="utf-8")
    results = {"killed": 0, "survived": 0, "invalid": 0}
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
    score = 100.0 * results["killed"] / valid
    print(f"mutants {valid} valid, {results['killed']} killed, {results['survived']} survived, "
          f"{results['invalid']} invalid -> {score:.1f}%")
    sys.exit(0 if score >= args.minimum else 1)


if __name__ == "__main__":
    main()
