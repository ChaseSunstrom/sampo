"""T-5289 (T-4333, inventories as tests): every place in plugin/lib that sends a prompt to a model, or starts a CLI with its
prompt flag (claude, gemini, cursor-agent, agy: `-p` or `--print`), is listed in SITES by (file, function) with the reason
it sends one. The scan walks every module's AST and counts:
  - a reference (a call or a bare name) to any models entry that reaches a transport (a closure over SEEDS in models.py),
    through the import spellings the repo uses: `from sampo import models as m`, `import sampo.models`, `import sampo` then
    `sampo.models.x`, `from sampo.models import complete as say`, `import fmmodels` (the old path), `from .models import`;
  - a list or tuple literal headed by one of those CLIs (its name or its basename, or a starred or call head such as
    `*claude_cmd()`) that carries the prompt flag: the argv is the same whether bound to a name or passed inline.
Keys are "file::Class.function" (the innermost def, qualified by its class). Every call inside a listed function is the
same site, so the reason covers the function; a new function fails until it is listed.

Not followed, by design: dynamic imports (`__import__("sampo.models")`, `importlib.import_module`; none reach models today),
an argv assembled by `+` or `.append` from a head that has no prompt flag, and a shell string. models.py is the transport and
is not scanned: its callers are the sites, and the network and process calls inside it are classified by NOT_SENDING.
The embedding entries count too: they send texts to a model. The negative controls build synthetic trees in a temp folder,
so each spelling is pinned, not only today's tree."""
import ast
import functools
import glob
import os
import re
import shutil
import tempfile
import unittest

import helpers  # noqa: F401  (plugin/lib on sys.path)

LIB = os.path.join(helpers.PLUGIN, "lib")
MODELS = os.path.join(LIB, "sampo", "models.py")
# the functions in models.py that write to the network or start a process; every entry is one that reaches one of them
SEEDS = ("_post", "_send", "_key_opener", "_open_probe", "_cli_call", "_cli_answer")
MODEL_MODULES = ("sampo.models", "fmmodels")  # fmmodels: the old import path, kept as an alias of sampo.models
CLI_HEADS = ("claude", "gemini", "cursor-agent", "agy")  # the CLIs session.py and the headless runs start with a prompt flag
PROMPT_FLAGS = ("-p", "--print", "--prompt")  # claude and cursor-agent; gemini's --prompt
# models.py functions that open a socket or start a process but send no prompt (a GET of a local server's model list, an
# `ollama create` of a context variant): listed so a new one is classified, not silently a non-sender
NOT_SENDING = {
    "_serve_foreground": "explicit loopback llama-server with local GGUF and numeric options, stdin closed and no prompt",
    "_show_quant": "reads the local model's quantization level by name",
    "quant_variant": "creates an Ollama quantization variant from the local model file",
    "_probe": "a GET of a local server's model list, no prompt",
    "_tags": "a GET of a local server's model tags, no prompt",
    "_served_file": "a GET of a loopback llama.cpp server's /props for the model file it serves, no prompt",
    "_ollama_ps": "a GET of the local server's loaded models, no prompt",
    "_local_context": "a GET of a local model's served context, no prompt",
    "served_context": "a GET of a local Ollama server's /api/ps and /api/show, no prompt",
    "context_variant": "ollama create of a context variant from a Modelfile, no prompt",
    "_props_context": "a GET of a loopback llama.cpp server's /props for its served context size, no prompt",
    "lan_gate": "a GET of the user's own openai-kind server's model list, one probe per TTL to see whether it is up, no prompt",
}
NET_PRIMITIVES = ("urlopen", "HTTPConnection", "HTTPSConnection", "Popen", "check_output", "check_call", "call", "run",
                  "getoutput", "getstatusoutput", "system", "create_connection")  # matched by name on any base
NET_MODULES = ("subprocess", "os", "socket", "urllib.request", "http.client")  # from-imports of these are aliased back
NET_OPENERS = ("_OPENER", "_LOCAL_OPENER")  # .open on these is a network call
# Reviewed model metadata requests. The helper shares the pinned opener with inference. Classify
# these specific calls as network operations without granting an exemption to other callers or transports.
METADATA_PROBES = {"_show_quant", "_probe", "_tags", "_ollama_ps", "_local_context",
                   "served_context", "_props_context", "lan_gate"}

# outside models.py: a function that reaches the shared opener and sends no prompt, with what it sends. It is no site, and
# test_what_sends_no_prompt_sends_no_body holds each to a request with no body
NO_PROMPT = {
    "sampo/serverpool.py::_status": "a GET of the user's own model server, to see that it answers before a worker goes there",
}

# key "file::function" (relative to plugin/lib) -> why it sends a prompt. The model is the one the user configured
# (profile, backend or claude's --model); a host is named by its profile, never by its address.
SITES = {
    "sampo/ahead.py::_ask": "ahead's guess of the user's next ask, on the local profile the user set",
    "sampo/ahead.py::_said": "ahead checks a predicted message against the reply, on the same local profile",
    "sampo/auditrun.py::_argv": "the audit reviewer: claude -p on the model the audit configures",
    "sampo/autopsy.py::default_ask": "a failed agent run's launch prompt and nearby actions, redacted and clipped, on the configured default profile",
    "sampo/backlog.py::run": "asks the selected backlog model for decisions on overdue tasks",
    "sampo/bench.py::_turn": "a bench's headless claude turn, on the model the bench run names",
    "sampo/bench_swe.py::agent_bare": "the SWE-bench control: the model alone, on the profile the bench run chose",
    "sampo/benchtb.py::bare_agent": "the terminal-bench control: the model alone, on the profile the bench run chose",
    "sampo/benchtb.py::agent": "the terminal-bench agent loop (Smith) on the profile the bench run chose",
    "sampo/blocked.py::_ask": "a blocked task's decision: models.decide over the user's configured backends",
    "sampo/carddiff.py::write": "an explicitly named local code model receives only a card specification",
    "sampo/callcards.py::_ask_until": "the card prompt and any correction go to an eligible local model within the shared deadline",
    "sampo/callcards.py::_answering": "picks the first configured profile that answers a one-line probe",
    "sampo/capclass.py::run": "a capture's class asked of the user's own and loopback backends (models.decide), one call on a thread under the deadline",
    "sampo/cli.py::_scan_local": "opt-in audit of screened changed functions on the selected keyless, unpriced loopback code profile",
    "sampo/critic.py::_argv": "requests an independent design review from the selected Claude model",
    "sampo/eco.py::_sweep_call": "asks the selected sweep backend to assess a batch of inbox items",
    "sampo/examhard.py::_smith_arm": "the hard exam's local arm is asked 'is it done?' on the profile the run names, after the claude gate",
    "sampo/foresight.py::local_predict": "the next-request guess, on the user's configured local model",
    "sampo/hooks.py::ask": "the veto judge's one short call, on the user's configured model",
    "sampo/hunkmerge.py::Run.propose": "the opt-in local fix profile proposes an ordering of one Python conflict with a bounded title and nearby lines",
    "sampo/wishmerge.py::ask": "the user's own local model joins one small Python clash beside the merge, for the record only",
    "sampo/ideas.py::child_cmd": "an ideas lens: claude -p on the model the ideas run names",
    "sampo/implied.py::ask": "what a message or a done claim leaves out, on the user's local model, loopback only for a sensitive project",
    "sampo/kalevala.py::session_argv": "a tower's step session: claude -p on the user's configured model",
    "sampo/lanepilot.py::_judge_advice": "the configured local judge advises on eligible findings and their diff before independent review",
    "sampo/lanepilot.py::_local_fix": "the configured local fixer proposes one replacement from a checked source excerpt and a redacted finding",
    "sampo/lanepilot.py::headless_argv": "the one headless claude argv of the fix session and a relaunched builder (T-6393): claude -p on the prompt the caller builds",
    "sampo/lanepilot.py::judge_declines": "the decline judge: claude -p as a read-only reviewer on the haiku model, one verdict line per finding",
    "sampo/lanes.py::_classify": "finding texts classified by the user's configured local model in one batch",
    "sampo/louhi_pipeline.py::Pipeline.__init__": "the pipeline's default ask: models.systemone on the profile the caller gives, the user's configured ones",
    "sampo/louhi_pipeline.py::_rerank_call": "one rerank call to the user's own openai-kind profile: the query and the documents, the profile's checks applied",
    "sampo/louhi.py::_author_reply": "exam templates and tests go to the selected unmetered local author or the project's authorized Claude child",
    "sampo/louhi.py::_smith_findings":"Smith's words turned into findings: one tool-less call on the arm's own profile",
    "sampo/louhi.py::_retrieval_vectors": "task texts embedded for retrieval on the configured embedding profile",
    "sampo/louhi.py::_bench_decide": "the decision bench: systemone on the profile being measured",
    "sampo/louhi.py::_bench_embed": "the embedding bench: each brief embedded on the profile being measured",
    "sampo/louhi.py::make": "a decision backend as a contestant: systemone on the configured profile",
    "sampo/mcp.py::_call": "an MCP tool call's decide step over the user's configured backends",
    "sampo/moonscale.py::_ask": "a review ask: the local model first, else the user's configured cheap profile",
    "sampo/moonscale.py::_up": "checks availability with a model-list GET through the shared metadata transport",
    "sampo/moonscale.py::_embed": "texts embedded on the configured embedding profile for the moonscale vectors",
    # T-4251: these ask models.parallel_width how many calls may run side by side
    "sampo/cardauthor.py::_workers": "the server width probe (parallel_width): a fixed synthetic prompt to the user's own unpriced loopback server, before card drafts",
    "sampo/moonscale.py::_endpoints": "the server width probe (parallel_width): a fixed synthetic prompt to the user's own unpriced loopback server, before the generation workers start",
    "sampo/moonscale.py::_judged": "the server width probe (parallel_width): a fixed synthetic prompt to the user's own unpriced loopback server, before the judge workers start",
    "sampo/smallcards.py::grow": "the server width probe (parallel_width): a fixed synthetic prompt to the user's own unpriced loopback server, before card calls run side by side",
    "sampo/smallcards.py::write_examples": "the server width probe (parallel_width): a fixed synthetic prompt to the user's own unpriced loopback server, before example calls run side by side",
    "sampo/serve.py::_run_with_resources": "a fresh direct worker may get the note its earlier session left at its soft deadline, added to its existing prompt",
    "sampo/night.py::tick": "the night pass's shadow decisions over the user's configured backends",
    "sampo/outsideeyes.py::ask": "asks the optional local model about observed backlog and progress",
    "sampo/pilotsig.py::_headless": "a pilot run: claude -p as the lane's agent, on the user's configured model",
    "sampo/place.py::place_capture": "where a new capture lands: decide over the user's configured backends",
    "sampo/playbooks.py::ask": "a playbook eval: complete on the user's configured profile, or a child session",
    "sampo/regen.py::ask": "regen's model answer, on the configured local profile",
    "sampo/rerank.py::run": "scores open tasks in batches on the configured ranking profile",
    "sampo/research.py::_child": "a research child: claude -p on the model the research run names, read-only tools",
    "sampo/retrieval.py::default_embedder": "embeds retrieval queries and documents with the selected embedding model",
    "sampo/selfaware.py::_judge": "the self-aware judge: a parsed JSON ask on the configured profile, cached by its hash",
    "sampo/selfaware.py::ask": "the self-aware ask, on the configured profile",
    "sampo/serve.py::_claude_cmd": "the serve's headless claude -p run, on the model the user configured",
    "sampo/serve.py::_session_cmd": "an opt-in serial resume asks the worker to prove the next same-scope task independently",
    "sampo/serve.py::_runner_fix": "a fresh direct worker may receive one bounded reference to a verified fix in its existing prompt",
    "sampo/serve.py::_record_builder_spawn": "recognizes a direct worker argv after launch to record model usage, without editing or resending its prompt",
    "sampo/serve.py::_direct_plan": "asks the named local planner for a tool-free plan",
    "sampo/workers.py::agent_argv": "sampo workers agent: one headless Claude run on a node the owner opened to agents. A fixed argv, the redacted "
                                    "brief on stdin, file tools only; never for a sensitive, unknown or paused project",
    "sampo/serve.py::plan_worker_argv": "asks the selected Claude worker to plan a queued task",
    "sampo/shadow.py::probe_state": "checks the selected server's availability by a model-list GET through the pinned transport",
    "sampo/shadow.py::served_model": "reads the first served model label through the pinned model-list transport",
    "sampo/session.py::argv": "a session's claude -p argv, on the user's configured model",
    "sampo/sealed.py::ask": "each turn of a sealed run and of the lead, art and review exams, on the profile named by the user or the exam",
    "sampo/smith.py::_paid_call": "each model call of a Smith run (its turns and its extra draws), on the arm's own profile, once every spend cap lets it",
    "sampo/smaller.py::_probe": "fixed synthetic counting prompt under an exclusive local GPU lease, no project inputs",
    "sampo/smith.py::probe": "a model scored on the probe set: complete on the profile being probed",
    "sampo/turnreview.py::ask": "reviews a clipped turn diff on the configured model when enabled",
    "sampo/wardhead.py::embed": "the attack pass's texts embedded on the configured profile, 16 at a time",
    "sampo/wardhead.py::gen": "the attack generator: one complete call on the run's profile for a family of attacks",
    "sampo/wardhead.py::score_text": "one text embedded on the model's embedding profile and scored by its classifier",
    "sampo/steermeter.py::_ask":"the steer meter's one model reply on the configured profile, one retry",
    "sampo/steermeter.py::_ask_fold": "the steer meter's fold call on the configured profile, one retry",
    "sampo/steermeter.py::_sweep_reply": "the steer meter's sweep verdict on the configured profile, one retry on a reply with no known verdict",
    "sampo/workset.py::_selected": "asks the selected local explorer for relevant files, symbols and checks",
    "sampo/localruns.py::warm": "the warm-up of a local profile: one token to the configured profile, run detached (T-6096)",
}


def senders(models_src):
    """The models.py functions that reach a transport: SEEDS and every function whose body calls one of them, closed."""
    tree = ast.parse(models_src)
    body = {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    calls = {name: {n.func.id for n in ast.walk(f) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
             for name, f in body.items()}
    for name in METADATA_PROBES & calls.keys():
        calls[name].discard("_open_probe")
    reach = {s for s in SEEDS if s in body}
    grew = True
    while grew:
        grew = False
        for name, cs in calls.items():
            if name not in reach and cs & reach:
                reach.add(name)
                grew = True
    return reach


def _scopes(tree):
    """Yield (node, label) for every node: the label is the innermost def, qualified by its innermost class."""
    def walk(node, fn, cls):
        for child in ast.iter_child_nodes(node):
            f2, c2 = fn, cls
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                f2 = child.name
            elif isinstance(child, ast.ClassDef):
                c2 = child.name
            yield child, (f"{c2}.{f2}" if c2 else f2)
            yield from walk(child, f2, c2)
    yield from walk(tree, "<module>", None)


def _dotted(node):
    """'a.b.c' for a Name or an Attribute chain on one, else None."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = _dotted(node.value)
        return f"{base}.{node.attr}" if base else None
    return None


def _bindings(tree, entries):
    """(dotted names that are the models module, {local name: models entry}) for one module's imports."""
    mods, names = set(), {}
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom):
            mod = n.module or ""
            if (n.level == 0 and mod in MODEL_MODULES) or (n.level == 1 and mod == "models"):
                names.update({a.asname or a.name: a.name for a in n.names if a.name in entries})
            if (n.level == 0 and mod == "sampo") or (n.level >= 1 and not n.module):  # from sampo import models
                mods.update(a.asname or a.name for a in n.names if a.name == "models")
        elif isinstance(n, ast.Import):
            mods.update(a.asname or a.name for a in n.names if a.name in MODEL_MODULES)
            if any(a.name == "sampo" and not a.asname for a in n.names):  # import sampo, then sampo.models.complete
                mods.add("sampo.models")
    return mods, names


def _cli_argv(node):
    """A list or tuple literal headed by one of CLI_HEADS (its name or basename; or a starred or call head that names one,
    such as *claude_cmd() or shutil.which("claude")) that carries a prompt flag."""
    if not isinstance(node, (ast.List, ast.Tuple)) or not node.elts:
        return False
    head = node.elts[0]
    if isinstance(head, ast.Constant):
        is_cli = isinstance(head.value, str) and os.path.basename(head.value) in CLI_HEADS
    else:
        text = ast.unparse(head)
        is_cli = any(h in text for h in CLI_HEADS)
    return is_cli and any(isinstance(e, ast.Constant) and e.value in PROMPT_FLAGS for e in node.elts[1:])


def net_functions(models_src):
    """The top-level models.py functions that open a socket or start a process (a call on urlopen, HTTPConnection, Popen,
    check_output, _OPENER.open, _LOCAL_OPENER.open or subprocess.run)."""
    tree = ast.parse(models_src)
    alias = {}  # a from-import of a process or socket call, under its local name
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and (n.module or "") in NET_MODULES:
            alias.update({a.asname or a.name: a.name for a in n.names if a.name in NET_PRIMITIVES})
    out = set()
    for f in tree.body:
        if not isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for n in ast.walk(f):
            if not isinstance(n, ast.Call):
                continue
            fx = n.func
            if isinstance(fx, ast.Attribute):
                hit = fx.attr in NET_PRIMITIVES or (fx.attr == "open" and _dotted(fx.value) in NET_OPENERS)
            elif isinstance(fx, ast.Name):
                hit = fx.id in alias or fx.id == "_open_probe"
            else:
                hit = False
            if hit:
                out.add(f.name)
    return out


def sites(root, entries):
    """{"file::label"} that sends a prompt, for every .py under root (file paths relative to root)."""
    found = set()
    for path in glob.glob(os.path.join(root, "**", "*.py"), recursive=True):
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read(), filename=rel)
        mods, names = _bindings(tree, entries)
        for node, label in _scopes(tree):
            # A worker may edit the prompt in a previously constructed argv.
            if isinstance(node, ast.Call) and (_dotted(node.func) or "").rpartition(".")[2] == "_direct_prompt":
                hit = True
            elif isinstance(node, ast.Attribute):
                hit = _dotted(node.value) in mods and node.attr in entries
            elif isinstance(node, ast.Name):
                hit = node.id in names
            elif isinstance(node, (ast.List, ast.Tuple)):
                hit = _cli_argv(node)
            else:
                hit = False
            if hit:
                found.add(f"{rel}::{label}")
    return found


def problems(found, listed):
    """(sites not listed, listed sites that are gone), sorted."""
    return sorted(found - set(listed)), sorted(set(listed) - found)


@functools.lru_cache(maxsize=None)
def _scanned():
    """The scan of plugin/lib as it is (read once per process: the tests share it)."""
    with open(MODELS, encoding="utf-8") as f:
        entries = senders(f.read())
    return frozenset(sites(LIB, entries)), frozenset(entries)


def real_sites():
    """The scan's sites without the reviewed ones that send no prompt."""
    found, entries = _scanned()
    return found - NO_PROMPT.keys(), entries


def bodies(src, name):
    """The lines of the function `name` where a request is given a body or a method of its own, or a word of a prompt call."""
    f = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)
    calls = [(n, n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")) for n in ast.walk(f) if isinstance(n, ast.Call)]
    made = [n for n, called in calls if called == "Request"]
    return sorted({n.lineno for n in made if len(n.args) != 1 or {k.arg for k in n.keywords} - {"headers"}}
                  | {n.lineno for n, _ in calls for k in n.keywords if k.arg in ("data", "body", "prompt", "messages")}
                  | ({f.lineno} if not made else set()))


class PromptSiteInventory(unittest.TestCase):
    # Three tests share real_sites()'s full-library scan. Synthetic checks still build independent fixtures.
    run_whole = True

    def assertInventory(self, found, listed):
        new, stale = problems(found, listed)
        self.assertEqual(new, [], f"a new model prompt site, list it in SITES with its reason: {new}")
        self.assertEqual(stale, [], f"a SITES entry no longer sends a prompt, remove it: {stale}")

    def test_seeds_are_in_models(self):
        with open(MODELS, encoding="utf-8") as f:
            defined = {n.name for n in ast.parse(f.read()).body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        self.assertEqual([s for s in SEEDS if s not in defined], [], "a seed is gone from models.py: update SEEDS")

    def test_entries_include_complete_and_embed(self):
        _, entries = real_sites()
        self.assertTrue({"complete", "embed", "planner_reply", "_cli_fallback"} <= entries, sorted(entries))

    def test_every_site_is_listed_and_none_is_stale(self):
        found, _ = real_sites()
        self.assertInventory(found, SITES)

    def test_what_sends_no_prompt_sends_no_body(self):
        found, _ = _scanned()
        self.assertEqual(sorted(NO_PROMPT.keys() - found), [], "it reaches no transport any more: remove it from NO_PROMPT")
        self.assertEqual(sorted(NO_PROMPT.keys() & SITES.keys()), [], "a site sends a prompt or it does not")
        for key, why in NO_PROMPT.items():
            path, _, name = key.partition("::")
            with open(os.path.join(LIB, path), encoding="utf-8") as f:
                self.assertEqual(bodies(f.read(), name.rpartition(".")[2]), [], f"{key} gives its request a body: it is a site, or say why not")
            self.assertGreaterEqual(len(why.split()), 4, key)
        for call in ("Request(u, d)", "Request(u, data=d)", "Request(u, method='POST')", "Request(u), data=d"):
            self.assertTrue(bodies(f"def f(u, d):\n    return send({call})\n", "f"), call)
        self.assertTrue(bodies("def f(u):\n    return complete(u)\n", "f"), "no request of its own to judge")
        self.assertEqual(bodies("def f(u, h):\n    return send(Request(u, headers=h), timeout=3)\n", "f"), [])

    def test_every_network_or_process_function_in_models_is_classified(self):
        with open(MODELS, encoding="utf-8") as f:
            src = f.read()
        net = net_functions(src)
        self.assertEqual({f.name for f in ast.parse(src).body if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))
                          and any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                                  and n.func.id == "_open_probe" for n in ast.walk(f))}, METADATA_PROBES)
        self.assertTrue(METADATA_PROBES <= NOT_SENDING.keys())
        senders_now = senders(src)
        unclassified = sorted(net - senders_now - set(NOT_SENDING))
        self.assertEqual(unclassified, [], "a models.py function opens a socket or runs a process and sends no listed prompt: "
                                           "add it to NOT_SENDING with its reason, or route it through the transport")
        self.assertEqual(sorted(set(NOT_SENDING) - net), [], "a NOT_SENDING entry no longer touches the network: remove it")
        self.assertEqual(sorted(set(NOT_SENDING) & senders_now), [], "a NOT_SENDING entry now sends: list its callers")

    def test_every_reason_is_stated_without_an_address(self):
        for key, why in SITES.items():
            self.assertGreaterEqual(len(why.split()), 4, f"{key}: a reason says what it sends and on which model")
            self.assertIsNone(re.search(r"https?://|\d+\.\d+\.\d+\.\d+|localhost", why), key)

    def test_stale_entry_fails_the_same_check(self):
        found, _ = real_sites()
        listed = dict(SITES, **{"sampo/gone.py::nothing": "removed in a later change, it sent a prompt once"})
        new, stale = problems(found, listed)
        self.assertEqual(new, [])
        self.assertEqual(stale, ["sampo/gone.py::nothing"])
        with self.assertRaises(AssertionError) as cm:
            self.assertInventory(found, listed)
        self.assertIn("sampo/gone.py::nothing", str(cm.exception))

    def test_new_keyed_transport_use_is_a_prompt_site(self):
        self._synthetic("sampo/new_site.py", (
            "from sampo import models as m\n"
            "def fresh(pin, req):\n"
            "    return m._key_opener(pin).open(req)\n"), "sampo/new_site.py::fresh")

    def test_a_probe_uses_the_transport_but_only_known_metadata_calls_are_exempt(self):
        src = ("def _key_opener(pin): pass\n"
               "def _open_probe(req, timeout): return _key_opener(pin).open(req)\n"
               "def _tags(url): return _open_probe(url, 1)\n"
               "def fresh(req): return _open_probe(req, 1)\n"
               "def _local_context(req): return _open_probe(req, 1) or _key_opener(pin).open(req)\n")
        self.assertEqual(senders(src), {"_key_opener", "_open_probe", "fresh", "_local_context"})
        self.assertTrue({"_tags", "fresh", "_local_context"} <= net_functions(src))
        self._synthetic("sampo/new_site.py", (
            "from sampo.models import _open_probe as ask\n"
            "def fresh(req): return ask(req, 1)\n"), "sampo/new_site.py::fresh")

    def test_new_models_complete_through_an_alias_is_caught(self):
        self._synthetic("sampo/new_site.py", (
            "from sampo import models as m\n"
            "class Chat:\n"
            "    def fresh(self, p, msgs):\n"
            "        return m.complete(p, msgs, max_tokens=8)\n"), "sampo/new_site.py::Chat.fresh")

    def test_new_models_complete_through_a_dotted_import_is_caught(self):
        self._synthetic("sampo/dotted.py", (
            "import sampo.models\n"
            "def chat(p, msgs):\n"
            "    return sampo.models.complete(p, msgs)\n"), "sampo/dotted.py::chat")

    def test_a_bare_reference_to_complete_is_caught(self):
        self._synthetic("sampo/ref.py", (
            "from sampo.models import complete as say\n"
            "def pick():\n"
            "    fn = say\n"
            "    return fn\n"), "sampo/ref.py::pick")

    def test_edit_of_existing_worker_prompt_is_caught(self):
        self._synthetic("sampo/edit.py", (
            "def edit(cmd):\n"
            "    if _direct_prompt(cmd): cmd[2] += ' hint'\n"), "sampo/edit.py::edit")

    def test_new_claude_argv_bound_to_a_name_is_caught(self):
        self._synthetic("sampo/new_argv.py", (
            "import subprocess\n"
            "def go(model, prompt):\n"
            "    argv = ['claude', '-p', prompt, '--model', model]\n"
            "    return subprocess.run(argv, capture_output=True)\n"), "sampo/new_argv.py::go")

    def test_starred_claude_argv_is_caught(self):
        self._synthetic("sampo/starred.py", (
            "import subprocess\n"
            "def headless(prompt):\n"
            "    argv = [*claude_cmd(), '-p', prompt, '--agent', 'x']\n"
            "    return subprocess.run(argv)\n"), "sampo/starred.py::headless")

    def test_print_flag_is_caught(self):
        self._synthetic("sampo/printer.py", (
            "def run(prompt):\n"
            "    return ['claude', '--print', prompt]\n"), "sampo/printer.py::run")

    def test_a_plain_list_is_not_a_site(self):
        self.assertEqual(self._scan("sampo/plain.py", "def f(x):\n    return ['git', '-p', x]\n"), set())

    def test_claude_argv_inside_models_is_caught(self):
        self._synthetic("sampo/models.py", (
            "import subprocess\n"
            "def fallback(prompt):\n"
            "    return subprocess.run(['claude', '-p', prompt], capture_output=True)\n"), "sampo/models.py::fallback")

    def test_gemini_prompt_flag_is_caught(self):
        self._synthetic("sampo/gem.py", (
            "import subprocess\n"
            "def ask(p):\n"
            "    return subprocess.run(['gemini', '--prompt', p])\n"), "sampo/gem.py::ask")

    def test_an_aliased_process_call_is_classified(self):
        self.assertEqual(net_functions("import subprocess as sp\ndef probe():\n    return sp.call(['ollama', 'list'])\n"),
                         {"probe"})

    def test_a_from_imported_process_call_is_classified(self):
        self.assertEqual(net_functions("from subprocess import run as go\ndef probe():\n    return go(['ollama', 'list'])\n"),
                         {"probe"})

    def _scan(self, rel, source):
        tmp = tempfile.mkdtemp(prefix="fmtest-inventory-")
        try:
            path = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(source)
            with open(MODELS, encoding="utf-8") as f:
                entries = senders(f.read())
            return sites(tmp, entries)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def _synthetic(self, rel, source, key):
        found = self._scan(rel, source)
        self.assertIn(key, found)
        with self.assertRaises(AssertionError) as cm:
            self.assertInventory(found, SITES)
        self.assertIn(key, str(cm.exception), "the failure must name the new site")


if __name__ == "__main__":
    unittest.main()
