"""Old import path, kept for two releases (T-2742): the module is sampo.kalevala_journal."""
import sys
import sampo.kalevala_journal
sys.modules[__name__] = sys.modules["sampo.kalevala_journal"]
