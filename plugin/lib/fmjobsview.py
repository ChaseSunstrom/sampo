"""Old import path, kept for two releases (T-2742): the module is sampo.jobsview."""
import sys
import sampo.jobsview
sys.modules[__name__] = sys.modules["sampo.jobsview"]
