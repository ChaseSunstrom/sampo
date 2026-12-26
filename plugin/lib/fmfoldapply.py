"""Old import path, kept for two releases (T-2742): the module is sampo.foldapply."""
import sys
import sampo.foldapply
sys.modules[__name__] = sys.modules["sampo.foldapply"]
