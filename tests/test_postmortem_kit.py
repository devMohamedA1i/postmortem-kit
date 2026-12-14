from ops_postmortem_kit import parse_log
from ops_postmortem_kit.cli import main

LOG = """2026-01-01T09:00:00 ERROR deploy started rollout
2026-01-01T09:10:00 ERROR alert firing: p95 latency high
2026-01-01T09:40:00 INFO rollback initiated
2026-01-01T10:00:00 INFO service recovered after rollback
"""


def test_stats():
    incident = parse_log(LOG, title="Slow deploy")
    stats = incident.stats()
    assert stats["events"] == 4
    assert stats["mttd_minutes"] == 10.0
    assert stats["mttr_minutes"] == 60.0


def test_markdown():
    md = parse_log(LOG, title="Slow deploy").to_markdown()
    assert "# Postmortem: Slow deploy" in md
    assert "| 2026-01-01T09:40:00 | INFO | rollback initiated |" in md


def test_cli(tmp_path, capsys):
    log = tmp_path / "incident.log"
    log.write_text(LOG)
    assert main([str(log), "--title", "Slow deploy", "--json"]) == 0
    assert '"mttr_minutes": 60.0' in capsys.readouterr().out
