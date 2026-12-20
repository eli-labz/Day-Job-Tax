import pytest

from day_job_tax import SessionTimes, UndefinedDJTError, day_job_tax, overhead_budget


@pytest.mark.parametrize(
    "overhead, djt, recovered",
    [(0, 50.0, 50.0), (24, 55.0, 45.0), (30, 56.25, 43.75),
     (60, 62.5, 37.5), (120, 75.0, 25.0), (240, 100.0, 0.0)],
)
def test_whitepaper_djt_table(overhead, djt, recovered):
    r = day_job_tax(SessionTimes(baseline=480, human_execution=240, coordination=overhead))
    assert r.djt_percent == pytest.approx(djt)
    assert r.labor_recovered_percent == pytest.approx(recovered)


def test_overhead_split_across_categories_is_equivalent():
    a = day_job_tax(SessionTimes(480, 240, coordination=24))
    b = day_job_tax(SessionTimes(480, 240, coordination=8, verification=8, correction=8))
    assert a.djt_percent == b.djt_percent


def test_agent_time_excluded():
    r = day_job_tax(SessionTimes(480, 240, agent_execution=1000))
    assert r.djt_percent == 50.0


def test_recovered_hours():
    r = day_job_tax(SessionTimes(480, 240, coordination=30))
    assert r.recovered_hours == pytest.approx(3.5)


@pytest.mark.parametrize("baseline", [0, None, -5])
def test_undefined_baseline(baseline):
    with pytest.raises(UndefinedDJTError):
        day_job_tax(SessionTimes(baseline=baseline, human_execution=10))


def test_no_clamping_above_100():
    r = day_job_tax(SessionTimes(60, 50, correction=40))
    assert r.djt_percent == pytest.approx(150.0)
    assert r.labor_recovered_percent == pytest.approx(-50.0)
    assert "DJT_ABOVE_100" in r.flags


def test_incomplete_session_flagged():
    r = day_job_tax(SessionTimes(60, 30, deliverables_complete=False))
    assert not r.valid and "INCOMPLETE_DELIVERABLES" in r.flags


def test_overhead_budget_matches_paper():
    assert overhead_budget(480, 240, 55) == pytest.approx(24)
