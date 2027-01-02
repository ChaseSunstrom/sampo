"""T-5016 (a slice of T-4322): `sampo wired` lists the public functions in plugin/lib/sampo that no verb and no hook reaches,
as file:line rows. A static ast scan over a temp plugin tree: a function counts as wired when a chain of references (a name, a
module attribute, a lazy("sampo.x", "cmd_y") pair, a from-import) leads to it from cli.main, a hook or bin script, or a module's
`__main__` block; tests never count as callers. No test runs a model or the network."""
import json
import os
import subprocess
import tempfile
import unittest

from helpers import PLUGIN, SampoTestCase

from sampo import wired

FILES = {
    "lib/sampo/cli.py": (
        "def lazy(module, func):\n"
        "    def run(args):\n"
        "        return None\n"
        "    return run\n"
        "\n"
        "def cmd_help(args):\n"
        "    return 1\n"
        "\n"
        "def main(argv=None):\n"
        "    from sampo import util\n"
        "    add('run', lazy('sampo.feat', 'cmd_x'))\n"
        "    add('help', cmd_help)\n"
        "    util.helper()\n"
        "    add('t', TABLE['t'])\n"
    ),
    "lib/sampo/feat.py": (
        "from sampo import util as u\n"
        "\n"
        "TABLE = {'k': table_target}\n"
        "\n"
        "def cmd_x(args):\n"
        "    return _inner() + u.second()\n"
        "\n"
        "def _inner():\n"
        "    return used()\n"
        "\n"
        "def used():\n"
        "    return 1\n"
        "\n"
        "def table_target():\n"
        "    return 2\n"
        "\n"
        "def cmd_nobody(args):\n"
        "    return 3\n"
        "\n"
        "def orphan():\n"
        "    return 4\n"
        "\n"
        "def chain_a():\n"
        "    return chain_b()\n"
        "\n"
        "def chain_b():\n"
        "    return 5\n"
        "\n"
        "def _private_unused():\n"
        "    return 6\n"
        "\n"
        "class Box:\n"
        "    def method(self):\n"
        "        return by_method()\n"
        "\n"
        "def by_method():\n"
        "    return 7\n"
        "\n"
        "def made_by_class():\n"
        "    return Box()\n"
    ),
    "lib/sampo/util.py": (
        "def helper():\n"
        "    return 1\n"
        "\n"
        "def second():\n"
        "    return 2\n"
        "\n"
        "def other_unused():\n"
        "    return 3\n"
        "\n"
        "def tool():\n"
        "    return 4\n"
        "\n"
        "if __name__ == '__main__':\n"
        "    tool()\n"
    ),
    "lib/sampo/hooks.py": (
        "def run(event):\n"
        "    return _go()\n"
        "\n"
        "def _go():\n"
        "    return shipped()\n"
        "\n"
        "def shipped():\n"
        "    return 1\n"
        "\n"
        "def hook_dead():\n"
        "    return 2\n"
    ),
    "hooks/hook": (
        "#!/usr/bin/env python3\n"
        "from sampo import hooks\n"
        "import sampo.util\n"
        "hooks.run('Stop')\n"
        "sampo.util.second()\n"
    ),
    "bin/sampo": (
        "#!/usr/bin/env python3\n"
        "from sampo import cli\n"
        "cli.main()\n"
    ),
    "tests/test_x.py": (
        "from sampo import feat, util\n"
        "feat.orphan()\n"
        "util.other_unused()\n"
        "feat.cmd_nobody(None)\n"
    ),
    "lib/fmfeat.py": (
        '"""Old import path, kept for two releases (T-2742): the module is sampo.feat."""\n'
        "import sys\nimport sampo.feat\nsys.modules[__name__] = sys.modules[\"sampo.feat\"]\n"
    ),
}


def build(root, files=FILES):
    for rel, text in files.items():
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)


class Wired(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.plugin = os.path.join(os.path.realpath(self._tmp.name), "plugin")  # a repo root above it, as in the real tree
        build(self.plugin)

    def rows(self):
        return {(r["module"], r["name"]): r for r in wired.scan(self.plugin)}

    def names(self):
        return sorted(f"{m}.{n}" for m, n in self.rows())

    def test_command_strings_need_one_walk_and_exclude_only_help_and_bare_literals(self):
        import ast
        from unittest import mock
        tree = ast.parse(
            '"fm docstring"\n'
            'START_HERE = {"x": "fm start"}\n'
            'task_help = build("fm example")\n'
            'add("fm command", help=call("fm hidden"), description="fm example", epilog="fm hidden")\n'
            'def run(x="fm default"):\n'
            '    "fm docstring"\n'
            '    return {"key": ["fm nested", run("fm argument")]}\n')
        with mock.patch.object(ast, "walk", wraps=ast.walk) as walk:
            self.assertEqual(wired._named(wired._code_texts([tree.body])), {"command", "default", "nested", "argument"})
        self.assertLessEqual(walk.call_count, len(tree.body), "the command census rewalked the same code")

    def test_a_git_authors_name_is_no_command(self):  # T-13964 (T-6461)
        import ast
        tree = ast.parse('git(["git", "config", "user.name", "fm demo"])\n'
                         'git(work, "-c", "user.name=sampo tour", "commit", "--author", "fm bench <a@b>")\n'
                         'run(["git", "commit", "--author=fm fix <x@y>"], hint="fm next")\n'
                         'say("user.name is unset: run fm setup", "fm doctor")\n')
        self.assertEqual(wired._named(wired._code_texts([tree.body])), {"next", "setup", "doctor"})

    def test_scan_restores_collection_on_exception_and_respects_the_callers_setting(self):
        import gc
        from unittest import mock
        initial = gc.isenabled()
        try:
            for enabled, threads in ((True, 1), (False, 1), (True, 2)):
                (gc.enable if enabled else gc.disable)()
                seen = []

                def broken(path):
                    seen.append(gc.isenabled())
                    raise RuntimeError("failed parse")

                with mock.patch("threading.active_count", return_value=threads), mock.patch.object(wired, "_read2", broken):
                    with self.assertRaisesRegex(RuntimeError, "failed parse"):
                        wired.scan(self.plugin)
                self.assertEqual(gc.isenabled(), enabled)
                self.assertEqual(seen, [enabled and threads > 1])

            disable = gc.disable

            def interrupted():
                disable()
                raise KeyboardInterrupt

            gc.enable()
            with mock.patch("threading.active_count", return_value=1), mock.patch.object(gc, "disable", interrupted), \
                    self.assertRaises(KeyboardInterrupt):
                wired.scan(self.plugin)
            self.assertTrue(gc.isenabled())
        finally:
            (gc.enable if initial else gc.disable)()

    def test_faster_children_preserve_reference_order_and_missing_ast_fields(self):
        import ast
        from unittest import mock
        build(self.plugin, {"lib/sampo/core_example.py":
                            "from sampo import feat, util\n"
                            "def inner(m, *, param):\n    return m.orphan()\n"
                            "def check(it):\n    global test\n    if it[0] != 0:\n"
                            "        data = {**it, 'values': [inner(feat, param=1), inner(util, param=2)]}\n"
                            "        return data['values'] + list((util.tool(), {feat.cmd_nobody()}))\n"
                            "    return\n"})
        fast = wired._scan(self.plugin)
        with mock.patch.object(wired, "_extend_children", lambda todo, n: todo.extend(ast.iter_child_nodes(n))):
            self.assertEqual(fast, wired._scan(self.plugin))

    def test_unwired_functions_listed_wired_ones_not(self):
        got = self.names()
        for gone in ("feat.orphan", "feat.cmd_nobody", "feat.chain_a", "feat.chain_b", "util.other_unused", "hooks.hook_dead",
                     "cli.cmd_help"):
            self.assertIn(gone, got)
        for kept in ("cli.main", "feat.cmd_x", "feat.used", "feat.table_target", "util.helper",
                     "util.second", "util.tool", "hooks.run", "hooks.shipped", "cli.lazy"):
            self.assertNotIn(kept, got, f"{kept} is reached from the run verb or a hook")

    def test_census_indexes_each_unchanged_module_once_and_still_rechecks_changed_verbs(self):
        from unittest import mock
        indexed = []
        original = wired.Graph._index

        def record(graph, key, tree):
            indexed.append(key)
            return original(graph, key, tree)

        with mock.patch.object(wired.Graph, "_index", record):
            rows = self.rows()
        self.assertEqual(rows[("cli", "cmd_help")]["reach"], "opt-in")
        self.assertEqual(rows[("feat", "orphan")]["reach"], "none")
        self.assertEqual(indexed.count("feat"), 1)
        self.assertEqual(indexed.count("cli"), 2)

    def test_census_releases_indexed_bodies_as_it_advances(self):
        import weakref
        from unittest import mock
        build(self.plugin, {f"lib/sampo/part{i}.py": "def f(): pass\ndef g(): f()\n" for i in range(12)})
        original = wired.Graph._index
        refs, peaks = [], []

        def record(graph, key, tree):
            if key.startswith("part"):
                refs.append(weakref.ref(tree.body[0]))
                peaks.append(sum(ref() is not None for ref in refs))
            original(graph, key, tree)

        with mock.patch.object(wired.Graph, "_index", record):
            rows, skipped, status = wired._scan(self.plugin)
        self.assertFalse(skipped)
        self.assertEqual(len(refs), 12)
        self.assertLessEqual(max(peaks), 2, "the census retained bodies across unrelated modules")
        self.assertEqual(status["part4", "f"], "none")

    def test_compact_edges_follow_reexports_observer_flags_and_reachable_words(self):
        build(self.plugin, {
            "lib/sampo/cli.py":
                "def main():\n"
                "    add('run', lazy('sampo.aaa', 'go'))\n"
                "    s = add('report', lazy('sampo.zzz', 'report'))\n"
                "    s.add_argument('--sync', action='store_true')\n"
                "    add('opt', lazy('sampo.zzz', 'manual'))\n"
                "    add('hidden', lazy('sampo.zzz', 'other'))\n",
            "lib/sampo/aaa.py":
                "from sampo import core as c\nfrom sampo.bridge import exposed\n"
                "def go():\n    c.schedule_observer(p, 'job', 60, 'report', '--sync')\n    exposed()\n",
            "lib/sampo/core.py": "def schedule_observer(*args): pass\n",
            "lib/sampo/bridge.py": "from sampo.zzz import function as exposed\n",
            "lib/sampo/zzz.py":
                "def function(): pass\n"
                "def report(args):\n    if getattr(args, 'sync', False):\n        worker()\n    manual()\n"
                "def manual(): print('sampo hidden')\ndef worker(): pass\ndef other(): pass\n"
                "if __name__ == '__main__':\n    print('sampo opt')\n",
        })
        for census in (True, False):
            rows, skipped, status = wired._scan(self.plugin, census=census)
            self.assertFalse(skipped)
            self.assertEqual(status["zzz", "function"], "wired")
            self.assertEqual(status["zzz", "worker"], "wired")
            self.assertEqual(status["zzz", "manual"], "opt-in" if census else "unknown")
            if census:
                verbs = {r["name"] for r in rows if r["kind"] == "verb"}
                self.assertIn("hidden", verbs)
                self.assertNotIn("opt", verbs)

    def test_close_keeps_main_seeds_but_skips_compiling_unreachable_modules(self):
        from unittest import mock
        build(self.plugin, {
            "lib/sampo/entry.py": "if __name__ == '__main__':\n    from sampo import helper\n    helper.go()\n",
            "lib/sampo/helper.py": "def go(): pass\n",
            "lib/sampo/idle.py": "def unused(): pass\n",
        })
        indexed = []
        original = wired.Graph._index

        def record(graph, key, tree):
            indexed.append(key)
            original(graph, key, tree)

        with mock.patch.object(wired.Graph, "_index", record):
            _, skipped, status = wired._scan(self.plugin, census=False)
        self.assertFalse(skipped)
        self.assertEqual(status["idle", "unused"], "unknown")
        self.assertEqual(status["helper", "go"], "wired")
        self.assertEqual(indexed.count("helper"), 1)
        self.assertNotIn("idle", indexed)

    def test_a_verb_outside_the_default_path_leaves_its_function_opt_in(self):
        # T-12261: cli.cmd_help is only add('help', cmd_help): another verb, so an opt-in row, not a wired one
        self.assertEqual(self.rows()[("cli", "cmd_help")]["reach"], "opt-in")
        self.assertEqual(self.rows()[("feat", "orphan")]["reach"], "none")

    def test_private_functions_and_methods_are_never_rows(self):
        got = self.names()
        self.assertNotIn("feat._private_unused", got)
        self.assertNotIn("feat.method", got)
        self.assertNotIn("feat.Box", got)

    def test_a_function_only_a_method_calls_follows_the_class(self):
        # Box is never made on a wired path, so its method's callee is unwired; made_by_class is itself unwired
        self.assertIn("feat.by_method", self.names())
        self.assertIn("feat.made_by_class", self.names())

    def test_tests_never_count_as_callers(self):
        self.assertIn(("feat", "orphan"), self.rows())
        self.assertIn(("util", "other_unused"), self.rows())

    def test_a_chain_names_who_calls_it_and_a_lone_one_has_no_callers(self):
        rows = self.rows()
        self.assertEqual(rows[("feat", "chain_b")]["callers"], ["feat.chain_a"])
        self.assertEqual(rows[("feat", "chain_a")]["callers"], [])
        self.assertEqual(rows[("feat", "orphan")]["callers"], [])

    def test_rows_are_file_line_and_kind(self):
        r = self.rows()[("feat", "cmd_nobody")]
        self.assertEqual(r["file"], "plugin/lib/sampo/feat.py")
        self.assertEqual(r["line"], 17)
        self.assertEqual(r["kind"], "cmd")
        self.assertEqual(self.rows()[("feat", "orphan")]["kind"], "function")

    def test_a_lazy_pair_wires_its_function_and_a_new_caller_unwires_the_row(self):
        self.assertNotIn(("feat", "cmd_x"), self.rows())
        build(self.plugin, {"lib/sampo/cli.py": FILES["lib/sampo/cli.py"] + "    lazy('sampo.feat', 'orphan')\n"})
        self.assertNotIn(("feat", "orphan"), self.rows())

    def test_a_lazy_pair_with_a_built_name_wires_every_def_with_that_prefix(self):
        self.assertIn(("feat", "cmd_nobody"), self.rows())
        build(self.plugin, {"lib/sampo/cli.py": FILES["lib/sampo/cli.py"] + "    lazy('sampo.feat', 'cmd_' + name)\n"})
        self.assertNotIn(("feat", "cmd_nobody"), self.rows())
        self.assertIn(("feat", "orphan"), self.rows())

    def test_a_hook_only_script_reaches_through_its_module_attribute(self):
        build(self.plugin, {"hooks/hook": FILES["hooks/hook"] + "hooks.hook_dead()\n"})
        self.assertNotIn(("hooks", "hook_dead"), self.rows())

    def test_local_import_in_a_default_path_caller_wires_the_callee(self):
        # T-12491: concerns.tick (a default sweep) imports commitments inside its body, then calls module.attr; the callee is
        # wired by that default path, not opt-in (the false positive that refused two lead accepts, T-12175, T-12270)
        files = {
            "lib/sampo/cli.py": ("def lazy(module, func):\n    return None\n\ndef main(argv=None):\n"
                                 "    add('look', lazy('sampo.commitments', 'cmd_look'))\n"),
            "lib/sampo/concerns.py": ("def tick():\n    from sampo import commitments\n    commitments.remeasure_fixes(1)\n"
                                      "    return 0\n"),
            "lib/sampo/commitments.py": ("def remeasure_fixes(p):\n    return p\n\ndef cmd_look(args):\n"
                                         "    return only_look()\n\ndef only_look():\n    return 2\n"),
            "hooks/hook": "#!/usr/bin/env python3\nfrom sampo import concerns\nconcerns.tick()\n",
        }
        build(self.plugin, files)
        st = wired.status(self.plugin)
        self.assertEqual(st["commitments.remeasure_fixes"], "wired")
        self.assertEqual(st["commitments.cmd_look"], "opt-in")
        self.assertEqual(st["commitments.only_look"], "opt-in")  # reached only through the opt-in verb's function

    def test_local_import_alias_does_not_leak_into_another_function(self):
        # T-12491: a function-local `as` alias binds file-wide, so cmd_look's `from sampo import meter as cm` took over the
        # `cm` that tick (a default caller) reads as store: store.remeasure_fixes read opt-in, a false positive
        # the default caller has no import of its own: it reads the module-level `store` (the reviewer's shape)
        files = {
            "lib/sampo/cli.py": ("def lazy(module, func):\n    return None\n\ndef main(argv=None):\n"
                                 "    add('look', lazy('sampo.concerns', 'cmd_look'))\n"),
            "lib/sampo/concerns.py": ("from sampo import store\n\ndef tick():\n    store.remeasure_fixes(1)\n    return 0\n\n"
                                      "def cmd_look(args):\n    from sampo import meter as store\n    return store.rate(args)\n"),
            "lib/sampo/store.py": "def remeasure_fixes(p):\n    return p\n",
            "lib/sampo/meter.py": "def rate(x):\n    return x\n",
            "hooks/hook": "#!/usr/bin/env python3\nfrom sampo import concerns\nconcerns.tick()\n",
        }
        build(self.plugin, files)
        st = wired.status(self.plugin)
        self.assertEqual(st["store.remeasure_fixes"], "wired")
        self.assertEqual(st["meter.rate"], "opt-in")

    def test_a_module_passed_as_a_parameter_keeps_the_callee_reached_by_its_verb(self):
        # T-12491: works._gallery_cmd(args, cli, worksgrow) takes the module as a parameter named like its import, so
        # worksgrow.vote is reached only through the verb that imports it: opt-in, not none
        files = {
            "lib/sampo/cli.py": ("def lazy(module, func):\n    return None\n\ndef main(argv=None):\n"
                                 "    add('look', lazy('sampo.concerns', 'cmd_look'))\n"),
            "lib/sampo/concerns.py": ("def cmd_look(args):\n    from sampo import store\n    return gallery(args, store)\n\n"
                                      "def gallery(args, store):\n    return store.remeasure_fixes(args)\n"),
            "lib/sampo/store.py": "def remeasure_fixes(p):\n    return p\n",
        }
        build(self.plugin, files)
        self.assertEqual(wired.status(self.plugin)["store.remeasure_fixes"], "opt-in")

    def test_a_helper_called_with_two_modules_wires_both_modules_callees(self):  # T-13964: setdefault kept only the first
        files = {
            "lib/sampo/cli.py": ("def lazy(module, func):\n    return None\n\ndef main(argv=None):\n"
                                 "    add('look', lazy('sampo.concerns', 'cmd_look'))\n"),
            "lib/sampo/concerns.py": ("from sampo import store, alt\n\ndef cmd_look(args):\n"
                                      "    return gallery(args, store) + gallery(args, alt)\n\n"
                                      "def gallery(args, mod):\n    return mod.refresh(args)\n"),
            "lib/sampo/store.py": "def refresh(p):\n    return p\n",
            "lib/sampo/alt.py": "def refresh(p):\n    return p\n",
        }
        build(self.plugin, files)
        status = wired.status(self.plugin)
        self.assertEqual(status["store.refresh"], "opt-in")
        self.assertEqual(status["alt.refresh"], "opt-in")

    def test_local_import_a_default_path_name_never_imported_here_takes_no_alias_elsewhere(self):
        # T-12491 (review): a file-wide fallback gave the free name `store` in tick the alias cmd_look imports; a name the
        # default path does not import must not reach the callee through another function's import
        files = {
            "lib/sampo/cli.py": ("def lazy(module, func):\n    return None\n\ndef main(argv=None):\n"
                                 "    add('look', lazy('sampo.concerns', 'cmd_look'))\n"),
            "lib/sampo/concerns.py": ("def tick():\n    return store.remeasure_fixes(1)\n\n"
                                      "def cmd_look(args):\n    from sampo import store\n    return store.remeasure_fixes(args)\n"),
            "lib/sampo/store.py": "def remeasure_fixes(p):\n    return p\n",
            "hooks/hook": "#!/usr/bin/env python3\nfrom sampo import concerns\nconcerns.tick()\n",
        }
        build(self.plugin, files)
        self.assertNotEqual(wired.status(self.plugin)["store.remeasure_fixes"], "wired")

    def test_local_import_a_comprehension_target_does_not_shadow_a_module_import(self):
        # T-12491 (review): `[store for store in items]` is the comprehension's own name; the module's `store` is still the
        # one `store.remeasure_fixes` after it reads
        files = {
            "lib/sampo/cli.py": ("def lazy(module, func):\n    return None\n\ndef main(argv=None):\n"
                                 "    add('look', lazy('sampo.concerns', 'cmd_look'))\n"),
            "lib/sampo/concerns.py": ("from sampo import store\n\ndef tick(items):\n    n = [store for store in items]\n"
                                      "    return store.remeasure_fixes(1)\n\ndef cmd_look(args):\n    return args\n"),
            "lib/sampo/store.py": "def remeasure_fixes(p):\n    return p\n",
            "hooks/hook": "#!/usr/bin/env python3\nfrom sampo import concerns\nconcerns.tick([])\n",
        }
        build(self.plugin, files)
        self.assertEqual(wired.status(self.plugin)["store.remeasure_fixes"], "wired")

    def test_local_import_a_lambda_parameter_shadows_the_alias_it_names(self):
        # T-12491 (review): `lambda store:` in the default path is its own parameter, not cmd_look's import
        files = {
            "lib/sampo/cli.py": ("def lazy(module, func):\n    return None\n\ndef main(argv=None):\n"
                                 "    add('look', lazy('sampo.concerns', 'cmd_look'))\n"),
            "lib/sampo/concerns.py": ("def tick():\n    return (lambda store: store.remeasure_fixes(1))(0)\n\n"
                                      "def cmd_look(args):\n    from sampo import store\n    return store.remeasure_fixes(args)\n"),
            "lib/sampo/store.py": "def remeasure_fixes(p):\n    return p\n",
            "hooks/hook": "#!/usr/bin/env python3\nfrom sampo import concerns\nconcerns.tick()\n",
        }
        build(self.plugin, files)
        self.assertNotEqual(wired.status(self.plugin)["store.remeasure_fixes"], "wired")

    def test_local_import_a_default_is_read_in_the_enclosing_scope_not_the_parameters(self):
        # T-12491 (review): a nested def's default `store.remeasure_fixes` is evaluated where the def is, where `store` is
        # the module import, even though the nested def's own parameter is also named `store`
        files = {
            "lib/sampo/cli.py": ("def lazy(module, func):\n    return None\n\ndef main(argv=None):\n"
                                 "    add('look', lazy('sampo.concerns', 'cmd_look'))\n"),
            "lib/sampo/concerns.py": ("from sampo import store\n\ndef tick():\n    def inner(store, x=store.remeasure_fixes):\n"
                                      "        return x\n    return inner(None)\n\ndef cmd_look(args):\n    return args\n"),
            "lib/sampo/store.py": "def remeasure_fixes(p):\n    return p\n",
            "hooks/hook": "#!/usr/bin/env python3\nfrom sampo import concerns\nconcerns.tick()\n",
        }
        build(self.plugin, files)
        self.assertEqual(wired.status(self.plugin)["store.remeasure_fixes"], "wired")

    def test_local_import_a_nested_def_named_like_an_import_shadows_it(self):
        files = {
            "lib/sampo/cli.py": ("def lazy(module, func):\n    return None\n\ndef main(argv=None):\n"
                                 "    add('look', lazy('sampo.concerns', 'cmd_look'))\n"),
            "lib/sampo/concerns.py": ("from sampo import store\n\ndef tick():\n    def store():\n        return 1\n"
                                      "    return store.remeasure_fixes(1)\n\ndef cmd_look(args):\n    return args\n"),
            "lib/sampo/store.py": "def remeasure_fixes(p):\n    return p\n",
            "hooks/hook": "#!/usr/bin/env python3\nfrom sampo import concerns\nconcerns.tick()\n",
        }
        build(self.plugin, files)
        self.assertNotEqual(wired.status(self.plugin)["store.remeasure_fixes"], "wired")

    def test_local_import_a_parameter_named_like_an_import_elsewhere_does_not_wire_it(self):
        # T-12491 (review): the file-wide fallback gave tick's parameter `store` the `store` import that cmd_look binds, so
        # store.remeasure_fixes read wired; tick's own parameter shadows that import, so the default path must not reach it
        files = {
            "lib/sampo/cli.py": ("def lazy(module, func):\n    return None\n\ndef main(argv=None):\n"
                                 "    add('look', lazy('sampo.concerns', 'cmd_look'))\n"),
            "lib/sampo/concerns.py": ("def tick(store):\n    return store.remeasure_fixes(1)\n\n"
                                      "def cmd_look(args):\n    from sampo import store\n    return store.remeasure_fixes(args)\n"),
            "lib/sampo/store.py": "def remeasure_fixes(p):\n    return p\n",
            "hooks/hook": "#!/usr/bin/env python3\nfrom sampo import concerns\nconcerns.tick(None)\n",
        }
        build(self.plugin, files)
        self.assertNotEqual(wired.status(self.plugin)["store.remeasure_fixes"], "wired")

    def test_a_module_level_dispatch_table_in_a_reached_module_wires_its_entries(self):
        self.assertNotIn(("feat", "table_target"), self.rows())

    def test_a_syntax_error_file_is_skipped_not_fatal(self):
        build(self.plugin, {"lib/sampo/broken.py": "def oops(:\n"})
        self.assertIn(("feat", "orphan"), self.rows())
        self.assertNotIn(("broken", "oops"), self.rows())

    def test_empty_tree_has_no_rows(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(wired.scan(d), [])

    def test_text_gives_file_line_rows(self):
        text = wired.render(wired.scan(self.plugin))
        self.assertIn("plugin/lib/sampo/feat.py:20 orphan", text)
        self.assertIn("called only by feat.chain_a", text)

    def test_the_import_idiom_chain_wires_the_def(self):
        build(self.plugin, {"lib/sampo/hooks.py": FILES["lib/sampo/hooks.py"]
                            + "\ndef via_import():\n    return __import__('sampo.util').util.other_unused()\n"
                            + "\ndef run2():\n    return via_import()\n",
                            "hooks/hook": FILES["hooks/hook"] + "hooks.run2()\n"})
        self.assertNotIn(("util", "other_unused"), self.rows())

    def test_a_shell_script_python_string_seeds_the_library(self):
        build(self.plugin, {"../setup-x.sh": "python3 -c 'from sampo import util; util.other_unused()' x\n"})
        self.assertNotIn(("util", "other_unused"), self.rows())

    def test_site_and_template_python_seed_the_library(self):
        build(self.plugin, {"../site/x.py": "from sampo import feat\nfeat.orphan()\n",
                            "templates/tui/panel.py": "from sampo import util\nutil.other_unused()\n"})
        got = self.rows()
        self.assertNotIn(("feat", "orphan"), got)
        self.assertNotIn(("util", "other_unused"), got)

    def test_getattr_with_a_built_name_wires_every_public_def(self):
        build(self.plugin, {"hooks/hook": FILES["hooks/hook"] + "from sampo import feat\ngetattr(feat, argv[1])()\n"})
        got = self.rows()
        self.assertNotIn(("feat", "orphan"), got)
        self.assertNotIn(("feat", "cmd_nobody"), got)

    def test_a_string_literal_import_and_call_wires_the_def(self):
        build(self.plugin, {"hooks/hook": FILES["hooks/hook"] + "run('python3 -c \"from sampo import feat; feat.orphan()\"')\n"})
        self.assertNotIn(("feat", "orphan"), self.rows())

    def test_skipped_files_are_reported_and_the_header_says_so(self):
        build(self.plugin, {"lib/sampo/broken.py": "def oops(:\n"})
        rows, skipped = wired.scan_full(self.plugin)
        self.assertEqual([s["file"] for s in skipped], ["plugin/lib/sampo/broken.py"])
        self.assertIn("syntax", skipped[0]["reason"].lower())
        self.assertIn("skipped 1 file", wired.render(rows, skipped=skipped))
        self.assertFalse(wired.fatal(skipped))

    def test_a_skipped_cli_or_seed_is_fatal(self):
        build(self.plugin, {"lib/sampo/cli.py": "def main(:\n"})
        self.assertTrue(wired.fatal(wired.scan_full(self.plugin)[1]))
        build(self.plugin, {"lib/sampo/cli.py": FILES["lib/sampo/cli.py"], "hooks/hook": "def (:\n"})
        self.assertTrue(wired.fatal(wired.scan_full(self.plugin)[1]))

    def test_header_carries_the_gap_caveat(self):
        self.assertIn("not seen:", wired.render(wired.scan(self.plugin)))


# a hang guard: the scan of the whole tree took 20 s CPU here (2026-12-27) and passed 37 s on a hosted runner
SCAN_S = 120


class WiredVerb(SampoTestCase):
    def test_verb_runs_on_the_real_tree_and_every_row_is_a_real_definition(self):
        data = json.loads(self.fm("wired", "--json", timeout=SCAN_S).stdout)
        self.assertIsInstance(data["rows"], list)
        self.assertEqual(data["count"], len(data["rows"]))
        for r in data["rows"][:20]:
            self.assertRegex(r["file"], r"^plugin/lib/sampo/\w+\.py$")
            self.assertGreater(r["line"], 0)
        self.assertNotIn("cli.main", [f"{r['module']}.{r['name']}" for r in data["rows"]])

    def test_the_demo_verb_is_a_row_of_the_real_tree(self):  # T-13964 (T-6461): a git author's name hid it
        rows = json.loads(self.fm("wired", "--json", timeout=SCAN_S).stdout)["rows"]
        demo = [r for r in rows if r["kind"] == "verb" and r["name"] == "demo"]
        self.assertEqual([r["file"] for r in demo], ["plugin/lib/sampo/cli.py"])
        with open(os.path.join(PLUGIN, "lib", "sampo", "cli.py"), encoding="utf-8") as f:
            self.assertIn('add("demo"', f.read().split("\n")[demo[0]["line"] - 1])

    def test_real_look_cards_and_cost_ratchet_paths(self):
        st = wired.status(PLUGIN)
        self.assertEqual(st["page.look_cards"], "wired")
        self.assertEqual(st["page.looks_page"], "opt-in")
        self.assertEqual(st["page.cards_html"], "opt-in")
        self.assertEqual(st["targets.allin_ratchet"], "wired")
        self.assertEqual(st["allin.ratio"], "wired")
        self.assertEqual(st["allin.ratchet"], "none")  # targets calls ratio directly

    def test_plain_output_one_row_per_line(self):
        out = self.fm("wired", timeout=SCAN_S).stdout
        self.assertIn("wired", out.splitlines()[0])

    def test_an_unknown_module_is_an_error_not_an_empty_list(self):
        """a typo in --module printed "0 public functions … no verb or hook reaches", the same as a fully wired module"""
        p = self.fm("wired", "--module", "no_such_mod", check=False, timeout=SCAN_S)
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        self.assertIn("no_such_mod", p.stderr)
        self.assertNotIn("0 public functions", p.stdout)
        self.assertEqual(self.fm("wired", "--module", "wired.py", timeout=SCAN_S).returncode, 0)  # a real one, with or without .py


# T-12261: the default path is what a hook, the run verb and the lane verb's accept, land, train, brief and start reach. Here
# `lane` is a verb with actions (its preflight branch is no default action), `look` is another verb, and a rule is a prompt.
VERB_FILES = {
    "lib/sampo/cli.py": (
        "def lazy(module, func):\n"
        "    return None\n"
        "\n"
        "def main(argv=None):\n"
        "    add('lane', lazy('sampo.lanes', 'cmd_lane'))\n"
        "    add('look', lazy('sampo.look', 'cmd_look'))\n"
    ),
    "lib/sampo/lanes.py": (
        "from sampo import train\n"
        "\n"
        "def cmd_lane(args):\n"
        "    if args.action == 'accept':\n"
        "        return train.accept(args)\n"
        "    if args.action == 'preflight':\n"
        "        return preflight(args)\n"
        "    return None\n"
        "\n"
        "def preflight(args):\n"
        "    return counted()\n"
        "\n"
        "def counted():\n"
        "    return 1\n"
    ),
    "lib/sampo/train.py": (
        "def accept(args):\n"
        "    return close_refusals()\n"
        "\n"
        "def close_refusals():\n"
        "    return 2\n"
    ),
    "lib/sampo/look.py": "def cmd_look(args):\n    return 3\n",
}


class DefaultPath(unittest.TestCase):
    """T-12261: wired is what a default path reaches; a function only another verb or action reaches is opt-in."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.plugin = os.path.join(os.path.realpath(tmp.name), "plugin")
        build(self.plugin, VERB_FILES)

    def test_reachable_detached_observer_reaches_only_its_registered_switch(self):
        cli = ("def main():\n"
               "    s = add('report', _terse(lazy('sampo.report', 'cmd_report'), 'report'))\n"
               "    s.add_argument('--refresh', action='store_true')\n")
        report = ("from sampo import core as c\n"
                  "def schedule(p):\n"
                  "    c.schedule_observer(p, 'job', 60, 'report', '--refresh')\n"
                  "def cmd_report(args):\n"
                  "    if getattr(args, 'refresh', False):\n"
                  "        refresh(args)\n"
                  "        return 0\n"
                  "    manual(args)\n"
                  "def refresh(p): pass\n"
                  "def manual(p): pass\n")
        hook = "#!/usr/bin/env python3\nfrom sampo import report\nreport.schedule(p)\n"
        build(self.plugin, {"lib/sampo/core.py": "def schedule_observer(*args): pass\n"})
        for command, lib, start, expected in (
            (cli, report, hook, "wired"),
            (cli, report, hook.split("report.schedule")[0], "opt-in"),
            (cli, report.replace("schedule(p)", "schedule(p, c)"), hook, "opt-in"),
            (cli, report.replace("'--refresh'", "mode"), hook, "opt-in"),
            (cli.replace("--refresh", "--other"), report, hook, "opt-in"),
            (cli.replace("action=", "dest='other', action="), report, hook, "opt-in"),
            (cli, report.replace("cmd_report(args)", "cmd_report(args, refresh)"), hook, "opt-in"),
            (cli, report.replace("'refresh', False", "'other', False"), hook, "opt-in"),
            (cli + cli, report, hook, "opt-in"),
        ):
            with self.subTest(command=command, lib=lib, hook=start):
                build(self.plugin, {"lib/sampo/cli.py": command, "lib/sampo/report.py": lib, "hooks/hook": start})
                status = wired.status(self.plugin)
                self.assertEqual(status["report.manual"], "opt-in")
                self.assertEqual(status["report.refresh"], expected)

    def test_a_worker_a_hook_spawns_with_two_flags_reaches_both_sides_of_its_choice(self):  # sampo ahead --tick --say, 2026-12-28
        cli = ("def main():\n"
               "    s = add('look', lazy('sampo.look', 'cmd_look'))\n"
               "    s.add_argument('--tick', action='store_true')\n"
               "    s.add_argument('--say', action='store_true')\n")
        look = ("from sampo import core as c\n"
                "def spawn(p):\n    c.spawn_observer(p, 'look', '--tick', '--say')\n"
                "def cmd_look(args):\n"
                "    if getattr(args, 'tick', False):\n"
                "        got = said(p) if getattr(args, 'say', False) else plain(p)\n"
                "        return got\n"
                "    manual(args)\n"
                "def said(p): pass\ndef plain(p): pass\ndef manual(p): pass\n")
        for lib, expected in ((look, "wired"), (look.replace("'--tick', '--say'", "'--tick', mode"), "opt-in"),
                              (look.replace("c.spawn_observer", "c.other"), "opt-in")):
            with self.subTest(lib=lib):
                build(self.plugin, {"lib/sampo/core.py": "def spawn_observer(*args): pass\ndef other(*args): pass\n", "lib/sampo/cli.py": cli,
                                    "lib/sampo/look.py": lib, "hooks/hook": "#!/usr/bin/env python3\nfrom sampo import look\nlook.spawn(p)\n"})
                status = wired.status(self.plugin)
                self.assertEqual((status["look.said"], status["look.plain"], status["look.manual"]), (expected, expected, "opt-in"))

    def test_default_and_optional_views_share_a_read_but_next_scan_sees_an_edit(self):
        from collections import Counter
        from unittest.mock import patch

        reads = Counter()
        original = wired._read2
        module = "lib/sampo/lanes.py"

        def change_after_read(path):
            result = original(path)
            reads[os.path.basename(path)] += 1
            if path.endswith(module) and reads["lanes.py"] == 1:
                build(self.plugin, {module: VERB_FILES[module].replace("return train.accept(args)", "return preflight(args)")})
            return result

        with patch.object(wired, "_read2", change_after_read):
            first = wired.status(self.plugin)
        self.assertEqual(first["lanes.preflight"], "opt-in")
        self.assertEqual(first["train.accept"], "wired")
        self.assertEqual((reads["cli.py"], reads["lanes.py"]), (1, 1))
        self.assertEqual(wired.status(self.plugin)["lanes.preflight"], "wired")

    def test_projection_keeps_optional_calls_and_nested_actions_in_the_full_graph(self):
        build(self.plugin, {
            "lib/sampo/cli.py": VERB_FILES["lib/sampo/cli.py"].replace(
                "add('look', lazy('sampo.look', 'cmd_look'))", "wrap([add('look', lazy('sampo.look', 'cmd_look'))])"),
            "lib/sampo/lanes.py": (
                "if installed:\n"
                "    try:\n"
                "        import extra\n"
                "    except ImportError:\n"
                "        async def cmd_lane(args):\n"
                "            if args.action == 'accept': return accepted()\n"
                "            elif args.action == 'extra': return extra()\n"
                "            else: return default()\n"
                "def accepted(): pass\ndef extra(): pass\ndef default(): pass\n"),
        })
        st = wired.status(self.plugin)
        self.assertEqual(st["lanes.accepted"], "wired")
        self.assertEqual(st["lanes.default"], "wired")
        self.assertEqual(st["lanes.extra"], "opt-in")
        self.assertEqual(st["look.cmd_look"], "opt-in")

    def test_compound_optional_action_cuts_only_the_unreachable_calls(self):
        # T-12332: the default path can call before(), but never after() or merge_now().
        build(self.plugin, {"lib/sampo/lanes.py": (
            "def cmd_lane(args):\n"
            "    if before() and args.action == 'merge' and after(): return merge_now()\n"
            "    elif args.action == 'accept' and ready(): return accepted()\n"
            "    else: return fallback()\n"
            "def before(): pass\ndef after(): pass\ndef merge_now(): pass\n"
            "def ready(): pass\ndef accepted(): pass\ndef fallback(): pass\n")})
        full = wired.status(self.plugin)
        default = wired.status(self.plugin, census=False)
        for fn in ("after", "merge_now"):
            self.assertEqual(full["lanes." + fn], "opt-in", fn)
            self.assertEqual(default["lanes." + fn], "unknown", fn)
        for fn in ("before", "ready", "accepted", "fallback"):
            self.assertEqual(full["lanes." + fn], "wired", fn)
            self.assertEqual(default["lanes." + fn], "wired", fn)

    def test_an_elif_cannot_reuse_an_action_or_reach_a_spent_fallback(self):
        build(self.plugin, {"lib/sampo/lanes.py": (
            "def cmd_lane(args):\n"
            "    if args.action == 'land' and ready(): return now()\n"
            "    elif args.action == 'land': return later()\n"
            "    elif args.action == 'land' and impossible(): return again()\n"
            "    elif args.action in ('accept', 'train', 'brief', 'start'): return other()\n"
            "    else: return manual()\n"
            "def ready(): pass\ndef now(): pass\ndef later(): pass\ndef other(): pass\n"
            "def impossible(): pass\ndef again(): pass\ndef manual(): pass\n")})
        full = wired.status(self.plugin)
        default = wired.status(self.plugin, census=False)
        for fn in ("impossible", "again", "manual"):
            self.assertEqual(full["lanes." + fn], "opt-in", fn)
            self.assertEqual(default["lanes." + fn], "unknown", fn)
        for fn in ("ready", "now", "later", "other"):
            self.assertEqual(full["lanes." + fn], "wired", fn)
            self.assertEqual(default["lanes." + fn], "wired", fn)

    def test_negated_dispatch_preserves_only_calls_that_can_run(self):
        build(self.plugin, {"lib/sampo/lanes.py": (
            "def cmd_lane(args):\n"
            "    if not (before() or args.action != 'merge' or after()): return merge()\n"
            "    if args.action not in ('accept', 'land', 'train', 'brief', 'start'): return manual()\n"
            "    if not args.action == 'accept': return other()\n"
            "def before(): pass\ndef after(): pass\ndef merge(): pass\ndef manual(): pass\ndef other(): pass\n")})
        full = wired.status(self.plugin)
        for fn in ("after", "merge", "manual"):
            self.assertEqual(full["lanes." + fn], "opt-in", fn)
        for fn in ("before", "other"):
            self.assertEqual(full["lanes." + fn], "wired", fn)

    def test_compound_action_checks_each_possible_default_route(self):
        module = "lib/sampo/lanes.py"
        for guard, expected in (
                ("args.action == 'merge' and getattr(args, 'now', False)", "opt-in"),
                ("args.action in ('merge', 'pilot') and (args.now or args.all)", "opt-in"),
                ("args.action == 'merge' or args.action == 'pilot'", "opt-in"),
                ("args.action == 'merge' or args.action == 'accept'", "wired"),
                ("args.action == 'merge' or args.now", "wired"),
                ("args.action in ('merge', args.selected_action) and args.now", "wired"),
                ("args.action == 'merge' and args.action == 'accept'", "opt-in"),
                ("args.action == 'accept' and args.action == 'land'", "opt-in"),
                ("(args.action == 'merge' or args.action == 'land') and args.now", "wired"),
                ("args.action == 'merge' and args.now or args.action == 'pilot' and args.dry", "opt-in")):
            with self.subTest(guard=guard):
                build(self.plugin, {module: VERB_FILES[module].replace("args.action == 'preflight'", guard)})
                st = wired.status(self.plugin)
                self.assertEqual(st["lanes.preflight"], expected)
                self.assertEqual(st["lanes.counted"], expected)
                self.assertEqual(st["train.accept"], "wired")

    def test_a_function_reached_only_by_another_verb_reads_opt_in(self):
        st = wired.status(self.plugin)
        self.assertEqual(st["look.cmd_look"], "opt-in")
        self.assertEqual(st["lanes.counted"], "opt-in")  # reached only by lane's preflight action, which no default action takes

    def test_a_verb_that_no_prompt_names_still_counts_for_its_handler(self):
        rows = wired.scan(self.plugin)
        look = {r["name"]: r["reach"] for r in rows if r["name"] in ("look", "cmd_look")}
        self.assertEqual(look, {"look": "none", "cmd_look": "opt-in"})
        header = wired.render(rows).splitlines()[0]
        self.assertIn("a verb or action outside the default path", header)
        self.assertNotIn("prompt line", header)

    def test_optional_dispatch_is_not_a_missing_caller(self):
        build(self.plugin, {"lib/sampo/other.py": "def alone(): pass\n"})
        rows = wired.scan(self.plugin)
        lines = wired.render(rows).splitlines()
        self.assertIn("1 with no caller at all", lines[0])
        self.assertEqual([line.split()[1] for line in lines[1:] if line.endswith(" no caller")], ["alone"])
        self.assertTrue(any(" cmd_look (cmd handler) (opt-in)" in line for line in lines))
        self.assertTrue(any(" counted (opt-in) called by lanes.preflight" in line for line in lines))

    def test_module_scoped_dead_list_and_text_agree_on_an_optional_command(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli
        build(self.plugin, {
            "lib/sampo/look.py": ("def cmd_look(args): return preview()\n"
                                  "def preview(): return 1\n"
                                  "def unused(): return 2\n"),
            "lib/sampo/other.py": "def unused_elsewhere(): return 3\n",
        })
        with mock.patch.object(wired.c, "PLUGIN_ROOT", self.plugin), mock.patch.object(cli, "out") as out:
            wired.cmd_wired(SimpleNamespace(module="look.py", dead=False))
            _, report, text = out.call_args.args
            self.assertEqual({r["name"]: r["reach"] for r in report["rows"]},
                             {"cmd_look": "opt-in", "preview": "opt-in", "unused": "none"})
            self.assertIn("2 reached only through a verb or action", text)
            self.assertIn("1 with no caller at all", text)
            self.assertIn("cmd_look (cmd handler) (opt-in)", text)
            self.assertIn("preview (opt-in) called by look.cmd_look", text)
            self.assertNotIn("unused_elsewhere", text)
            wired.cmd_wired(SimpleNamespace(module="look", dead=True))
            _, report, text = out.call_args.args
            self.assertEqual([r["name"] for r in report["rows"]], ["unused"])
            self.assertIn("unused no caller", text)
            self.assertNotIn("cmd_look", text)

    def test_dead_filters_optional_dispatch_and_prompted_verbs(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli
        build(self.plugin, {"lib/sampo/other.py": "def alone(): pass\n", "rules/tool.md": "Run sampo look now.\n"})
        rows = wired.scan(self.plugin)
        optional = {r["name"] for r in rows if r["reach"] == "opt-in" and not r["callers"]}
        self.assertTrue({"look", "cmd_look"} <= optional, optional)
        with mock.patch.object(wired.c, "PLUGIN_ROOT", self.plugin), mock.patch.object(cli, "out") as out:
            wired.cmd_wired(SimpleNamespace(dead=True))
        report = out.call_args.args[1]
        self.assertCountEqual([r["name"] for r in report["rows"]], ["lane", "alone"])
        self.assertEqual(report["count"], 2)

    def test_a_function_reached_from_accept_reads_wired(self):
        st = wired.status(self.plugin)
        self.assertEqual(st["train.accept"], "wired")
        self.assertEqual(st["train.close_refusals"], "wired")

    def test_a_function_nothing_reaches_reads_none(self):
        build(self.plugin, {"lib/sampo/look.py": "def cmd_look(args):\n    return 3\n\ndef lone():\n    return 4\n"})
        self.assertEqual(wired.status(self.plugin)["look.lone"], "none")

    def test_preflight_reads_wired_only_while_accept_reaches_it(self):
        self.assertEqual(wired.status(self.plugin)["lanes.preflight"], "opt-in")
        build(self.plugin, {"lib/sampo/train.py": "from sampo import lanes\n\ndef accept(args):\n    return lanes.preflight(args)\n"
                                                  "\ndef close_refusals():\n    return 2\n"})
        st = wired.status(self.plugin)
        self.assertEqual(st["lanes.preflight"], "wired")
        self.assertEqual(st["lanes.counted"], "wired")  # a counted-but-unreached function reads opt-in only while accept misses it

    def test_a_prompt_line_names_a_verb_opt_in_and_a_hook_line_makes_it_default(self):
        build(self.plugin, {"rules/look.md": "Run `sampo look` before a UI change.\n"})
        verbs = {r["name"]: r for r in wired.scan(self.plugin) if r["kind"] == "verb"}
        self.assertEqual(verbs["look"]["reach"], "opt-in")
        self.assertEqual(wired.status(self.plugin)["look.cmd_look"], "opt-in")
        build(self.plugin, {"hooks/nudge.sh": "#!/bin/sh\nsampo look\n"})
        self.assertEqual(wired.status(self.plugin)["look.cmd_look"], "wired")


def git(root, *args):
    return subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                           "-c", "commit.gpgsign=false", *args], check=True, capture_output=True, text=True).stdout


class OptInClose(unittest.TestCase):
    """T-12261: a FEATURE close refuses a new public function that only an opt-in verb reaches, unless the brief marks it."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = os.path.realpath(tmp.name)
        build(os.path.join(self.root, "plugin"), VERB_FILES)
        git(self.root, "init", "-q")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "base")
        self.base = git(self.root, "rev-parse", "HEAD").strip()

    def add_card_through_look(self):
        build(os.path.join(self.root, "plugin"),
              {"lib/sampo/look.py": "def cmd_look(args):\n    return new_card()\n\ndef new_card():\n    return 4\n"})

    def test_opt_in_close_refuses_a_new_function_only_a_verb_reaches(self):
        self.add_card_through_look()
        gaps = wired.opt_in_gaps(self.root, self.base, "")
        self.assertEqual(len(gaps), 1, gaps)
        self.assertIn("look.new_card", gaps[0])
        self.assertIn("a verb or action outside the default path", gaps[0])
        self.assertNotIn("prompt line", gaps[0])

    def test_a_lib_docstring_that_says_old_import_path_exempts_only_a_file_that_is_the_alias(self):  # T-14218
        doc = '"""Old import path, kept for two releases (T-2742): the module is sampo.feat."""\n'
        build(os.path.join(self.root, "plugin"), {
            "lib/fmlook.py": doc + "import sys\nimport sampo.feat\nsys.modules[__name__] = sys.modules[\"sampo.feat\"]\n\ndef extra():\n    return 1\n",
            "lib/fmfeat.py": doc + "import sys\nimport sampo.feat\nsys.modules[__name__] = sys.modules[\"sampo.feat\"]\n"})
        names = [n for n, _ in wired._scripts(os.path.join(self.root, "plugin"), [])]
        self.assertIn("lib/fmlook.py", names)
        self.assertNotIn("lib/fmfeat.py", names)

    def test_a_lib_file_over_max_bytes_leaves_the_wiring_check_incomplete(self):  # T-14218
        build(os.path.join(self.root, "plugin"), {"lib/sampo/look.py": "def cmd_look(args):\n    return 4\n"})
        self.addCleanup(setattr, wired, "MAX_BYTES", wired.MAX_BYTES)
        wired.MAX_BYTES = 10
        self.assertIn("wiring check incomplete", " ".join(wired.opt_in_gaps(self.root, self.base, "")))

    def test_opt_in_close_passes_when_the_brief_gives_the_reason(self):
        self.add_card_through_look()
        self.assertEqual(wired.opt_in_gaps(self.root, self.base, "## Approach\nopt-in: look.new_card — a card a user runs by hand\n"), [])
        self.assertEqual(wired.opt_in_gaps(self.root, self.base, "opt-in: look.new_card — by hand"), [])
        self.assertEqual(len(wired.opt_in_gaps(self.root, self.base, "opt-in: look.new_card")), 1)  # no reason: still a gap

    def test_a_short_name_mark_leaves_the_gap_and_the_dotted_mark_clears_it(self):  # T-12333
        self.add_card_through_look()
        gap, = wired.opt_in_gaps(self.root, self.base, "opt-in: new_card — a card a user runs by hand")
        self.assertIn("look.new_card", gap)
        self.assertEqual(wired.opt_in_gaps(self.root, self.base, "opt-in: look.new_card — a card a user runs by hand"), [])

    def test_qualified_marks_use_the_supplied_change_even_if_a_namesake_arrives(self):
        self.add_card_through_look()
        first = ["plugin/lib/sampo/look.py"]
        build(os.path.join(self.root, "plugin"), {"lib/sampo/other.py": "def new_card(): return 2\n"})
        self.assertEqual(wired.new_functions(self.root, self.base, paths=first), ["look.new_card"])
        self.assertEqual(wired.new_functions(self.root, self.base, paths=[]), [])
        self.assertCountEqual(wired.new_functions(self.root, self.base), ["look.new_card", "other.new_card"])
        mark = "opt-in: look.new_card — shown by the report command"
        gap, = wired.opt_in_gaps(self.root, self.base, mark)
        self.assertIn("opt-in: other.new_card", gap)
        self.assertNotIn("look.new_card", gap)

    def test_opt_in_close_needs_a_reason_after_markdown_formatting(self):
        from sampo import core
        self.add_card_through_look()
        rows = [r for r in wired.scan(os.path.join(self.root, "plugin")) if r["name"] == "new_card"]
        self.assertEqual(len(rows), 1)
        brief = core.Brief({}, [], "", "## Approach\n")
        for reason, blocked in (("--", True), ("— `<why it is kept>`", True), ("— **<why?>**", True),
                                ("-- `--manual` selects this report", False), ("— **called by hand**", False)):
            with self.subTest(reason=reason):
                brief.set_section("Approach", "opt-in: look.new_card " + reason)
                land = wired.opt_in_gaps(self.root, self.base, brief)
                finish = wired.safe_gaps(None, brief, review=rows)
                self.assertEqual((bool(land), bool(finish)), (blocked, blocked))
                if blocked:
                    self.assertIn("look.new_card", land[0])
                    self.assertIn("look.new_card", finish[0])

    def test_opt_in_close_passes_a_new_function_a_default_path_reaches(self):
        build(os.path.join(self.root, "plugin"), {
            "lib/sampo/train.py": "from sampo import look\n\ndef accept(args):\n    return look.new_card()\n\ndef close_refusals():\n"
                                  "    return 2\n",
            "lib/sampo/look.py": "def cmd_look(args):\n    return 3\n\ndef new_card():\n    return 4\n"})
        self.assertEqual(wired.opt_in_gaps(self.root, self.base, ""), [])

    def test_close_refuses_a_new_function_nothing_reaches(self):
        build(os.path.join(self.root, "plugin"), {"lib/sampo/look.py": "def cmd_look(args):\n    return 3\n\ndef lone():\n    return 5\n"})
        gaps = wired.opt_in_gaps(self.root, self.base, "")
        self.assertEqual(len(gaps), 1, gaps)
        self.assertIn("look.lone", gaps[0])
        self.assertIn("dead code", gaps[0])
        self.assertNotIn("prompt line", gaps[0])

    def test_a_marked_dead_function_passes_the_close(self):
        build(os.path.join(self.root, "plugin"), {"lib/sampo/look.py": "def cmd_look(args):\n    return 3\n\ndef lone():\n    return 5\n"})
        self.assertEqual(wired.opt_in_gaps(self.root, self.base, "opt-in: look.lone — kept for a hand-run script"), [])

    def test_land_distinguishes_an_unreadable_change_from_a_deleted_module(self):
        plugin = os.path.join(self.root, "plugin")
        path = "lib/sampo/look.py"
        build(plugin, {path: "def new_card(:\n    return 1\n"})
        self.assertIn("wiring check incomplete", " ".join(wired.opt_in_gaps(self.root, self.base, "")))
        os.unlink(os.path.join(plugin, path))
        self.assertEqual(wired.opt_in_gaps(self.root, self.base, ""), [])
        os.symlink("cli.py", os.path.join(plugin, path))
        self.assertIn("wiring check incomplete", " ".join(wired.opt_in_gaps(self.root, self.base, "")))

    def test_verb_file_is_gated_on_its_declared_name_even_without_new_functions(self):
        plugin = os.path.join(self.root, "plugin")
        path = "lib/sampo/verbs/report.py"
        source = ('NAME = "show-report"\nTIER = ("Every task", 1)\nHELP = "report"\n'
                  'FN = ("sampo.look", "cmd_look")\ndef arguments(s): pass\n')
        build(plugin, {path: source, "rules/report.md": "sampo show-report\n"})
        self.assertEqual(wired.new_functions(self.root, self.base), [])
        gaps = wired.opt_in_gaps(self.root, self.base, "")
        self.assertEqual(len(gaps), 1, gaps)
        self.assertIn("unwired verb show-report", gaps[0])
        self.assertIn(path + ":1", gaps[0])
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "existing command")
        base = git(self.root, "rev-parse", "HEAD").strip()
        build(plugin, {path: source.replace('HELP = "report"', 'HELP = "updated"')})
        self.assertEqual(wired.opt_in_gaps(self.root, base, ""), [])
        build(plugin, {path: source.replace("show-report", "now-report")})
        gap, = wired.opt_in_gaps(self.root, base, "")
        self.assertIn("unwired verb now-report", gap)
        os.unlink(os.path.join(plugin, path))
        self.assertEqual(wired.opt_in_gaps(self.root, base, ""), [])

    def test_opt_in_close_is_silent_on_a_tree_that_is_not_sampos(self):
        self.assertEqual(wired.opt_in_gaps(os.path.join(self.root, "not-sampo"), self.base, ""), [])


if __name__ == "__main__":
    unittest.main()
