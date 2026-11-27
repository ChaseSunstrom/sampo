"""Old import path, kept for two releases (T-2742): the module is sampo.rebound."""
import sys
import sampo.rebound
sys.modules[__name__] = sys.modules["sampo.rebound"]
