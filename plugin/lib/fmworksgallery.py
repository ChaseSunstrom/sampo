"""Old import path, kept for two releases (T-2742): the module is sampo.worksgallery."""
import sys
import sampo.worksgallery
sys.modules[__name__] = sys.modules["sampo.worksgallery"]
