"""Old import path, kept for two releases (T-2742): the module is sampo.cpuforecast."""
import sys
import sampo.cpuforecast
sys.modules[__name__] = sys.modules["sampo.cpuforecast"]
