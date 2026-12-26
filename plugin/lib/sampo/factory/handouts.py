"""S-04 (lead decision, 2026-12-21): the verbs that hand out an owner's sign-in or a machine's token are the user's to run,
never an agent's; so is link, which shows a clone's claims to an org. The guard refuses an agent's use of them from a table
of its own (fmguard.USER_ONLY_FM), and a test holds these lists to what it refuses. Another walks the parser of `sampo
factory` and fails for a verb that is in neither list, so a new verb is put in one of them on purpose. Each entry is the
verb's path below `factory`."""

# the owner's sign-in (bootstrap arm/rotate, token new/recover, open), a machine's token (machine rotate), and link
# (T-14163: every reader of the org then sees who holds which task in that clone)
USER_ONLY = (
    ("bootstrap", "arm"),
    ("bootstrap", "rotate"),
    ("token", "new"),
    ("token", "recover"),
    ("open",),
    ("machine", "rotate"),
    ("link",),
)

# the other verbs an agent may run: they serve, install, list, enroll this machine, or revoke a credential
AGENT_OK = (
    ("serve",),
    ("agent",),
    ("install",),
    ("org", "list"),
    ("token", "enroll"),  # open point for the lead: an enrollment token lets a machine join, but it is not a machine's token
    ("bootstrap", "revoke"),
    ("machine", "revoke"),
)
