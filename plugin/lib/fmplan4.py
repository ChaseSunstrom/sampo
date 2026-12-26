"""Old import path, kept for two releases (T-2742): the module is sampo.plan4."""
import sys
import sampo.plan4
sys.modules[__name__] = sys.modules["sampo.plan4"]
