"""Computer-Use controller: exclusive desktop lease, handoffs and verified actions."""

from .controller import (
    ALLOWED,
    ActionRecord,
    DesktopController,
    DesktopState,
    GuiDriver,
    IllegalTransition,
)

__all__ = ["ALLOWED", "ActionRecord", "DesktopController", "DesktopState", "GuiDriver",
           "IllegalTransition"]
