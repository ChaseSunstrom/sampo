"""Provider routing for the Factory (T-10514): which route a request tries first, and where it goes when one fails.

A route is a dict {provider, account, priority, needs?, cap_usd?}: `account` is the T-6403 account (None for a
provider with one login), `needs` the kinds of work it serves (None: any), `cap_usd` a spend cap, None for no cap.
The caller passes the routes for one org and project (the provider table is the providers child's job, not this module's).
`spend` maps (provider, account) to the USD already spent by that org, as usage.rollup(by=("provider", "account"), org=...)
gives it: a spend map across orgs would let one org's spend trip another's cap. A
route with a cap needs a spend map to be checked: without one the call raises RoutingError rather than route past a cap.
A cap belongs to the login, not the route: every route on one (provider, account) shares its spend, and the tightest cap
among them applies to all. Provider and account spellings are normalized the same way on routes and spend keys
(stripped, zero-width characters dropped, provider case folded), so 'Anthropic' and 'anthropic' are one login.
Caps are lifetime totals (no window yet): a capped login stays out until its spend map says otherwise.
Pure functions: no store, no network. Stdlib only."""
import math
import unicodedata


class RoutingError(ValueError):
    pass


NO_PRIORITY = 10 ** 9  # a route without a priority is tried after every ranked one


def _name(v):
    """Drop zero-width and other format characters and surrounding spaces; non-strings pass through."""
    if not isinstance(v, str):
        return v
    return "".join(ch for ch in v if unicodedata.category(ch) != "Cf").strip()


def _login(provider, account):
    p = _name(provider)
    if isinstance(p, str):
        p = p.casefold()
    return (p, _name(account) or None)


def key(route):
    """A route's identity: the provider and the account on it, normalized so spellings are one login."""
    return _login(route.get("provider"), route.get("account"))


def _spend_by_login(spend):
    """The spend map re-keyed by normalized login: rows stored under different spellings are summed together."""
    out = {}
    for (provider, account), usd in (spend or {}).items():
        k = _login(provider, account)
        out[k] = out.get(k, 0.0) + usd
    return out


def _serves(route, need):
    needs = route.get("needs")
    return need is None or needs is None or need in needs


def _check_routes(routes, spend):
    """Refuse what would make a cap silently fail open: a provider or account that is not text (account 5 never matches
    the stored spend key "5"), a cap that is not a finite number >= 0 (NaN compares false against everything), and a
    capped route checked without a spend map. A `needs` string is refused too: `in` would match parts of it."""
    for r in routes:
        if not isinstance(r.get("provider"), str) or not isinstance(r.get("account"), (str, type(None))):
            raise RoutingError("provider must be text and account text or None, got %r" %
                               ((r.get("provider"), r.get("account")),))
        if isinstance(r.get("needs"), str):
            raise RoutingError("needs must be a list of kinds of work, got %r" % (r["needs"],))
        cap = r.get("cap_usd")
        if cap is None:
            continue
        if isinstance(cap, bool) or not isinstance(cap, (int, float)) or not math.isfinite(cap) or cap < 0:
            raise RoutingError("cap_usd must be a finite number >= 0, got %r" % (cap,))
        if spend is None:
            raise RoutingError("a route has cap_usd but no spend map was given: pass spend={} if nothing is spent yet")


def _caps(routes):
    """The cap of each login: the tightest cap_usd among the routes on it. A login with no capped route has none."""
    caps = {}
    for r in routes:
        cap = r.get("cap_usd")
        if cap is not None:
            k = key(r)
            caps[k] = min(caps.get(k, cap), cap)
    return caps


def _priority(route):
    p = route.get("priority")
    return NO_PRIORITY if p is None else p


def _usable(route, spend, caps, need):
    k = key(route)
    cap = caps.get(k)
    capped = cap is not None and spend.get(k, 0.0) >= cap
    return _serves(route, need) and not capped


def choose(routes, spend=None, need=None):
    """The routes that can take this work, most preferred first: lowest priority number, then the least spent (the
    most headroom), then provider and account so the order is the same on every call. A route on a login at its cap is
    left out, whichever route carries the cap. routes must be the whole table to choose among: a login's cap is read
    from the routes given, so a capped route left out of the list leaves its login uncapped. Each returned route on a
    capped login is a copy carrying that cap, so the chain holds it even when the route that set it was left out."""
    routes = list(routes)
    _check_routes(routes, spend)
    spend = _spend_by_login(spend)
    caps = _caps(routes)
    usable = [dict(r, cap_usd=caps[key(r)]) if key(r) in caps else r
              for r in routes if _usable(r, spend, caps, need)]
    return sorted(usable, key=lambda r: (_priority(r), spend.get(key(r), 0.0),
                                         str(key(r)[0]), str(key(r)[1])))


def failover(chain, failed, spend=None, need=None):
    """The next usable route after `failed` in `chain` (an ordered list from choose), or None when none is left. A
    route on a login at its spend cap is skipped, and so is any entry for the same (provider, account) as `failed`: a
    second route on the login that just failed is not a failover. `failed` is a route or a (provider, account) key; when
    it is not in the chain, the first usable route is returned."""
    _check_routes(chain, spend)
    spend = _spend_by_login(spend)
    caps = _caps(chain)
    want = key(failed) if isinstance(failed, dict) else _login(*tuple(failed))
    start = next((i + 1 for i, r in enumerate(chain) if key(r) == want), 0)
    for r in chain[start:]:
        if key(r) != want and _usable(r, spend, caps, need):
            return r
    return None
