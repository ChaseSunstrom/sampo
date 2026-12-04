"""Old import path, kept for two releases (T-2742): the module is sampo.remotecap."""
import sys
import sampo.remotecap
sys.modules[__name__] = sys.modules["sampo.remotecap"]
