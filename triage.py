"""Correlate normalized sign-in logs locally."""

import argparse
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from ipaddress import ip_address
import json
from pathlib import Path


def decode(line):
    row = json.loads(line)
    if not isinstance(row, dict):
        raise ValueError("expected an object")
    instant = datetime.fromisoformat(row["timestamp"])
    if instant.tzinfo is None or instant.utcoffset() is None:
        raise ValueError("timestamp needs a UTC offset")
    account = row["account"].strip().casefold()
    outcome = row["outcome"]
    if not account or outcome not in {"failure", "success"}:
        raise ValueError("empty account or unsupported outcome")
    return instant.astimezone(timezone.utc), str(ip_address(row["source"])), account, outcome


def analyze(lines, window_minutes=10, threshold=3):
    if window_minutes < 1 or threshold < 2:
        raise ValueError("window must be positive and threshold at least two")
    events, rejected, findings = [], [], []
    for number, line in enumerate(lines, start=1):
        if line.strip():
            try:
                events.append((*decode(line), number))
            except (ValueError, KeyError, TypeError, AttributeError):
                rejected.append(number)
    events.sort(key=lambda event: (event[0], event[-1]))
    attempts = defaultdict(deque)
    window = timedelta(minutes=window_minutes)
    for instant, source, account, outcome, line in events:
        pending = attempts[source, account]
        while pending and instant - pending[0][0] > window:
            pending.popleft()
        if outcome == "failure":
            pending.append((instant, line))
            continue
        if len(pending) >= threshold:
            findings.append({
                "rule": "failures_then_success",
                "source": source,
                "account": account,
                "success_time": instant.isoformat(),
                "failure_count": len(pending),
                "evidence_lines": [entry[1] for entry in pending] + [line],
            })
        del attempts[source, account]
    return {"events": len(events), "rejected_lines": rejected, "findings": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("--window-minutes", type=int, default=10)
    parser.add_argument("--threshold", type=int, default=3)
    args = parser.parse_args()
    if args.window_minutes < 1 or args.threshold < 2:
        parser.error("window must be positive and threshold at least two")
    source = args.input or Path(__file__).with_name("demo.jsonl")
    try:
        with source.open(encoding="utf-8") as stream:
            report = analyze(stream, args.window_minutes, args.threshold)
    except (OSError, UnicodeError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
