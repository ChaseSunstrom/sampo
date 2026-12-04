"""Old import path, kept for two releases (T-2742): the module is sampo.kalevala_stack."""
import sys
import sampo.kalevala_stack
sys.modules[__name__] = sys.modules["sampo.kalevala_stack"]
