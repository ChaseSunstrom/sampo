"""T-4333. One selection for all command, state-write, private output and prompt inventories.

Like test_canary, re-export the original classes so combined runs share their exact test IDs.
"""
from test_guard_option_inventory import ExemptionScope, FixedGaps, OptionInventory, TaintReading  # noqa: F401
from test_state_writes import SettingsHome, StateWriteInventory  # noqa: F401
from test_private_sinks import (  # noqa: F401
    InventoryLifetime, OutwardSinkInventory, PrivateSinkInventory, PromptSiteInventory, PrPostRedactsTheBody,
    UnroutedSinksTheWalkFound,
)
