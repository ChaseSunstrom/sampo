"""T-13991: every verb is asked "may a lane do this about its own work?". The test walks the CLI's own parser. A new verb, or a new word of
one, fails it until it is held for a lane (cli._LEAD_VERBS, or a check inside the verb) or stands in MAY under a reason."""
import argparse
import copy

import test_builder as tb
import test_builder_own_holds as holds
import fmguard
from sampo import cli, core as c

# A lane may, because ... `verb word word`, `-` for the verb without a word; `;` between verbs. The reasons were given from each verb's help
# and options; a verb that turns out to decide about a lane's work moves to cli._LEAD_VERBS
MAY = {
    "it reads, prints or measures, and keeps a report or a cache": """
        help; review; undo; state; which; ceilings; repro; select; differential; impact; digest; slow; eta; tripwire; scorecard; runway; away;
        panes; procs; solving; outbound; ledger-replay; shadow-report; bisect; flakes; whyred; cost; burden; usage; complete; gates; glance;
        timeline; lsp; wiring; tour; why; snapshots; show; release-check; secrets; guard; backtest; outline; wired; sym; fail; logs; data;
        trace; rules; trial; recall; clauses; resume; queue; worklog; limits; next; gatemap; kickoff; misses; anomalies; annals; steers;
        thoughts; commitments; measure; fleet; fsck; backlog; ci-watch; hotfn; seams; canary; targets; find; demo; projects; watch; roles; out;
        todo; map; docs; spar; pulse; dojo; hazards; dream; record; verify-ledger; replay; doctor; scan; models; design lint extract palette
        contrast tokens check roll diverge sprint vague infer xray overflow; img info diff; motion check compile verify; graph blast pack build
        agents; explain block drive -; audit prep scan run ahead ready; page atlas looks city graph -; bench swe runs yardstick seed-review
        hooks guard scorecard repro tbench hygiene build list run show compare gate models duel versions court soak stranger; exam status gen
        run grade check scorecard long runs steer models taxonomy loop gap hard lead art
        review papers plan -; drill no-lead -; bigmodel fit route squeeze; smaller serve
        pick squeeze report; smoke run -; research show list; lib suggest search show list check source stats gaps -; card list show help
        reach gap rank why-not stats value -; playbooks show route blame preview coverage counter score; claude list show agents files file
        image; work history -; ahead replay -; repeats list -; concerns show list -; blocked list; deferred list check -; lens show; standing -;
        trust -; pause -; flame status report -; share -; loop status -; private list; risk show replay -; contract show receipt -; budget show
        -; instructions log snap -; config list get explain diff check presets history serve export; settings list get diff serve check changed
        log words duel replay -; round list show; rule list -; vetoes list -; orders list test -; jobs ls -; lease list stats -; conductor
        list refresh -; fix list -; workers list check bench first -; hand list; inbox gh spec first ticket -; chores list -; mandate show -;
        goal show plan -; approve-reads -; claude-bench -; posture -; safe -; check paths list playbooks office deliverable; sensitive suggest;
        automations show check run -; steward status classify gate; gate show explain channels test digest pending rules log -; triggers -;
        sync status -; big plan check status estimate report review; session list tail agents -; sandbox show status -; budget flow; pipewatch status -;
        compact-output status -; turnreview status -; sessions refresh; genesis status publish check challenge ledger -; kalevala status -;
        fold page check propose -; module -; mcp -; panels plan kinds live qa pin sample render sheet; ui mod-test chat-shot -; evals
        inbox; profile show check link -; task show ls card receipt capsule packet; lane list stats preflight throughput why-waiting stuck
        exceptions unmerged orphans classify checklist say precheck verify mode max land-batch; release; bus read watch receipt plan; tree status plan list wishes compare""",
    "it makes a file, a picture, a page or code that is then judged like any other work": """
        codemod; marks; extras; make; visuals; new; readme plan draft shots diagram check; board layout panel; spec; rewrite; move; module new;
        desk; export agents cursor gemini; edit; sub; stories; shot; critique; flow; looks; picture; ideas; oracle; mission; pr; works check
        grow export; scene compile check turntable shader soak cells import metaballs terrain airlock bench lookbook shade gallery
        sketchbook; card call chain build test exam fuzz suggest bench author admit export import art-check art-grow grow verify funnel prune
        undo canary; playbooks eval draft mine kata lesson small; lib inject draft admit grow; mcp serve new register; automations draft
        set export import flow redraft propose nudge; init; shape; prove; dev""",
    "it files a request, a note, a message or a record, which the lead reads and judges": """
        intake; capture; ask; decide; scout; council; outcomes; surprise; log; checkpoint; friction; relate; triage; adopt; deps; keeper; landscape;
        research add ask; evals add; bus send; hand give take; conductor remote; jobs add end wait; lease take drop; orders add rm
        run; lessons score unretire; concerns sweep; round close revert; inbox swipe pick
        prefer sweep; profile edit rebuild rule verdict; taste -; notify; say; wait;
        oversee; second plan cheapest rival debate session; session share _run; goal link; fix add rm; headroom;
        workers agent; deferred review; blocked review
        -; big expand run sync adopt fold""",
    "it works Sampo's own research and exams inside their share of the spend; a page goes out, and a model goes live, by a bar or a grant of its own": """
        genesis init put step draft spec select confirm seed drift sweep exam frontier novelty grow steer review moonshot underworld towers
        export live; kalevala start watch step gen pause; steward dup train labels stall head retrain exam""",
    "it writes the caller's own task (cli._refuse_builder_write), or a task no lane works; it lets a member of its own batch go": """
        batch; task dissent plan expand split follow revert submit new ac evidence wait prove log hypo note assume block escalate; plan4; close4; focus""",
    "it starts work or spends inside limits a lane does not move, and what comes back is reviewed": """
        code; sealed; draft; evolve; automations approve trust; check run affected -; sentinel; pipewatch run once; loop round yield; lane new
        brief resume recover race claim unclaim start fixes local resolve pilot sync andon stale prune""",
    "it runs the command it is given, which is asked on its own (the same session stands above it)": "at; quiet; do",
    "it only holds more: it stops, revokes, or keeps private": """
        trust off; standing off; safe off; pause on; private add; sensitive on; approve-reads off; claude-bench off; posture full; risk on; rule
        add; vetoes restore; sandbox on learn run; config pin""",
    "it keeps Sampo's own files or this machine, for every session alike": """
        tidy; oops; machine; install-user; uninstall-user; orphans; migrate home plugins -; flame on off always; compact-output on off shadow;
        settings set export import undo bisect profile chords macro newcomer; home export; sync import
        export""",
}
# held by a check of its own inside the verb: the call that must be refused (TID: the lane's own task)
INSIDE = {
    "task finding": ["task", "finding", "TID", "intent", "rejected", "no"], "task finish": ["task", "finish", "TID", "--audit", "self: ok"],
    "task done": ["task", "done", "TID"], "task drop": ["task", "drop", "TID", "no"], "task audit": ["task", "audit", "TID", "intent", "x", "ok"],
    "task auto": ["task", "auto", "TID", "--step", "1", "--run", "true"], "task set": ["task", "set", "TID", "approved=true"],
    "task step": ["task", "step", "TID", "unchanged", "1", "--why", "none needed"], "task unblock": ["task", "unblock", "TID"],
    "task defer": ["task", "defer", "TID", "later"], "check add": ["check", "add", "true"], "check rm": ["check", "rm", "x"],
    "check ambient": ["check", "ambient", "off"], "check onwrite": ["check", "onwrite", "off"], "drive on": ["drive", "on"],
    "drive off": ["drive", "off"], "autonomy standard": ["autonomy", "standard"], "autonomy -": ["autonomy", "standard", "--standing"],
    "ship": ["ship"], "recover": ["recover", "--done"]}
# the guard keeps these for the user, or judges their later words itself: fmguard.USER_ONLY_FM and FM_GATED. Here: those of a flag, by verb
GUARD_FLAGS = {"accounts", "connect", "localruns", "rollback", "update", "instructions revert", "taste compile", "factory", "gate set", "gate answer"}


def leaves(parser):
    """{"verb" or "verb word"}: the verb's subcommands, or the choices of its first argument (`-`: it may be left out)."""
    subs, out = lambda x: next((a for a in x._actions if isinstance(a, argparse._SubParsersAction)), None), set()
    for name, sub in {id(v): (k, v) for k, v in reversed(subs(parser).choices.items())}.values():  # an alias shares its parser: the first name
        if inner := subs(sub):
            words = {id(v): k for k, v in reversed(inner.choices.items())}.values()
        else:
            first = next((a for a in sub._actions if not a.option_strings), None)
            words = [] if first is None or not first.choices else [*first.choices, *(["-"] if first.nargs in ("?", "*") else [])]
        out |= {f"{name} {w}" for w in words} or {name}
    return out


def rows(text):
    for entry in filter(None, (" ".join(x.split()) for x in text.split(";"))):
        verb, *words = entry.split(" ")
        yield from ([f"{verb} {w}" for w in words] or [verb])


def held(have):
    """{leaf: None when the word alone is held, else the test of the call} of cli._LEAD_VERBS."""
    return {f"{v} {w}" if w else (v if v in have else f"{v} -"): when for v, words in cli._LEAD_VERBS.items() for w, when in words.items()}


def open_leaves(parser):
    """The leaves that nobody has answered for."""
    have = leaves(parser)
    user = {f"{v} {w}" for v, (words, *_) in fmguard.USER_ONLY_FM.items() for w in (words if isinstance(words, tuple) else (words,))
            if isinstance(w, str)}
    guard = {x for x in have if x in user | GUARD_FLAGS or x.split(" ")[0] in fmguard.FM_GATED | GUARD_FLAGS}
    return sorted(have - guard - held(have).keys() - INSIDE.keys() - {x for text in MAY.values() for x in rows(text)})


class LaneMay(tb._Tasks):
    session, mark = holds.OwnHolds.session, holds.OwnHolds.mark

    def test_every_verb_is_held_for_a_lane_or_says_why_not(self):
        self.assertEqual(open_leaves(cli.build_parser()), [],
                         "may a lane do this about its own work? Hold it in cli._LEAD_VERBS, or give the reason in MAY (test_lane_may.py)")

    def test_a_new_verb_and_a_new_word_are_open_until_somebody_answers(self):
        parser = copy.deepcopy(cli.build_parser())  # it is kept for the process
        subs = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
        subs.add_parser("waive-all")
        next(a for a in subs.choices["contract"]._actions if a.dest == "action").choices.append("double")
        self.assertEqual(open_leaves(parser), ["contract double", "waive-all"])

    def test_the_tables_name_what_is_there_and_say_each_thing_once(self):
        have = leaves(cli.build_parser())
        may, table = [x for text in MAY.values() for x in rows(text)], held(have)
        self.assertEqual(sorted({*may, *INSIDE, *table} - have), [], "a row for a verb that is gone, or a slip")
        self.assertEqual(sorted(x for x in {*may} if may.count(x) > 1), [], "two reasons for one verb")
        self.assertEqual(sorted(x for x in {*may, *INSIDE} if x in table and table[x] is None), [], "held, and allowed as well")
        self.assertEqual(sorted({*may} & INSIDE.keys()), [])

    def test_what_is_held_inside_a_verb_is_refused_after_a_cd(self):
        self.tid, self.lane = tb.Contract.lane_wt(self, "Work of this lane")
        self.p = c.find_project(self.repo)
        self.mark(builder="fm-builder")
        self.session(self.repo, self.repo, "task", "block", self.tid, "the vendor has not sent the key")
        for leaf, argv in INSIDE.items():
            with self.subTest(leaf=leaf):
                code, text = self.session(self.lane, self.repo, *(self.tid if w == "TID" else w for w in argv))
                self.assertNotEqual(code, 0, text)
                self.assertRegex(text, "main (thread|checkout|session)|lead|lane can't|from a lane")
