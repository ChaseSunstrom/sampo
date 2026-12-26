"""Old import path, kept for two releases (T-2742): the module is sampo.handover."""
import sys
import sampo.handover
sys.modules[__name__] = sys.modules["sampo.handover"]
