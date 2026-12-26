"""Old import path, kept for two releases (T-2742): the module is sampo.close4."""
import sys
import sampo.close4
sys.modules[__name__] = sys.modules["sampo.close4"]
