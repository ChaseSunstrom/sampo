"""Old import path, kept for two releases (T-2742): the module is sampo.custompanels."""
import sys
import sampo.custompanels
sys.modules[__name__] = sys.modules["sampo.custompanels"]
