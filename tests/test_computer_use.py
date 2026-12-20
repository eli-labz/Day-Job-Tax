import pytest

from computer_use import DesktopController, DesktopState, IllegalTransition


class FakeDriver:
    def __init__(self):
        self.state = {"milestone": "old"}

    def observe(self, application):
        return dict(self.state)

    def act(self, application, action, params):
        self.state.update(params)


def test_verified_action_flow():
    c = DesktopController(driver=FakeDriver())
    c.acquire_agent()
    rec = c.execute("T1", "scheduler", "set_milestone", {"milestone": "new"},
                    precondition=lambda s: s["milestone"] == "old",
                    postcondition=lambda s: s["milestone"] == "new")
    assert rec.result == "verified"
    c.begin_verification()
    c.release()
    assert c.state is DesktopState.IDLE


def test_failed_postcondition_pauses_and_requires_revalidation():
    c = DesktopController(driver=FakeDriver())
    c.acquire_agent()
    rec = c.execute("T1", "scheduler", "noop", {}, lambda s: True, lambda s: False)
    assert rec.result == "failed" and c.state is DesktopState.PAUSED_RECOVERY
    with pytest.raises(IllegalTransition):
        c.acquire_agent()
    assert c.revalidate(lambda: True)
    c.acquire_agent()


def test_human_interrupt_has_priority():
    c = DesktopController(driver=FakeDriver())
    c.acquire_agent()
    c.human_interrupt()
    assert c.state is DesktopState.HUMAN_CONTROL
    with pytest.raises(IllegalTransition):
        c.execute("T1", "app", "x", {}, lambda s: True, lambda s: True)


def test_illegal_transition():
    c = DesktopController()
    with pytest.raises(IllegalTransition):
        c.begin_verification()
