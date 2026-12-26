"""Old import path, kept for two releases (T-2742): the module is sampo.bigmodel."""
import sys
import sampo.bigmodel
sys.modules[__name__] = sys.modules["sampo.bigmodel"]
