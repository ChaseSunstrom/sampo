"""T-8907: which forge a repo's origin points at, and the call that opens its request there: a pull request on GitHub
(gh), a merge request on GitLab (glab, gitlab.com or the host named by GITLAB_HOST), a pull request on Bitbucket Cloud
(its REST API, token from BITBUCKET_TOKEN). Any other host refuses. The caller owns the publish grant and the redaction.
All three hosts support pr ID --open and pr ID --post. GitLab and Bitbucket require --pr N for a comment.
pr threads and pr train require GitHub. pr._github_only checks the origin before spending a grant or calling a forge."""
import json
import os
import re
import shutil
import subprocess
import urllib.error
import urllib.request

from sampo import core as c

SUPPORTED = "github.com (gh), gitlab.com or the GITLAB_HOST host (glab), bitbucket.org (the Bitbucket REST API)"
BITBUCKET_API = "https://api.bitbucket.org/2.0"
ARG_MAX = 131072  # Linux MAX_ARG_STRLEN: one argv string (gh's --body, glab's --description) can't be longer


def remote_url(p, remote="origin"):
    r = subprocess.run(["git", "remote", "get-url", remote], cwd=p.root, capture_output=True, text=True,
                       stdin=subprocess.DEVNULL)
    return r.stdout.strip() if r.returncode == 0 else ""


def _split(url):
    """(host, path) of a remote, read the way git reads it: a URL's host is its authority after the last '@' and before
    any port; an scp-style remote's host is the text before its first colon (evil:x@bitbucket.org:o/r.git is host evil).
    A local path has no host."""
    url = (url or "").strip()
    if "://" in url:
        auth, _, path = url.split("://", 1)[1].partition("/")
        return re.sub(r":\d*$", "", auth.rsplit("@", 1)[-1]).lower(), path
    head, colon, path = url.partition(":")
    if not colon or "/" in head:
        return "", url
    return head.rsplit("@", 1)[-1].lower(), path


def host_of(url):
    """The host of an https, ssh or scp-style remote URL: git@github.com:o/r.git and https://github.com/o/r.git both
    give github.com."""
    return _split(url)[0]


def gitlab_host():
    """GITLAB_HOST as glab takes it: a host, host:port, or a URL with either; reduced to the host an origin's URL names."""
    v = os.environ.get("GITLAB_HOST", "").strip()
    if "://" in v or ":" in v:
        return _split(v)[0]
    return v.strip("/").lower()


def kind(url):
    """'github', 'gitlab', 'bitbucket', or None for any other host."""
    h = host_of(url)
    if h == "github.com":
        return "github"
    if h == "bitbucket.org":
        return "bitbucket"
    if h and (h == "gitlab.com" or h == gitlab_host()):  # glab's own self-hosted setting
        return "gitlab"
    return None


def repo_path(url):
    """owner/repo from a remote URL (the .git suffix and the host dropped)."""
    return _split(url)[1].strip("/").removesuffix(".git")


def _repo_ok(path):
    """Exactly owner/repo, no dot segments: a longer or '..' path would name another API resource on the host."""
    parts = path.split("/")
    return len(parts) == 2 and all(re.fullmatch(r"[\w.-]+", s) and s not in (".", "..") for s in parts)


def resolve(p):
    """(kind, origin URL) for the repo's origin. Refuses an unknown host, and Bitbucket without its token, before
    anything is spent or sent."""
    from sampo.cli import UsageError
    url = remote_url(p)
    k = kind(url)
    if k is None:
        gl = os.environ.get("GITLAB_HOST", "").strip()
        hint = f" (GITLAB_HOST is '{c.fit(c.plain(gl), 80)}', which the origin's host doesn't match)" if gl else ""
        raise UsageError(f"no forge for origin {host_of(url) or '(none)'}: fm opens requests on {SUPPORTED}{hint}")
    tool = {"github": "gh", "gitlab": "glab"}.get(k)
    if tool and not shutil.which(tool):
        raise UsageError(f"{tool} isn't installed; fm opens requests through it")
    if k == "bitbucket" and not _repo_ok(repo_path(url)):
        raise UsageError(f"origin's path {c.fit(c.plain(repo_path(url)), 80)} isn't owner/repo: fm opens Bitbucket pull "
                         "requests on the repository's own path")
    if k == "bitbucket" and not os.environ.get("BITBUCKET_TOKEN"):
        raise UsageError("BITBUCKET_TOKEN isn't set: fm opens Bitbucket pull requests with a repository access token "
                         "from that environment variable")
    return k, url


def _run(p, argv, tool):
    from sampo.cli import UsageError
    try:
        r = subprocess.run(argv, cwd=p.root, capture_output=True, text=True, errors="replace", timeout=120,
                           stdin=subprocess.DEVNULL)
    except FileNotFoundError:
        raise UsageError(f"{tool} isn't installed; fm opens requests through it")
    except subprocess.TimeoutExpired:
        raise UsageError(f"{tool} {argv[1]} {argv[2]} timed out")
    except OSError as e:  # e.g. E2BIG when an argv string is too long: the grant is already spent, say why
        raise UsageError(f"{tool} {argv[1]} {argv[2]} couldn't start: {c.fit(c.plain(str(e)), 200)}")
    if r.returncode:
        raise UsageError(f"{tool} {argv[1]} {argv[2]} failed: {c.fit(c.plain(r.stderr.strip()), 200)}")
    return r.stdout.strip()


def open_request(p, k, url, branch, base, title, body):
    """Opens branch → base on the forge k and returns the request's URL (gh and glab print it; Bitbucket's reply has
    it). The caller redacts too; this pass is the sink's own, so the request text is never sent unrouted."""
    body, title = c.redact_local(c.redact(body)), c.redact_local(c.redact(title))
    if k == "github":  # the CLI's last line is the request's URL (it may warn above it)
        out = _run(p, ["gh", "pr", "create", "--head", branch, "--base", base, "--title", title, "--body", body], "gh")
        return out.splitlines()[-1] if out else ""
    if k == "gitlab":
        out = _run(p, ["glab", "mr", "create", "--source-branch", branch, "--target-branch", base, "--title", title,
                       "--description", body, "--yes"], "glab")
        return out.splitlines()[-1] if out else ""
    return _bitbucket(repo_path(url), branch, base, title, body)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A 3xx from the forge is an error, not a hop: the POST and its token stay with the one host asked."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _bb_call(path, payload, what):
    """POST payload as JSON to the Bitbucket API at path; returns the reply object. The token goes to this one host only."""
    from sampo.cli import UsageError
    token = os.environ.get("BITBUCKET_TOKEN", "")
    req = urllib.request.Request(f"{BITBUCKET_API}/{path}", data=json.dumps(payload).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                                          "Accept": "application/json"})
    try:  # no redirects: urllib would resend the Authorization header and the POST to whatever host answers
        with urllib.request.build_opener(_NoRedirect).open(req, timeout=60) as resp:
            reply = json.load(resp)
    except urllib.error.HTTPError as e:
        raise UsageError(f"Bitbucket refused the {what}: HTTP {e.code}")
    except (urllib.error.URLError, OSError, ValueError):
        raise UsageError("Bitbucket couldn't be reached or answered without JSON")
    if not isinstance(reply, dict):  # a 200 whose JSON isn't the object asked for: a refusal, not a crash after the spend
        raise UsageError(f"Bitbucket answered without a {what} object")
    return reply


def comment(p, k, url, number, body):
    """Adds body as a comment on request number: a note on a GitLab merge request (glab), a comment on a Bitbucket pull
    request. The caller owns the publish grant; this pass redacts the text again, as the request sink does."""
    from sampo.cli import UsageError
    body = c.redact_local(c.redact(body))
    if k == "gitlab":
        _run(p, ["glab", "mr", "note", str(int(number)), "-m", body], "glab")
        return
    path = repo_path(url)
    if not _repo_ok(path):
        raise UsageError("the Bitbucket repository path isn't owner/repo")
    _bb_call(f"repositories/{path}/pullrequests/{int(number)}/comments", {"content": {"raw": body}},
             "comment")


def _bitbucket(path, branch, base, title, body):
    from sampo.cli import UsageError
    if not _repo_ok(path):  # resolve() refuses this first; the sink refuses it too
        raise UsageError("the Bitbucket repository path isn't owner/repo")
    body, title = c.redact_local(c.redact(body)), c.redact_local(c.redact(title))
    reply = _bb_call(f"repositories/{path}/pullrequests",
                     {"title": title, "description": body, "source": {"branch": {"name": branch}},
                      "destination": {"branch": {"name": base}}}, "pull request")
    html = (reply.get("links") or {}).get("html") if isinstance(reply.get("links"), dict) else None
    href = html.get("href") if isinstance(html, dict) else None
    return href if isinstance(href, str) else ""
