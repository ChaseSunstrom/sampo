"""Old import path, kept for two releases (T-2742): the module is sampo.handclose."""
import sys
import sampo.handclose
sys.modules[__name__] = sys.modules["sampo.handclose"]
