"""Old import path, kept for two releases (T-2742): the module is sampo.breaker."""
import sys
import sampo.breaker
sys.modules[__name__] = sys.modules["sampo.breaker"]
