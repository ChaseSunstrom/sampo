"""Old import path, kept for two releases (T-2742): the module is sampo.accounts."""
import sys
import sampo.accounts
sys.modules[__name__] = sys.modules["sampo.accounts"]
