"""Old import path, kept for two releases (T-2742): the module is sampo.quality."""
import sys
import sampo.quality
sys.modules[__name__] = sys.modules["sampo.quality"]
