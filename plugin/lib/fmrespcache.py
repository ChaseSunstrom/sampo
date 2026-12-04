"""Old-style import path (T-2742 shims): the module is sampo.respcache."""
import sys
import sampo.respcache
sys.modules[__name__] = sys.modules["sampo.respcache"]
