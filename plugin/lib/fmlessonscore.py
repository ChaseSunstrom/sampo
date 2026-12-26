"""Old import path, kept for two releases (T-2742): the module is sampo.lessonscore."""
import sys
import sampo.lessonscore
sys.modules[__name__] = sys.modules["sampo.lessonscore"]
