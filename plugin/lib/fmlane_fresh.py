"""Old import path, kept for two releases (T-2742): the module is sampo.lane_fresh."""
import sys
import sampo.lane_fresh
sys.modules[__name__] = sys.modules["sampo.lane_fresh"]
