"""Old import path, kept for two releases (T-2742): the module is sampo.steward_base."""
import sys
import sampo.steward_base
sys.modules[__name__] = sys.modules["sampo.steward_base"]
