"""T-4923: `sampo outline PATH --grep PATTERN` keeps only the definitions whose label matches (a regex, case-sensitive),
before the 400-row cap, so a definition past row 400 is still found; no match exits 0 with a note."""
import json
import os
import subprocess
import sys
import unittest

from helpers import FM, ForemanTestCase


class OutlineGrep(ForemanTestCase):
    def talk(self, *messages):
        lines = [json.dumps(m) for m in messages]
        p = subprocess.run([sys.executable, FM, "mcp"], input="\n".join(lines) + "\n", capture_output=True, text=True,
                           cwd=self.repo, timeout=120, env=dict(os.environ, FOREMAN_HOME=self.home))
        return {m["id"]: m for m in (json.loads(x) for x in p.stdout.splitlines() if x.strip())}

    @staticmethod
    def call(i, tool, **arguments):
        return {"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {"name": tool, "arguments": arguments}}

    def write(self, name, text):
        path = os.path.join(self.tmp, name)
        with open(path, "w") as f:
            f.write(text)
        return path

    def three(self):
        return self.write("three.py", "def alpha_one():\n    return 1\n\n\ndef beta_two():\n    return 2\n\n\n"
                                      "def gamma_three():\n    return 3\n")

    def big(self):
        # 450 definitions, then one more named target_last: past the 400-row cap
        text = "".join(f"def filler_{i}():\n    return {i}\n\n\n" for i in range(450))
        return self.write("big.py", text + "def target_last():\n    return 0\n")

    def test_grep_keeps_only_the_named_definition(self):
        p = self.fm("outline", self.three(), "--grep", "beta")
        self.assertEqual(p.returncode, 0)
        self.assertIn("beta_two", p.stdout)
        self.assertNotIn("alpha_one", p.stdout)
        self.assertNotIn("gamma_three", p.stdout)

    def test_grep_is_a_case_sensitive_regex(self):
        path = self.three()
        out = self.fm("outline", path, "--grep", "^def (alpha|gamma)_").stdout
        self.assertIn("alpha_one", out)
        self.assertIn("gamma_three", out)
        self.assertNotIn("beta_two", out)
        self.assertIn("no definition matches", self.fm("outline", path, "--grep", "Beta").stdout)
        self.assertIn("beta_two", self.fm("outline", path, "--grep", "beta").stdout)

    def test_the_filter_runs_before_the_row_cap(self):
        path = self.big()
        capped = self.fm("outline", path).stdout
        self.assertNotIn("target_last", capped, "without --grep the 400-row cap hides the last definition")
        self.assertIn("…", capped)
        p = self.fm("outline", path, "--grep", "target_last")
        self.assertIn("target_last", p.stdout)
        self.assertNotIn("filler_0", p.stdout)
        self.assertNotIn("…", p.stdout, "one match is under the cap: no truncation mark")

    def test_no_match_exits_zero_with_a_note(self):
        p = self.fm("outline", self.three(), "--grep", "nothing_like_this")
        self.assertEqual(p.returncode, 0)
        self.assertIn("no definition matches", p.stdout)
        self.assertNotIn("Traceback", p.stderr)

    def test_json_defs_are_the_matched_ones(self):
        data = self.fm_json("outline", self.three(), "--grep", "gamma")
        self.assertEqual([d["name"] for d in data["defs"]], ["def gamma_three"])

    def test_the_json_names_the_pattern_and_null_when_unfiltered(self):
        path = self.three()
        self.assertEqual(self.fm_json("outline", path, "--grep", "beta")["grep"], "beta")
        self.assertIn("grep", self.fm_json("outline", path))
        self.assertIsNone(self.fm_json("outline", path)["grep"])

    def test_the_mcp_outline_tool_takes_grep_and_keeps_only_the_matches(self):
        with open(os.path.join(self.repo, "three.py"), "w") as f:  # the MCP path resolves under the project root
            f.write("def alpha_one():\n    return 1\n\n\ndef beta_two():\n    return 2\n\n\ndef gamma_three():\n    return 3\n")
        self.fm("init")
        got = self.talk({"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
                        self.call(2, "outline", path="three.py", grep="beta"),
                        self.call(3, "outline", path="three.py", grep="-x"))
        tools = {t["name"]: t for t in got[1]["result"]["tools"]}
        self.assertEqual(tools["outline"]["inputSchema"]["properties"]["grep"]["type"], "string")
        text = got[2]["result"]["content"][0]["text"]
        self.assertFalse(got[2]["result"]["isError"], text)
        self.assertIn("beta_two", text)
        self.assertNotIn("alpha_one", text)
        self.assertNotIn("gamma_three", text)
        self.assertTrue(got[3]["result"]["isError"], "a grep that starts with '-' is refused, as every value is")

    def test_a_bad_pattern_is_a_usage_error_not_a_traceback(self):
        p = self.fm("outline", self.three(), "--grep", "(", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("Traceback", p.stderr)
        self.assertIn("--grep", p.stdout + p.stderr)


class OutlineBrace(ForemanTestCase):
    """T-5626: a Rust, JS or Go definition ends at the line its own brace closes on, and `sym` agrees with `outline`
    for every definition. The JS `outer` ends where indentation would not: its brace is at line 5, not line 6."""
    FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "outline_brace")

    def ranges(self, name):
        from sampo import instr, map as smap
        path = os.path.join(self.FIXTURES, name)
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        defs = smap.outline(path)[0]
        self.assertEqual([(a, b) for a, b, _d, _n in defs],
                         [(a, b) for _q, a, b, _k in instr._defs(path, lines)])
        return {n: (a, b) for a, b, _d, n in defs}

    def test_brace_rs_a_rust_definition_ends_at_its_closing_brace(self):
        got = self.ranges("sample.rs")
        self.assertEqual(got["struct Point"], (2, 4))
        self.assertEqual(got["fn main"], (10, 15))

    def test_brace_js_a_js_definition_ends_at_its_brace_not_the_next_indent(self):
        got = self.ranges("sample.js")
        self.assertEqual(got["function outer"], (2, 5))
        self.assertEqual(got["class Box"], (7, 14))

    def test_brace_go_a_go_definition_ends_at_its_closing_brace(self):
        got = self.ranges("sample.go")
        self.assertEqual(got["func add"], (5, 7))
        self.assertEqual(got["func main"], (9, 11))

    def test_brace_params_braces_in_a_parameter_list_are_not_the_body(self):  # review: { } in the signature
        got = self.ranges("params.tsx")
        self.assertEqual(got["function Comp"], (1, 3))
        self.assertEqual(got["function f"], (4, 6))

    def test_brace_semicolon_in_a_type_is_not_a_bodiless_end(self):  # review: [u8; 4] before the body brace
        got = self.ranges("sig.rs")
        self.assertEqual(got["fn f"], (2, 4))
        self.assertEqual(got["fn g"], (5, 7))

    def test_brace_ruby_a_def_takes_no_brace_from_a_later_line(self):  # review: Ruby is indentation, not braces
        got = self.ranges("ruby.rb")
        self.assertEqual(got["def a"], (1, 3))
        self.assertEqual(got["def b"], (4, 6))

    def outline_of(self, name, text):  # T-8157: a brace shape written to a file of its own (suffix and all)
        from sampo import map as smap
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return {n: (a, b) for a, b, _d, n in smap.outline(path)[0]}

    def test_brace_suffixes_cjs_and_mts_end_at_their_brace(self):  # T-8157: .cjs, .mts, .cts are brace languages too
        self.assertEqual(self.outline_of("a.cjs", "function a() {\n  return 1;\n}\n")["function a"], (1, 3))
        self.assertEqual(self.outline_of("a.mts", "function a() {\n  return 1;\n}\n")["function a"], (1, 3))
        self.assertEqual(self.outline_of("a.cts", "function a() {\n  return 1;\n}\n")["function a"], (1, 3))

    def test_brace_return_type_literal_is_read_past(self):  # T-8157: `): {` opens the type, the body's { is on line 4
        got = self.outline_of("ret.mts", "export function f(x: number): {\n  a: number;\n  b: string;\n} {\n"
                                         "  return { a: x, b: \"\" };\n}\nfunction g() {\n  return 2;\n}\n")
        self.assertEqual(got["function f"], (1, 6))
        self.assertEqual(got["function g"], (7, 9))

    def test_brace_regex_literal_brackets_are_not_code(self):  # T-8157: /\(/g has one unbalanced paren
        got = self.outline_of("re.js", "function g(s) {\n  return s.replace(/\\(/g, '');\n}\n"
                                       "function h() {\n  return 1;\n}\n")
        self.assertEqual(got["function g"], (1, 3))
        self.assertEqual(got["function h"], (4, 6))

    def test_brace_a_block_comment_or_template_across_lines_hides_its_braces(self):  # T-14983: state carries over lines
        got = self.outline_of("multi.js", "function a() {\n  /* note\n   } */\n  return 1;\n}\n"
                                          "function b() {\n  const t = `\n}\n`;\n  return 2;\n}\n")
        self.assertEqual(got["function a"], (1, 5))  # the } inside the comment is no brace
        self.assertEqual(got["function b"], (6, 11))  # nor the } inside the template literal

    def test_brace_rust_where_clause_is_read_to_the_body(self):  # T-8157: two bounds, the body's { on line 5
        got = self.outline_of("w.rs", "fn w(a: i32, b: i32) -> i32\nwhere\n    i32: Clone,\n    i32: Copy,\n{\n"
                                     "    a.clone()\n}\nfn next() {\n    1\n}\n")
        self.assertEqual(got["fn w"], (1, 7))
        self.assertEqual(got["fn next"], (8, 10))

    def test_brace_rust_bodiless_where_is_not_given_the_next_body(self):  # T-8157: a declaration's ';' still ends it
        got = self.outline_of("d.rs", "fn decl(x: i32)\nwhere\n    i32: Clone;\nfn next() {\n    1\n}\n")
        self.assertLess(got["fn decl"][1], 4)
        self.assertEqual(got["fn next"], (4, 6))


if __name__ == "__main__":
    unittest.main()
