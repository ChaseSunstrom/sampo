"""Old import path, kept for two releases (T-2742): the module is sampo.selectproof."""
import sys
import sampo.selectproof
sys.modules[__name__] = sys.modules["sampo.selectproof"]
