"""Old import path, kept for two releases (T-2742): the module is sampo.roles."""
import sys
import sampo.roles
sys.modules[__name__] = sys.modules["sampo.roles"]
