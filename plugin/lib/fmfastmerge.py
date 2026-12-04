"""Old import path, kept for two releases (T-2742): the module is sampo.fastmerge."""
import sys
import sampo.fastmerge
sys.modules[__name__] = sys.modules["sampo.fastmerge"]
