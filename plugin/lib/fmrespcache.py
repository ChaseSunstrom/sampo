"""Old import path, kept for two releases (T-2742): the module is sampo.respcache."""
import sys
import sampo.respcache
sys.modules[__name__] = sys.modules["sampo.respcache"]
