"""The files that hold secrets, by name (T-15274): one list. A tree's node, an audit reviewer and the MCP server are each
denied them. Stdlib only (see __init__.py)."""
from sampo.base.infra import lazy

SECRETS = (".env*", "id_rsa*", "id_dsa*", "id_ecdsa*", "id_ed25519*", "*.pem", "*.key", "*.p12", "*.pfx", "*.jks",
           ".npmrc", ".pypirc", ".netrc", ".git-credentials", "credentials*")
# a database may hold anybody's data: no model that reads files on its own gets one. The MCP server's data tool is made to
# answer from the one it is asked for, so it is not denied them.
DATABASES = ("*.db", "*.sqlite*")
NAMES = SECRETS + DATABASES
FOLDERS = (".git",)


def pattern(names):
    """A path, absolute or relative, that is such a file or lies in such a folder."""
    return ("(?:^|/)(?:(?:" + "|".join(x.replace(".", r"\.").replace("*", "[^/]*") for x in names) + ")$|(?:"
            + "|".join(x.replace(".", r"\.") for x in FOLDERS) + ")(?:/|$))")


PATTERN = pattern(NAMES)
SECRET = lazy("(?i)" + pattern(SECRETS))


# A deny rule can't make an exception, and a reviewer refused a file of the change fails the review: these two are spelled
# out there, so an example of settings and a credentials.py stay readable. An ending that is not on the list (.env.acme) is
# readable to a reviewer. A tree's node needs no settings file, an example neither, so it is denied .env* whole; what treerun
# and the MCP server read themselves goes by PATTERN and SECRET, which take every ending.
SPELLED = {".env*": (".env", ".envrc", ".env-*", ".env_*", ".env~", ".env.local", ".env.*.local", ".env.prod*", ".env.dev*",
                     ".env.stag*", ".env.live*", ".env.test", ".env.testing", ".env.ci*", ".env.qa*", ".env.uat*", ".env.priv*",
                     ".env.sec*", ".env.gcp*", ".env.aws*", ".env.azure*", ".env.cloud*", ".env.docker*", ".env.k8s*",
                     ".env.vercel*", ".env.heroku*", ".env.remote*", ".env.shared*", ".env.server*", ".env.user*", ".env.bak*", ".env.old*", ".env.orig*", ".env.save*", ".env.*.bak"),
           "credentials*": ("credentials", "credentials-*", "credentials*.json", "credentials*.y*ml", "credentials*.toml",
                            "credentials*.ini", "credentials*.csv", "credentials*.xml", "credentials*.txt", "credentials*.env",
                            "credentials*.enc", "credentials*.bak", "credentials*.old", "credentials*.gpg")}


def deny_rules(node=False):
    """A Read deny rule for each (Claude Code applies it to Grep and Glob too), wherever it lies. node: for a tree's node."""
    spelled = dict(SPELLED, **{".env*": (*SPELLED[".env*"], ".env*")}) if node else SPELLED
    return [f"Read(//**/{x})" for name in NAMES for x in spelled.get(name, (name,))] + [f"Read(//**/{x}/**)" for x in FOLDERS]
