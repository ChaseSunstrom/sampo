"""Old import path, kept for two releases (T-2742): the module is sampo.firstround."""
import sys
import sampo.firstround
sys.modules[__name__] = sys.modules["sampo.firstround"]
