"""Old import path, kept for two releases (T-2742): the module is sampo.steward_head."""
import sys
import sampo.steward_head
sys.modules[__name__] = sys.modules["sampo.steward_head"]
