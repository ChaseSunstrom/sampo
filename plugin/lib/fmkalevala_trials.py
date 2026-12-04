"""Old import path, kept for two releases (T-2742): the module is sampo.kalevala_trials."""
import sys
import sampo.kalevala_trials
sys.modules[__name__] = sys.modules["sampo.kalevala_trials"]
