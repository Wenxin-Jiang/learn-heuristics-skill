#!/usr/bin/env python3
"""Compare reviewed, standalone Python policies. The coding agent writes the policies."""

import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import runpy
from statistics import fmean
import subprocess
import sys
import tempfile


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(file, data):
    with file.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")


def read(file):
    return json.loads(file.read_text(encoding="utf-8"))


def contract(root):
    return {name: digest((root / name).read_bytes()) for name in ("task.py", "baseline.py")}


def load(root, split):
    task = runpy.run_path(str(root / "task.py"))
    direction = {"max": 1, "min": -1}[task["GOAL"]]
    cases = list(task["cases"](split))
    if not cases:
        raise ValueError(f"empty {split} split")
    ids = [key for key, _, _ in cases]
    if any(not isinstance(k, str) or not k for k in ids) or len(set(ids)) != len(ids):
        raise ValueError("case IDs must be nonempty, unique strings")
    fingerprints = [digest(encode(x).encode()) for _, x, _ in cases]
    return task["score"], direction, cases, {"ids": ids, "inputs": fingerprints}


def predict(policy, inputs, timeout):
    # Filter the data passed to the policy. A subprocess is NOT a security sandbox.
    with tempfile.TemporaryDirectory() as work:
        p = subprocess.run(
            [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "_worker",
             str(policy.resolve())],
            cwd=work, input=encode(inputs), text=True, capture_output=True, timeout=timeout,
        )
    if p.returncode:
        raise ValueError(p.stderr.strip().splitlines()[-1][:200] if p.stderr.strip()
                         else f"policy exited with status {p.returncode}")
    outputs = json.loads(p.stdout)
    if not isinstance(outputs, list) or len(outputs) != len(inputs):
        raise ValueError("expected exactly one output per input")
    encode(outputs)  # reject non-finite JSON
    return outputs


def evaluate(path, cases, score, timeout):
    outputs = predict(path, [x for _, x, _ in cases], timeout)
    scores = []
    for (key, x, truth), y in zip(cases, outputs):
        try:
            value = score(*copy.deepcopy((x, y, truth)))
            if type(value) not in (int, float) or not math.isfinite(value):
                raise ValueError("score must be a finite number")
        except Exception as exc:
            raise ValueError(f"case {key}: {exc}") from exc
        scores.append(value)
    return scores, outputs


def paired(scores, before, direction):
    gains = [direction * (v - u) for v, u in zip(scores, before)]
    return dict(mean=fmean(scores), gain=fmean(gains),
                wins=sum(g > 0 for g in gains), losses=sum(g < 0 for g in gains),
                ties=gains.count(0))


def verify(root, run):
    record = read(run / "round.json")
    if contract(root) != record["contract"]:
        raise ValueError("task or baseline changed since selection")
    if digest((run / "policy.py").read_bytes()) != record["sha256"]:
        raise ValueError("selected policy changed since selection")
    if (run / "audit.json").exists():
        raise ValueError("this run already used its audit")
    return record


def develop(root, run, parent, timeout, candidates):
    score, direction, cases, manifest = load(root, "dev")
    incumbent = root / "baseline.py"
    if parent:
        prior = verify(root, parent)
        if prior["dev"] != manifest:
            raise ValueError("development inputs or order changed")
        incumbent = parent / "policy.py"
    before, outputs = evaluate(incumbent, cases, score, timeout)
    if parent:
        with (parent / "traces.jsonl").open(encoding="utf-8") as trace:
            expected = [r["score"] for r in map(json.loads, trace)
                        if r["policy"] == prior["selected"]]
        if before != expected:
            raise ValueError("parent results did not reproduce")
    if candidates is not None and not candidates.is_dir():
        raise ValueError("candidate directory does not exist")
    candidates = candidates or root / "candidates"
    results = {"incumbent": paired(before, before, direction)}
    selected, winner = "incumbent", incumbent
    run.mkdir(parents=True, exist_ok=False)
    with (run / "traces.jsonl").open("x", encoding="utf-8") as trace:
        def record(name, scores, predictions):
            for key, old, new, y in zip(manifest["ids"], before, scores, predictions):
                trace.write(encode(dict(policy=name, id=key, score=new,
                                        gain=direction * (new - old), prediction=y)) + "\n")

        record("incumbent", before, outputs)
        for path in sorted(candidates.glob("*.py")):
            try:
                scores, predictions = evaluate(path, cases, score, timeout)
                stats = paired(scores, before, direction)
            except subprocess.TimeoutExpired:
                results[path.name] = {"rejected": "timeout"}
                continue
            except (ValueError, TypeError, OverflowError) as exc:
                results[path.name] = {"rejected": str(exc)[:250]}
                continue
            record(path.name, scores, predictions)
            results[path.name] = stats
            if stats["gain"] > results[selected]["gain"]:
                selected, winner = path.name, path
    source = winner.read_bytes()
    (run / "policy.py").write_bytes(source)
    summary = dict(selected=selected, n=len(cases), results=results)
    save(run / "round.json", dict(**summary, sha256=digest(source), dev=manifest,
                                  contract=contract(root), parent=prior["sha256"] if parent else None))
    return summary


def audit(root, run, timeout):
    frozen = verify(root, run)
    # Reserve the audit before requesting any new feedback, even on a failed run.
    with (run / "audit.json").open("x", encoding="utf-8") as stream:
        try:
            score, direction, cases, manifest = load(root, "test")
            if any(set(manifest[k]).intersection(frozen["dev"][k]) for k in ("ids", "inputs")):
                raise ValueError("development and test splits overlap")
            before, _ = evaluate(root / "baseline.py", cases, score, timeout)
            after, _ = evaluate(run / "policy.py", cases, score, timeout)
            report = dict(n=len(cases), baseline=fmean(before), sha256=frozen["sha256"],
                          **paired(after, before, direction))
        except Exception:
            stream.write('{"status":"invalid"}\n')
            raise
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
    return report


def brief_summary(report):
    """Show the decision without expanding every candidate in agent context."""
    results = report["results"]
    selected = report["selected"]
    return {
        "n": report["n"], "selected": selected,
        "incumbent": results["incumbent"]["mean"],
        **results[selected],
        "candidates": len(results) - 1,
        "rejected": sum("rejected" in r for r in results.values()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["dev", "audit", "solve"])
    parser.add_argument("path", type=Path, help="task directory, or a policy file for solve")
    parser.add_argument("run", type=Path, nargs="?", help="round directory for dev and audit")
    parser.add_argument("--candidates", type=Path, help="alternate candidate directory for dev")
    parser.add_argument("--parent", type=Path, help="previous development round")
    parser.add_argument("--timeout", type=float, default=15, help="seconds per policy batch")
    parser.add_argument("--brief", action="store_true",
                        help="compact output, with only the winner and counts for dev")
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("timeout must be finite and positive")
    if (args.parent or args.candidates) and args.mode != "dev":
        parser.error("--parent and --candidates apply only to dev")
    if args.mode == "solve":
        if args.run:
            parser.error("solve expects one policy path and JSON on stdin")
        result = predict(args.path, [json.load(sys.stdin)], args.timeout)[0]
    elif not args.run:
        parser.error("round directory required")
    elif args.mode == "dev":
        result = develop(args.path, args.run, args.parent, args.timeout, args.candidates)
    else:
        result = audit(args.path, args.run, args.timeout)
    if args.brief and args.mode == "dev":
        result = brief_summary(result)
    style = {"separators": (",", ":")} if args.brief else {"indent": 2}
    print(json.dumps(result, allow_nan=False, **style))


if __name__ == "__main__":
    if sys.argv[1:2] == ["_worker"]:
        solve = runpy.run_path(sys.argv[2])["solve"]
        print(encode([solve(x) for x in json.load(sys.stdin)]))
    else:
        try:
            main()
        except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
            sys.exit(f"arena: {error}")
