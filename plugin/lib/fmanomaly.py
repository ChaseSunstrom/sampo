"""Old import path, kept for two releases (T-2742): the module is sampo.anomaly."""
import sys
import sampo.anomaly
sys.modules[__name__] = sys.modules["sampo.anomaly"]
