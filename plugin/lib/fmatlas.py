"""Old import path, kept for two releases (T-2742): the module is sampo.atlas."""
import sys
import sampo.atlas
sys.modules[__name__] = sys.modules["sampo.atlas"]
