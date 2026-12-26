"""Old import path, kept for two releases (T-2742): the module is sampo.runflakes."""
import sys
import sampo.runflakes
sys.modules[__name__] = sys.modules["sampo.runflakes"]
