"""Old import path, kept for two releases (T-2742): the module is sampo.secscan."""
import sys
import sampo.secscan
sys.modules[__name__] = sys.modules["sampo.secscan"]
