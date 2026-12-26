"""Old import path, kept for two releases (T-2742): the module is sampo.councilrisk."""
import sys
import sampo.councilrisk
sys.modules[__name__] = sys.modules["sampo.councilrisk"]
