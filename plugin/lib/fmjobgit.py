"""Old import path, kept for two releases (T-2742): the module is sampo.jobgit."""
import sys
import sampo.jobgit
sys.modules[__name__] = sys.modules["sampo.jobgit"]
