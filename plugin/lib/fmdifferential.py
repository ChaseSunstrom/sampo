"""Old import path, kept for two releases (T-2742): the module is sampo.differential."""
import sys
import sampo.differential
sys.modules[__name__] = sys.modules["sampo.differential"]
