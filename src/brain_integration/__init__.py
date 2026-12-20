"""Cognitive-state adapter contract. BrainSimII integration is BLOCKED pending inspection."""

from .adapter import (
    STATE_DOMAINS,
    BrainSimIIAdapter,
    CognitiveAdapter,
    CognitiveState,
    InMemoryCognitiveAdapter,
    StaleStateError,
    UnsupportedInterface,
)

__all__ = ["STATE_DOMAINS", "BrainSimIIAdapter", "CognitiveAdapter", "CognitiveState",
           "InMemoryCognitiveAdapter", "StaleStateError", "UnsupportedInterface"]
