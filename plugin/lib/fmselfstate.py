"""Old import path, kept for two releases (T-2742): the module is sampo.selfstate."""
import sys
import sampo.selfstate
sys.modules[__name__] = sys.modules["sampo.selfstate"]
