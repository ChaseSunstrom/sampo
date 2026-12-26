"""Old import path, kept for two releases (T-2742): the module is sampo.slate."""
import sys
import sampo.slate
sys.modules[__name__] = sys.modules["sampo.slate"]
