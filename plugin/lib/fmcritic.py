"""Old import path, kept for two releases (T-2742): the module is sampo.critic."""
import sys
import sampo.critic
sys.modules[__name__] = sys.modules["sampo.critic"]
