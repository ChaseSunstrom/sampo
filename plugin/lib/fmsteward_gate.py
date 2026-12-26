"""Old import path, kept for two releases (T-2742): the module is sampo.steward_gate."""
import sys
import sampo.steward_gate
sys.modules[__name__] = sys.modules["sampo.steward_gate"]
