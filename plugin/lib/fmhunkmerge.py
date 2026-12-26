"""Old import path, kept for two releases (T-2742): the module is sampo.hunkmerge."""
import sys
import sampo.hunkmerge
sys.modules[__name__] = sys.modules["sampo.hunkmerge"]
