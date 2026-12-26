"""Old import path, kept for two releases (T-2742): the module is sampo.deferral."""
import sys
import sampo.deferral
sys.modules[__name__] = sys.modules["sampo.deferral"]
