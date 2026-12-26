"""Old import path, kept for two releases (T-2742): the module is sampo.specexpand."""
import sys
import sampo.specexpand
sys.modules[__name__] = sys.modules["sampo.specexpand"]
