"""Old import path, kept for two releases (T-2742): the module is sampo.levelcache."""
import sys
import sampo.levelcache
sys.modules[__name__] = sys.modules["sampo.levelcache"]
