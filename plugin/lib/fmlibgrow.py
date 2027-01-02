"""Old import path, kept for two releases (T-2742): the module is sampo.libgrow."""
import sys
import sampo.libgrow
sys.modules[__name__] = sys.modules["sampo.libgrow"]
