"""Old import path, kept for two releases (T-2742): the module is sampo.panelfeed."""
import sys
import sampo.panelfeed
sys.modules[__name__] = sys.modules["sampo.panelfeed"]
