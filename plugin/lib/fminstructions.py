"""Old import path, kept for two releases (T-2742): the module is sampo.instructions."""
import sys
import sampo.instructions
sys.modules[__name__] = sys.modules["sampo.instructions"]
