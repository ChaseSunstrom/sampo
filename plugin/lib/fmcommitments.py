"""Old import path, kept for two releases (T-2742): the module is sampo.commitments."""
import sys
import sampo.commitments
sys.modules[__name__] = sys.modules["sampo.commitments"]
