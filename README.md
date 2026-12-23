# Sign-in Triage

A local SOC triage utility that flags several failed sign-ins followed by a successful sign-in for the same account and source. Each finding includes the original evidence line numbers so an analyst can verify it.

## Demo

With Python 3.11 or later, run `python triage.py` and `python -m unittest -v`. The bundled synthetic example contains five events and produces one finding with evidence lines 2, 1, 3 and 4 in timestamp order.

Run `python triage.py normalized.jsonl --window-minutes 10 --threshold 3` with one JSON object per line. Supply `timestamp` with a UTC offset, `source` as an IP address, `account` as a string, and `outcome` as `failure` or `success`. Output is JSON.

## Architecture and limits

The parser validates each row and normalizes timestamps to UTC. The correlation engine sorts events by time and original line number, maintains per-account and per-source failure queues, and clears a queue after a success. The JSON report preserves evidence references and lists rejected line numbers.

All data stays local. The output includes account identifiers and IP addresses, so handle it like the source logs. The rule can flag benign retries and shared IPs. It requires normalized logs, processes input in memory, and covers only this one detection pattern. Investigate findings with identity and MFA context before drawing conclusions.
