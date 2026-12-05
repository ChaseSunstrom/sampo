"""Old import path, kept for two releases (T-2742): the module is sampo.pymerge."""
import sys
import sampo.pymerge
sys.modules[__name__] = sys.modules["sampo.pymerge"]
