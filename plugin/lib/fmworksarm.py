"""Old import path, kept for two releases (T-2742): the module is sampo.worksarm."""
import sys
import sampo.worksarm
sys.modules[__name__] = sys.modules["sampo.worksarm"]
