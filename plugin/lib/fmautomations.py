"""Old import path, kept for two releases (T-2742): the module is sampo.automations."""
import sys
import sampo.automations
sys.modules[__name__] = sys.modules["sampo.automations"]
