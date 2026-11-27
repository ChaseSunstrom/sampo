"""Old import path, kept for two releases (T-2742): the module is sampo.cpubudget."""
import sys
import sampo.cpubudget
sys.modules[__name__] = sys.modules["sampo.cpubudget"]
