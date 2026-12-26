"""Old import path, kept for two releases (T-2742): the module is sampo.intakehead."""
import sys
import sampo.intakehead
sys.modules[__name__] = sys.modules["sampo.intakehead"]
