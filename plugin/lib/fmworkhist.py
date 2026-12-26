"""Old import path, kept for two releases (T-2742): the module is sampo.workhist."""
import sys
import sampo.workhist
sys.modules[__name__] = sys.modules["sampo.workhist"]
