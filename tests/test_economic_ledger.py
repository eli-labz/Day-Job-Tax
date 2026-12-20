import json

import pytest

from economic_ledger import (
    DuplicateEventError,
    EconomicAssumptions,
    EconomicLedger,
    LedgerEvent,
    Status,
    ValueKind,
    financial_break_even_overhead,
    net_daily_value,
    sensitivity_table,
)

A = EconomicAssumptions()


def test_whitepaper_base_case():
    assert net_daily_value(A, 30) == pytest.approx(200)


@pytest.mark.parametrize("overhead, daily, annual",
                         [(0, 230, 57500), (24, 206, 51500), (60, 170, 42500),
                          (120, 110, 27500), (240, -10, -2500)])
def test_whitepaper_sensitivity(overhead, daily, annual):
    row = next(r for r in sensitivity_table(A) if r["overhead_min"] == overhead)
    assert row["net_daily_value"] == pytest.approx(daily)
    assert row["annual_value"] == pytest.approx(annual)


def test_break_even_230_minutes():
    assert financial_break_even_overhead(A) == pytest.approx(230)


def ev(eid, **kw):
    base = dict(event_id=eid, session_id="S1", task_id="T1", actor="agent",
                objective="demo", baseline_weight_min=20, baseline_source=ValueKind.MEASURED,
                status=Status.COMPLETED)
    base.update(kw)
    return LedgerEvent(**base)


def test_dedup_and_chain(tmp_path):
    path = tmp_path / "ledger.jsonl"
    led = EconomicLedger(path)
    led.append(ev("e1", active_human_min=5))
    led.append(ev("e2", status=Status.FAILED))
    with pytest.raises(DuplicateEventError):
        led.append(ev("e1"))
    assert led.append(ev("e1"), ignore_duplicates=True) is False
    assert led.verify_chain()
    t = led.totals()
    assert t["events"] == 2 and t["completed"] == 1 and t["failed"] == 1
    assert len(EconomicLedger(path)) == 2  # reload verifies chain


def test_tamper_detected(tmp_path):
    path = tmp_path / "ledger.jsonl"
    led = EconomicLedger(path)
    led.append(ev("e1"))
    led.append(ev("e2"))
    lines = path.read_text().splitlines()
    first = json.loads(lines[0])
    first["event"]["active_human_min"] = 999
    lines[0] = json.dumps(first)
    path.write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError):
        EconomicLedger(path)
