"""T-14500. Static backend coverage for roles with a Claude CLI path."""
NAME = "roles"
TIER = ("Project and settings", 833)
HELP = "list the supported backends for each role with a Claude CLI path and which still require Claude"
FN = ("sampo.modelup", "cmd_roles")
