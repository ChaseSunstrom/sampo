"""Old import path, kept for two releases (T-2742): the module is sampo.lensledger."""
import sys
import sampo.lensledger
sys.modules[__name__] = sys.modules["sampo.lensledger"]
