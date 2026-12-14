# ops-postmortem-kit

Turns timestamped incident logs into timeline tables, MTTR/MTTD stats, and Markdown reports.
Built with Python for DevOps, observability, and release operations, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Postmortems stall on reconstructing timelines from raw logs. This kit parses timestamped lines into a sorted timeline and derives detection/resolution stats automatically.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Render a Markdown postmortem:

```bash
ops-postmortem-kit incident.log --title "Checkout outage"
```

3. Emit JSON stats:

```bash
ops-postmortem-kit incident.log --title "Checkout outage" --json
```

## Architecture

Lines parse as `YYYY-MM-DDTHH:MM[:SS] LEVEL message`. Detection is the first event mentioning alert/detected/firing/start words; resolution is the last event mentioning resolved/recovered/mitigated/closed/restored (falling back to the final event). MTTD and MTTR are measured in minutes from the first event.

## Usage

```python
from ops_postmortem_kit import parse_log

incident = parse_log(log_text, title="Checkout outage")
print(incident.stats())
print(incident.to_markdown())
```

CLI flags: positional `input`, `--title`, `--output/-o`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
