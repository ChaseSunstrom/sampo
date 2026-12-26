"""Old import path, kept for two releases (T-2742): the module is sampo.rules_check."""
import sys
import sampo.rules_check
sys.modules[__name__] = sys.modules["sampo.rules_check"]
