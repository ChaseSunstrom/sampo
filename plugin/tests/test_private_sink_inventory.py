"""T-5033 (a slice of T-4333): every write that lands in the repo goes through core.redact_local, or is on a reviewed list.

The private-term list (T-3529) is only worth something if no path that puts text into the repository skips it. The reader
tripwire (test_private_terms, T-4804) classifies who READS the list; this one inventories the WRITE sites: an AST walk over
every file under plugin/lib finds each place a file is written (core.write_atomic, open(..., 'w'), Path.write_text, a
copy, sync's _write) and asks two things of it:
  * is its target bound for the repo (the project root, the worktree of a draft, the .sampo mirror, CHANGELOG, docs)? A
    sink whose content is already redacted with redact_local counts as bound too: the code meant it to travel.
  * if so, is the text it writes routed through redact_local: directly, through a name assigned from it, or through a
    function of the same module that calls it (sync._outgoing), the way the known sites do (sync.py, repeats.py,
    profile.py, draft.py; release.py wraps a name it shows, not a file)?
A repo-bound write that is neither goes on REVIEWED_UNROUTED (file, function) with the reason it is safe, or is fixed. A
new sink therefore fails the build, and an entry nothing needs any more fails it too (the list never grows a ghost).
The walk is static and flow-insensitive on purpose: it follows import aliases, `x = c.write_atomic`, and local names
assigned from an expression (three hops), not a call that reaches a sink through another module's argument."""
import ast
import collections
import functools
import json
import os
import re
import unittest

from helpers import LIB, ForemanTestCase, read_text

from sampo import core as c

SINK_FUNCS = {"write_atomic": 1, "_write": 1}  # callee name -> index of the argument holding the text written
# T-15015: each module's own `_write` puts its text where its signature says: file -> (index, name) of the argument that is written.
# edit.py's first argument maps each path to its new text, and its second is the text from before the edit, kept for rollback.
WRITERS = {"edit.py": (0, "changed"), "automations.py": (2, "value"), "checkrun.py": (2, "data"), "commitments.py": (3, "texts"),
           "concerns.py": (1, "event"), "demo.py": (2, "text"), "fleet.py": (2, "by"), "grants.py": (1, "items"), "headroom.py": (1, "data"),
           "homemove.py": (1, "data"), "idle.py": (1, "data"), "louhi.py": (1, "files"), "marks.py": (2, "text"),
           "panelmotion.py": (1, "out"), "profile.py": (1, "text"), "redfirst.py": (2, "text"), "risk.py": (1, "entries"),
           "shot.py": (2, "data"), "smithbench.py": (1, "files"), "sync.py": (1, "text")}
WRITE_METHODS = {"write_text", "write_bytes"}  # Path(x).write_text(text): the target is the receiver
COPY_FUNCS = {"copy", "copy2", "copyfile", "copytree", "move", "replace", "rename"}  # (src, dst): text goes unredacted
REPO_NAMES = {"root", "repo_root", "mirror", "MIRROR"}  # a path that starts at the project's root or its .sampo mirror
REPO_ATTRS = {"root", "MIRROR"}  # p.root, c.MIRROR
REPO_WORDS = ("CHANGELOG", "README", ".sampo", "docs/")  # a literal in the path
# Not counted as repo-bound by themselves: a scratch folder (tempfile, a lane's or a bench's worktree) and a move of a file
# the repo already holds; a sink that redacts with redact_local is counted wherever it writes.
LENIENT = ("redact_display", "private_terms_lenient")  # the display reading: never what the repo gets (T-4817)

# (file, function) of a repo-bound write whose text is NOT passed through redact_local, each with why that is safe. A write
# that carries user, task or machine text does not belong here: route it (strict, so an unreadable list refuses) first.
_SCRATCH = "writes a scratch copy, a bench or exam workdir or a drill's fake repo: no file of the project's own repo"
_STATE = "writes under the project's state folder (p.dir, the louhi/exam root), which is git-ignored and never synced"
_EDIT = ("edits the project's own source at the user's command, from text the repo already held or the user gave: not "
         "machine or task text")
_STAMP = "a lock, stamp, cache or sidecar of fixed or numeric content: no text from the user, a task or the machine"
_AUTOMATIONS_STATE = ("writes under <state_dir>/automations/<repo key> (automations._dir), git-ignored and never synced: "
                      "`root` there is the project the key is made from, not where it writes")
_MSG_ID = "a commit message of fixed words and a task id or version number: no text from a person, a task or the machine"
REVIEWED_UNROUTED = {
    ("checkrun.py", "_write"): _SCRATCH + " (the one helper for every write in the copy of a commit a check runs in: it opens the "
                               "folder from the copy's root, no step through a link, and refuses one that leads out)",
    ("prove.py", "_survivor"): "T-3887: one operator turned in a source file of a throwaway copy (_copy, a temp folder of its own, "
                               "removed after the run); the project's own file is only read",
    ("sandbox.py", "_as_before"): "EDGES3: a .git a job made is renamed beside itself, out of the way of git; nothing is written",
    ("sandbox.py", "_dot"): "EDGES3: a commondir of one dot in a git dir while a job runs: no text of anybody's",
    ("callcards.py", "_first_deck"): "T-5611: the cards memo in the state folder (_shortlist_path): an empty list and a hash of the "
                                     "file listing; the walk takes the root argument for the target",
    ("callcards.py", "_shortlist"): "T-5611: the same memo in the state folder: card names, scores and a hash of the file listing",
    ("lanes.py", "_keep_scratch"): "T-12964: copies a removed lane's own notes to the project's audits folder in the state "
                                   "(p.dir/audits), created only with mode x; it reads the lane and writes nothing in it",
    ("doctor.py", "fsck"): "T-6378: opens each lock file read-write and closes it at once, to learn whether its owner still can "
                           "(no O_CREAT, no O_TRUNC); not a byte is written",
    ("bus.py", "scrub_records"): "T-12596 one-shot: writes only scrub_host_text's output (this host's name and host key "
                                 "replaced) over the tracked .sampo files; it is the scrub, not a new text",
    ("serve.py", "undo"): "commits a stopped run's own unfinished files on the task's branch in its lane (git commit --only, a fixed "
                         "message, files with secret-like names left out); Sampo writes no record text in it",
    ("cli.py", "_sibling_writes"): "T-14040: commits the task's own edits in a sibling repo (git commit of files already "
                                  "written there); Sampo writes no record text in it",
    ("lanes.py", "_sync_merge"): "T-13905: a git merge of the trunk into a lane and the commit git makes; the conflict "
                                "resolution only unions docs and sampo-py files, no Sampo text is written",
    ("movemod.py", "new_module"): "scaffolds a module the user asked for from a validated name and a one-line summary (no "
                                 "quotes or backslashes): code in the repo, no task, machine or journal text",
    ("toolcompress.py", "_store"): "T-6123: a long tool result's original bytes, kept beside the run's journal in Sampo's "
                                  "state (root_for: <journal>.originals), so the walk can't place the root; not a repo file",
    ("visuals.py", "make"): "temporary diagram and panel specs under TemporaryDirectory, checked by _words before staging",
    ("core.py", "_activate_fallback"): "Stage a private copy in the selected state fallback and write the marker "
                                      "there last. The root variable is the staging parent. No tracked file is written.",
    ("critic.py", "_gaps"): _STATE + " (verdict_path under p.dir/critic, keyed by a digest of the UI inputs)",
    ("lanes.py", "brief_copy"): _SCRATCH + " (both destinations must pass fresh git check-ignore before writing, "
                               "including the tracked-name fallback, checked by test_brief_path)",
    ("secscan.py", "_try_fix"): _SCRATCH + " (source files in prove._copy's temporary checkout only)",
    ("secscan.py", "_apply_to_tree"): _EDIT + " (replacement file bodies from the checked source edit, no report "
                                      "or journal text is added to them)",
    ("lanes.py", "_shed"): "T-8709: renames, unlinks and restores a lane's own files (git checkout-index of the "
                          "tracked blob, hard-linked back): writes no new text",
    ("genledger.py", "seal"): "T-3891: obligation ids (G0-MUST-NN) and booleans, hashed: no task or machine text; "
                              "written 0600 under the per-user sealed folder outside the repo",
    # T-7615: the sheet's svg is drawn from a spec the private-text check refuses first (readme.private_hits above)
    ("panels.py", "sheet"): "the sheet's svgs are drawn from a spec that sheet refuses first when it holds private text "
                            "(readme.private_hits), and the stem's own folder is the one the caller names",
    # T-7615: the watch's copy goes back byte for byte (shutil.copy2 of the file it saved); no text is composed here
    ("smith.py", "put_back"): "copies the watched file's own saved bytes back into the tree (copy2 then rename in); no text "
                              "is composed or sent anywhere",
    # T-5033: reviewed one by one (the write's text and folder read at the sink)
    ("bench.py", "run_case"): "a bench case's CLAUDE.md is Foreman's own rules template (fixed text) in the bench's throwaway "
                              "worktree, never the project's",
    ("core.py", "write_scratch"): "a plan draft or brief copy under .fm-scratch (T-7662: written through the folder's fd), which "
                                  "_keep_scratch_out_of_git excludes from git: scratch, never committed",
    ("core.py", "move_into_scratch"): "moves an answered andon note the repo already holds into .fm-scratch (T-7662: through the "
                                      "folder's fd), which _keep_scratch_out_of_git excludes from git: no new text",
    ("landlock.py", "_keep_anchor"): "the lane's anchor file under Sampo's state folder (core.state_dir), not the repo",
    ("landlock.py", "_record"): "the lane's in-flight record under Sampo's state folder (core.state_dir), not the repo",
    ("lanepilot.py", "_commit_fix"): _MSG_ID + " (the round number and the task id)",
    ("redfirst.py", "_put"): _SCRATCH + " (a copy of the module tree under a mkdtemp root, deleted after the run)",
    ("redfirst.py", "_run"): _SCRATCH + " (the same mkdtemp tree as _put; only the diff it returns is used)",
    ("redfirst.py", "compare_tests"): _SCRATCH + " (swaps an extracted test and its backup only inside the "
                                       "fm-compare-trees temporary directory, with links omitted on extraction)",
    ("smithbench.py", "seed_claude_meta"): _STATE + " (a bench's fake Sampo home under its own fhome)",
    ("plugins.py", "sync_toml_commands"): _EDIT + " (T-8912: the repo's own commands/*.toml written as .claude/commands/NAME.md "
                                          "from text the repo already holds)",
    ("draft.py", "ahead"): _MSG_ID + " (the draft's commit)",
    ("draft.py", "cmd_draft"): _MSG_ID + " (the draft's commit)",
    ("lanes.py", "resume"): _MSG_ID + " (the WIP commit of a stopped builder)",
    ("custompanels.py", "_edit"): _EDIT + " (one panels defs file of the project, read and rewritten under a lock)",
    ("louhi.py", "_lanes_drill"): _SCRATCH + " (a drill's fake repo commits)",
    ("louhi.py", "do"): _SCRATCH + " (a drill's fake repo commits)",
    ("louhi.py", "gate_mutations"): _SCRATCH + " (a mutation run's scratch repo commits)",
    ("release.py", "_commit"): _MSG_ID + " (Foreman VERSION)",
    ("release.py", "_push"): _MSG_ID + " (the release merge commit's message, Foreman VERSION; the tag's is in tag())",
    ("release.py", "commit"): _MSG_ID + " (Release VERSION)",
    ("rune.py", "publish"): _MSG_ID + " (a fixed genesis line)",
    ("callcards.py", "_apply_resolution"): "the bundled resolver writes only the checked replacement bytes of the "
                                           "one reviewed file, re-read under its pinned parent after the lease check",
    ("callcards.py", "_apply_locked"): _EDIT + " (a calling card's checked patch, or the prior bytes on rollback)",
    ("callcards.py", "_undo_locked"): "restores the checkout's saved bytes after verifying the applied digests, then "
                                       "updates the private undo registry under state_dir",
    ("callcards.py", "_write_case_files"): "run_tests and _file_variant each allocate a new private temporary root. "
                                              "Write each validated fixture exclusively, preserving its original bytes.",
    ("change.py", "cmd_rewrite"): _EDIT + " (fm rewrite)",
    ("change.py", "cmd_spec"): "fm spec: the user's own wish (plain, cut to 200) as the docstring of the test file they asked "
                               "for, a source file they read and commit, never a machine or task field",
    ("claims.py", "renew"): _STAMP,
    ("cli.py", "cmd_sensitive"): "the project's Claude settings: only permissions.defaultMode changes, no text from anyone",
    ("cli.py", "_git_exclude"): "adds fixed ignore patterns to .git/info/exclude, a file git never commits",
    ("cli.py", "_changelog_take_back"): "T-15691: takes the close's own lines back out of CHANGELOG.md: no new text",
    ("cli.py", "task_prove"): _SCRATCH + " (fm task prove copies the files into a worktree it checks)",
    ("cli.py", "task_prove_hunks"): _SCRATCH + " (the worktree of a hunk check)",
    ("panelmotion.py", "frame"): "returns the played svg as text to its caller and writes no file: its `_write` is the svg "
                                 "serializer appending to a list",
    ("panels.py", "sheet"): "writes the grid svg of a spec that readme.private_hits checked before the draw (refused on a "
                            "private term, home path or private address), so the labels hold none; the svg markup is not "
                            "passed through redact_local, which could rewrite its numbers",
    ("smith.py", "put_back"): "puts the file's own saved copy back where it was (the bytes watch kept): a restore with no new "
                              "text, and redact_local would change the bytes it must keep",
    ("core.py", "lane_cargo_config"): "a fixed cargo config (the lane's target folder) that is written only when git ignores it",
    ("doctor.py", "repair"): "moves a damaged file into the quarantine folder: a rename, no text is rewritten",
    ("drill.py", "__init__"): _SCRATCH,
    ("edit.py", "cmd_edit"): _EDIT + " (fm edit)",
    ("fastbuild.py", "_make_root"): _SCRATCH + " (fixed sample files for the fast-build bench)",
    ("fastbuild.py", "build_fast"): _STAMP + " (the fast build's lock)",
    ("headroom.py", "_save"): "a cache file of measured token counts, in the state folder's cache path",
    ("headroom.py", "ask"): "the model's answers to a ranked set, cached in the state folder's asked file (_asked_path under "
                            "state_dir), never a repo file",
    ("smith.py", "search_apply"): "applies a candidate's edits to its own throwaway copy of the tree, never the project's files",
    ("lanes.py", "auto_prune"): _STAMP + " (the prune stamp)",
    ("long.py", "gen"): _SCRATCH + " (a long-run bench's key file)",
    ("louhi.py", "_lean_grew"): _STATE,
    ("louhi.py", "_write"): _SCRATCH + " (the exam repos louhi renders)",
    ("louhi.py", "freeze_set"): _STATE,
    ("louhi.py", "gen"): _STATE,
    ("mint.py", "_scenario"): _SCRATCH,
    ("mint.py", "gen"): _STATE,
    ("mission.py", "compose"): "the mission and its pack go to the state folder's research/ (git-ignored), each redacted with "
                               "c.redact for the terminal it is also printed to",
    ("movemod.py", "_apply"): _EDIT + " (fm move: a module's text moves and its imports change)",
    ("movemod.py", "_rollback"): _EDIT + " (puts the original text back)",
    ("outcomes.py", "reverts"): "a cache of git-log answers (hashes, times, task ids) in the state folder",
    ("playbooks.py", "ratchet"): "playbook sizes in tokens, a number per bundled playbook: no text",
    ("prove.py", "_keep"): _STATE + " (prove-tests/)",
    ("prove.py", "_recheck"): _SCRATCH + " (a test written into a copy of the repo)",
    ("prove.py", "_written"): _SCRATCH + " (a test written into a copy of the repo)",
    ("prove.py", "self_test"): _SCRATCH + " (T-3887: Sampo's own two fixture files, under a mkdtemp folder removed after the two runs)",
    ("py.py", "heal"): "restores a crash-emptied tracked file from HEAD's own blob, byte for byte",
    ("readme.py", "diagram"): "an SVG from a spec that readme.private_hits scanned first (strict: an unreadable list raises "
                              "before the write); the text is the spec's labels, not task or machine text",
    ("panelmotion.py", "frame"): "returns the played svg as a string: its _write is the XML serializer (the name is the walk's "
                                 "sink name), not a file write",
    ("panels.py", "sheet"): "an SVG from a spec that readme.private_hits scanned first (refused when the spec holds private text, "
                            "as render is); the text is the spec's panels, not task or machine text",
    ("smith.py", "put_back"): "restores each file a stopped run edited to the bytes its own snapshot held: the project's text read "
                              "back, no new text from outside the repo",
    ("release.py", "_changelog"): "moves the file's own '## Unreleased' notes under a new version heading: no new text",
    ("release.py", "bump"): "rewrites a version number in the manifest: a version string, no text",
    ("release.py", "changelog"): "adds a version heading and today's date to the CHANGELOG: no user or task text",
    ("research.py", "cached_fetch"): "a cache of a fetched public page, in the state folder",
    ("rune.py", "_author_project"): _STATE,
    ("rune.py", "exam"): _STATE + " (the genesis exam's draft per scenario, under louhi.root)",
    ("selfgate.py", "_tree"): _SCRATCH + " (the self-gate's copy of the tree at a commit)",
    ("shape.py", "draft"): "writes a stub copied from a sibling file the repo already holds, with 'x' (never over a file)",
    ("smith.py", "_hold_tree"): _STAMP + " (a lock file)",
    ("smith.py", "_leave_out_built"): "appends fixed ignore patterns for build output to .git/info/exclude",
    ("smith.py", "_proof_before"): _SCRATCH + " (the tree as it was before the change, for the proof)",
    ("smith.py", "harness_revert"): _EDIT + " (puts the file's own bytes back)",
    ("smith.py", "keep_own"): _SCRATCH + " (the smith's own copy of the tree)",
    ("smith.py", "proof_run"): _SCRATCH,
    ("smith.py", "_kept_step"): _MSG_ID + " (T-5072: the green step's commit, the task id and fixed words; the files are the run's own)",
    ("smithbench.py", "_write"): _SCRATCH,
    ("smithmod.py", "cmd_codemod"): _EDIT + " (fm codemod)",
    ("sync.py", "export"): "the mirror's fixed README, a fixed .gitattributes line and the fleet file of drift hashes: "
                           "constants and hashes, no text of a task or a person (everything else it writes goes through "
                           "_outgoing)",
    ("sync.py", "import_"): "pulls the mirror's text INTO the local state folder: the direction is inward, and the text was "
                            "redacted when it was exported",
    ("sync.py", "move"): "renames the mirror folder and retitles its fixed README: no new text",
    ("tidy.py", "_check_memory"): "removes duplicate lines from the user's own memory index, in the state folder, after "
                                  "archiving a copy",
    ("tidy.py", "_prune_exam_work"): _STAMP + " (a prune date)",
    ("watch.py", "_git_kept"): "a cache of git-log answers (hashes, times, task ids) in the state folder",
    # T-10812: the 11 the walk named after automations.py, cardauthor.export, skillroute.seed and four commit messages landed
    # (each function read at the write, not bulk-listed)
    ("automations.py", "_write"): _AUTOMATIONS_STATE + " (_write is the one writer: <state>/automations/<key>/<name>)",
    ("automations.py", "_stamp_unlocked"): _AUTOMATIONS_STATE + " (trust.json: the sha256 of the file text the person was shown)",
    ("automations.py", "_pin_unlocked"): _AUTOMATIONS_STATE + " (scripts.json: per pinned entry the paths and sha256 of its scripts)",  # T-5476
    ("automations.py", "_store"): _AUTOMATIONS_STATE + " (verdicts.json: a command's exit code, output cut short and a time)",
    ("automations.py", "_update"): _AUTOMATIONS_STATE + " (failures.json: the failure ledger)",
    ("automations.py", "_count"): _AUTOMATIONS_STATE + " (runs.json: per event entry its name, its command as the repo's file has it, and counts)",  # T-5476
    ("automations.py", "nudge"): _AUTOMATIONS_STATE + " (the 'nudge' flag, the fixed text 'on')",
    ("automations.py", "_workflow_state"): _AUTOMATIONS_STATE + " (workflows.json: a workflow's name and the number of the step it "
                                               "waits at or had approved)",
    ("automations.py", "put"): "writes the repo's own .sampo/automations.toml: one entry the person set (or a model drafted, "
                               "written untrusted) after the policy guard and the validator passed, shown to the person whole "
                               "before trust, which stamps the sha256 of these exact bytes: redact_local would change the "
                               "commands the stamp covers",
    ("automations.py", "redraft_check"): _AUTOMATIONS_STATE + " (sketch.json: the top-level manifests' digest; redraft.json: the "
                                         "entry names queued for a re-draft)",
    ("automations.py", "propose"): _AUTOMATIONS_STATE + " (proposal.json: the proposed diff of the repo's own file, never applied "
                                   "to it; the queue is cleared)",
    ("automations.py", "trust_layer"): _AUTOMATIONS_STATE + " (layer-trust.json: the sha256 of a layer file's path and the text the "
                                       "person was shown)",
    ("automations.py", "import_profile"): "writes a validated .sampo/automations.toml from a file the user named into a repo with "
                                          "none, untrusted: the bytes are the file's own, which trust stamps as shown",
    ("automations.py", "draft_profile"): "appends the map and workflow tables a model drafted (validated, commands guarded) to the "
                                         "repo's own .sampo/automations.toml, untrusted: the same bytes put writes, so redact_local "
                                         "would change what trust stamps",
    ("cost.py", "_mark_unused"): "T-8661: puts one fixed frontmatter line into a SKILL.md of the lane's own checkout: the file's own text, no new one",
    ("cli.py", "_commit_changelog_line"): _MSG_ID + " (the CHANGELOG line's commit: task id and fixed words)",
    ("lanepilot.py", "mirror_recovery"): _MSG_ID + " (the restore commit: the task id; the files are the base's own, put back)",
    ("lanes.py", "_wip_save"): _MSG_ID + " (the WIP commit: the task id and the fixed `fm lane resume` or `fm lane recover`)",
    ("skillroute.py", "seed"): "adds the new skill's name (fm new checks it: lowercase words, at most 32) with an empty rule "
                               "list to the project's skill_triggers.json; the rows already there are kept as read",
    # T-7183: fm new writes the plugin's own scaffold or page template (fixed text, the name filled in) into the folder the
    # user gave (the project by default): repo-bound, and the text carries no user, task or private term
    ("new.py", "_scaffold"): "writes the fixed scaffold templates (the name filled in) into the folder the user gave: no user "
                             "or task text, nothing private",
    ("new.py", "cmd_new"): "writes a fixed page template into the folder the user gave (a panel: Sampo's extensions folder): no "
                           "user or task text, nothing private",
    # T-12025: a repo-bound model the walk cannot route: its text is hashed word counts (crc32 buckets, numbers only), not
    # words, but a dictionary word can be tested against the buckets, so this is an exposure to fix (T-12047), not privacy
    ("steward.py", "train"): ("writes research/models/steward.json under the project's root: a model of hashed word counts "
                              "(crc32 buckets and counts, numbers only; the label keys are fixed words)"),
    # T-14596: the walk binds this through `root` (p.root, used for the stub's path and natural_slug) but the write goes
    # under `home` (a temp child home), so it is not a repo write; the text is the lane's brief and models.json
    ("shadow.py", "_seed"): ("T-14596: copies the lane's brief (task text) and models.json into the child's mkdtemp home "
                             "(home/.claude/foreman, T-7829, T-7981), never a repo file"),
}

# T-14853: how many repo-bound writes a reviewed (file, function) holds. A reviewed function with no entry here holds
# one; a second unrouted write added to it fails over_reviewed until it is reviewed and its count raised here.
REVIEWED_SINK_COUNT = {
    ("checkrun.py", "_write"): 2,  # a link or a file, both in the folder it opened
    ("sandbox.py", "_dot"): 2,  # the same line: written under a name of its own, then linked
    ("toolcompress.py", "_store"): 2,  # the temporary file's write and its rename, both into the run's originals folder
    ("automations.py", "propose"): 2,
    ("automations.py", "redraft_check"): 3,
    ("callcards.py", "_apply_locked"): 2,
    ("change.py", "cmd_rewrite"): 2,
    ("cli.py", "task_prove"): 4,  # T-15131: the write of _with_tests_file into the start-commit worktree: the start commit's own file plus a fixed `mod tests;` declaration (or that file with its inline test section replaced), in a scratch worktree removed after the run. No private text can reach it. A tracked link that leaves the worktree is removed before each write (_own_path)
    ("core.py", "_activate_fallback"): 2,
    ("genledger.py", "seal"): 2,
    ("landlock.py", "_keep_anchor"): 3,
    ("landlock.py", "_record"): 2,
    ("lanes.py", "_shed"): 2,
    ("louhi.py", "do"): 2,
    ("mint.py", "_scenario"): 3,
    ("mission.py", "compose"): 2,
    ("movemod.py", "_apply"): 2,
    ("new.py", "_scaffold"): 2,
    ("new.py", "cmd_new"): 3,
    ("plugins.py", "sync_toml_commands"): 2,
    ("prove.py", "_keep"): 2,
    ("prove.py", "_written"): 2,
    ("py.py", "heal"): 2,
    ("redfirst.py", "_put"): 2,
    ("redfirst.py", "compare_tests"): 2,
    ("rune.py", "exam"): 3,
    ("shadow.py", "_seed"): 2,
    ("smith.py", "keep_own"): 2,
    ("smith.py", "put_back"): 2,
    ("smithmod.py", "cmd_codemod"): 2,
    ("steward.py", "train"): 2,
    ("sync.py", "export"): 3,
    ("sync.py", "move"): 8,
}


_WALKED = {}  # tree -> (every node, {child: parent}, {function: the calls inside it, nested functions' too})


def _walked(tree):
    """One ast.walk per tree for the whole run: the walks of 178 modules dominate the time otherwise."""
    got = _WALKED.get(tree)
    if got is None:
        nodes = list(ast.walk(tree))
        parents = {ch: n for n in nodes for ch in ast.iter_child_nodes(n)}
        calls = {n: [] for n in nodes if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for n in nodes:
            if isinstance(n, ast.Call):
                up = parents.get(n)
                while up is not None:
                    if up in calls:
                        calls[up].append(n)
                    up = parents.get(up)
        got = _WALKED[tree] = (nodes, parents, calls)
    return got


def _alias_map(tree):
    """{local name: the name it stands for}: `from m import write_atomic as wa`, and `wa = c.write_atomic`."""
    nodes = _walked(tree)[0]
    alias = {a.asname: a.name for n in nodes if isinstance(n, ast.ImportFrom) for a in n.names if a.asname}
    for n in nodes:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            v = n.value
            if isinstance(v, ast.Attribute):
                alias[n.targets[0].id] = v.attr
            elif isinstance(v, ast.Name):
                alias[n.targets[0].id] = alias.get(v.id, v.id)
    return alias


def _callee(call, alias):
    fn = call.func
    if isinstance(fn, ast.Attribute):
        return fn.attr
    return alias.get(fn.id, fn.id) if isinstance(fn, ast.Name) else ""


def _text_at(call, name, f, alias):
    """(index, whether that is known) of the argument a sink call writes. `_write` is each module's own function: the one of
    this file, or of the module it is asked of (edit._write)."""
    if name == "_write":
        of = call.func.value if isinstance(call.func, ast.Attribute) else None
        home = f if of is None else alias.get(of.id, of.id) + ".py" if isinstance(of, ast.Name) else ""
        if home in WRITERS:
            return WRITERS[home][0], True
    return SINK_FUNCS[name], False


def _functions(tree):
    return list(_walked(tree)[2])


_ASSIGNS = {}  # function node -> {name: [expressions]}: keyed by the node itself, which keeps it alive (an id could be reused)


def _assigned(func, name):
    """Every expression the function assigns to `name` (flow-insensitive): =, :=, +=, annotated, `with … as`."""
    table = _ASSIGNS.get(func)
    if table is None:
        table = _ASSIGNS[func] = {}
        for n in ast.walk(func):
            if isinstance(n, ast.Assign):
                for t in n.targets:
                    for m in ast.walk(t):  # a, b = x and x[k] = y: every name bound on the left reads from the right
                        if isinstance(m, ast.Name) and isinstance(m.ctx, ast.Store):
                            table.setdefault(m.id, []).append(n.value)
            elif isinstance(n, (ast.For, ast.AsyncFor, ast.comprehension)):
                for m in ast.walk(n.target):
                    if isinstance(m, ast.Name):
                        table.setdefault(m.id, []).append(n.iter)
            elif isinstance(n, (ast.AugAssign, ast.AnnAssign)) and isinstance(n.target, ast.Name) and n.value is not None:
                table.setdefault(n.target.id, []).append(n.value)
            elif isinstance(n, ast.NamedExpr):
                table.setdefault(n.target.id, []).append(n.value)
            elif isinstance(n, ast.With):
                for i in n.items:
                    if isinstance(i.optional_vars, ast.Name):
                        table.setdefault(i.optional_vars.id, []).append(i.context_expr)
            # T-5292: a binding the walk cannot place. An item or attribute store (d[0] = x, d.k = x) changes what d holds
            # without rebinding it; an import, except-as, def or class name takes a value the walk never sees.
            elif isinstance(n, (ast.AugAssign, ast.AnnAssign)) and not isinstance(n.target, ast.Name):
                _mark_unplaced(n.target, table)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                for a in n.names:
                    if a.name != "*":
                        table.setdefault(a.asname or a.name.split(".")[0], []).append(_UNPLACEABLE)
            elif isinstance(n, ast.ExceptHandler) and n.name:
                table.setdefault(n.name, []).append(_UNPLACEABLE)
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                table.setdefault(n.name, []).append(_UNPLACEABLE)
            if isinstance(n, ast.Assign):
                for t in n.targets:
                    _mark_unplaced(t, table)
    return table.get(name, [])


_UNPLACEABLE = ast.Name(id="?", ctx=ast.Load())  # T-5292: a value the walk cannot place; never local, never repo-named


def _mark_unplaced(target, table):
    """T-5292: each store into an item or attribute of a name (d[0] = x, d.k = x, a[i].k = x) marks that name unplaceable."""
    for m in ast.walk(target):
        if isinstance(m, (ast.Subscript, ast.Attribute)) and isinstance(m.ctx, ast.Store):
            base = m
            while isinstance(base, (ast.Subscript, ast.Attribute)):
                base = base.value
            if isinstance(base, ast.Name):
                table.setdefault(base.id, []).append(_UNPLACEABLE)


def _nodes(expr, func, hops=3, through_attr=True):
    """expr's nodes, and those of the expressions its local names were assigned from (`hops` deep). through_attr False:
    a name only used as `p.dir` is not followed (p = Project(root) says nothing about where p.dir is)."""
    seen, todo, out = set(), [(expr, hops)], []
    while todo:
        e, left = todo.pop()
        based = set() if through_attr else {id(a.value) for a in ast.walk(e) if isinstance(a, ast.Attribute)}
        for n in ast.walk(e):
            out.append(n)
            if isinstance(n, ast.Name) and left and func is not None and id(n) not in based and (n.id, left) not in seen:
                seen.add((n.id, left))
                todo += [(v, left - 1) for v in _assigned(func, n.id)]
    return out


def _routers(trees):
    """{(file, function)} that call redact_local (its alias too) and never the lenient reading: what a write may call to
    have its text routed (sync._outgoing, profile.scrub)."""
    out = set()
    for f, tree in trees.items():
        if f == "core.py":
            continue
        alias = _alias_map(tree)
        for fn, inside in _walked(tree)[2].items():
            calls = [_callee(n, alias) for n in inside]
            if "redact_local" in calls and not set(calls) & set(LENIENT):
                out.add((f, fn.name))
    return out


def _route_keys(nodes, f, alias):
    """Collect only candidate names. A scrubber in another module may be visited later."""
    keys = set()
    for n in nodes:
        if not isinstance(n, ast.Call):
            continue
        name = _callee(n, alias)
        if name == "redact_local":
            return None  # direct call
        keys.add((f, name))
        if isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name):
            keys.add((n.func.value.id + ".py", n.func.attr))
    return keys


def _repo_bound(nodes):
    for n in nodes:
        if isinstance(n, ast.Name) and n.id in REPO_NAMES or isinstance(n, ast.Attribute) and n.attr in REPO_ATTRS:
            return True
        if isinstance(n, ast.Attribute) and n.attr == "out" and isinstance(n.value, ast.Name) and n.value.id == "args":
            return True  # T-6772: a command's --out is a path the user gave, which may be in the repo (names from it follow)
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and any(w in n.value for w in REPO_WORDS):
            return True
    return False


STATE_ATTRS = {"dir", "state"}  # p.dir: the state folder
STATE_CALLS = {"state_dir", "mkdtemp", "gettempdir", "mkstemp", "TemporaryDirectory", "NamedTemporaryFile", "home",
               "expanduser", "scratch",
               # T-5033 ratchet: state helpers that only ever return a state, home or install-manifest path. base() is
               # cardauthor's callcards folder under state_dir(); foreman_home() is Foreman's machine home (slug aliases);
               # paths() is setup's install paths, whose written keys (settings, CLAUDE.md, manifest) sit under home or state
               "base", "foreman_home", "paths",
               # T-8475: cpu's one state file, <state_dir>/cpu.json (_state_path; cpu's writes all go through it).
               # Only the qualified cpu name: a bare `_state` also matches lanepilot's unrelated _state(main, b)
               "_state_path"}
# T-10249: the systemd user unit folder and the watcher's unit path, both under home (the writes of run_service_on,
# service_on and start). Keyed by the file that defines them (file: names), never by a bare name: a unit_dir() or
# _service_path() call anywhere else is not exempt. sentinel reaches the folder as sv.unit_dir (dotted).
# T-11021: core's fair_lock ticket folder (_fair_queue: the lock's directory, which callers hand in as a state folder)
STATE_HELPERS = {"serve.py": {"unit_dir", "_run_unit_path"}, "sentinel.py": {"_service_path", "sv.unit_dir"}, "core.py": {"_fair_queue"},
                 "lanes.py": {"_pm_runner_path", "work.workspace"},  # p.dir/postmerge and state_dir's task workspace
                 "lanepilot.py": {"_pending_path"},  # _aside_path(p, tid) under p.dir, with a .pending suffix
                 "critic.py": {"_keyfile"},  # under the account's config directory
                 "settings.py": {"_state_file"},  # siblings of the settings history under core.state_dir()
                 "cardauthor.py": {"cc.authored_dir"},  # checked against callcards.py below
                 # T-12025: moonscale._dir is p.dir's research/genesis/moons (moonground's grading ledger)
                 "hooks.py": {"_outline_seen"}, "moonground.py": {"_path", "moonscale._dir"}}  # T-11363: the first-read marker and the moon grounding file, both under the state folder
STATE_NAMES = {"tmp", "tmpdir", "tmp_dir", "scratch", "state", "state_dir", "folder_state", "TMP", "STATE",
               "state_path"}  # T-7181: wt and lane name worktrees, not state, so a write under them is not known local  # T-7181: wt and lane name worktrees, not state, so a write under them is not known local  # headroom._write: its callers pass only the state folder's cache and asked files


def _is_path_join(n):
    return isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "join" \
        and ast.unparse(n.func.value) in ("os.path", "posixpath")


def _relative_text(s):
    """A literal that cannot leave the folder it is joined to: not absolute, no `..` step."""
    return bool(s) and not s.startswith(("/", "\\")) and ".." not in re.split(r"[\\/]", s)


_CONSTS = {}  # the module under the walk: a name bound once at its top level and nowhere else -> the value


def _module_constants(tree):
    """{name: value} for each name the module binds by one plain assignment and no function rebinds with `global`."""
    values, stores, todo = {}, collections.Counter(), list(tree.body)
    moved = {g for n in ast.walk(tree) if isinstance(n, ast.Global) for g in n.names}
    while todo:
        n = todo.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            stores[n.name] += 1
            continue
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            stores.update(a.asname or a.name.split(".")[0] for a in n.names)
        if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
            stores[n.id] += 1
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            values[n.targets[0].id] = n.value
        todo.extend(ast.iter_child_nodes(n))
    return {k: v for k, v in values.items() if stores[k] == 1 and k not in moved}


def _takes(func, name):
    a = func.args
    return name in {x.arg for x in [*a.posonlyargs, *a.args, *a.kwonlyargs, a.vararg, a.kwarg] if x is not None}


class _ByBase:
    """While on, a later part the walk cannot read counts as relative: what is left unplaced has no placed base either."""
    on = False


def _by_base(ask):
    _ByBase.on = True
    try:
        return ask()
    finally:
        _ByBase.on = False


def _relative_part(p, func, hops=3):
    """T-5292: a later part of os.path.join that the walk can show is relative: a relative literal, an f-string that starts
    with one, a constant of the module that is one, or a name every one of whose assignments is such a part. A bare name may hold an absolute path, and
    os.path.join then drops its base."""
    if isinstance(p, ast.Constant) and isinstance(p.value, str):
        return _relative_text(p.value)
    if _ByBase.on:
        return True
    if isinstance(p, ast.JoinedStr):
        texts = [v.value for v in p.values if isinstance(v, ast.Constant)]
        return bool(p.values) and isinstance(p.values[0], ast.Constant) and _relative_text(texts[0]) \
            and not any(".." in re.split(r"[\\/]", t) for t in texts)
    if isinstance(p, ast.Name) and func is not None and hops:
        vals = _assigned(func, p.id)
        if not vals and p.id in _CONSTS and not _takes(func, p.id):
            v = _CONSTS[p.id]
            return isinstance(v, ast.Constant) and isinstance(v.value, str) and _relative_text(v.value)
        return bool(vals) and all(_relative_part(v, func, hops - 1) for v in vals)
    return False


def _join_local(call, func, local_fns, state):
    """T-5292: os.path.join is local by its base: the base is provably local and every later part is relative. (Before,
    any p.dir anywhere in the call passed, so os.path.join(p.dir, checkout) with an absolute checkout was called local.)"""
    if not call.args or call.keywords or any(isinstance(a, ast.Starred) for a in call.args):
        return False
    base, parts = call.args[0], call.args[1:]
    if not all(_relative_part(p, func) for p in parts):
        return False
    if func is not None:
        return _local_return(base, func, 3, state, local_fns)
    return _provably_local(list(ast.walk(base)), local_fns, state)


def _provably_local(nodes, local_fns=(), state=(), func=None):
    """A target the walk can show is under the state folder, a temp folder or home (never the repo's tree): a path built
    from p.dir, state_dir(), tempfile, or a name that says so. Anything else is treated as maybe-the-repo (review: the
    REPO_NAMES list alone misses an unlisted variable or a helper-built path). local_fns: the helpers of the same file
    whose every return is provably local (see _local_helpers). state: STATE_HELPERS of that file, matched as written (a
    bare name, or a dotted module.name), never by the attribute name alone. func: the enclosing function, to follow names."""
    if any(n is _UNPLACEABLE for n in nodes):
        return False  # T-5292: the path reaches a name rebound or stored into in a way the walk cannot place
    if any(isinstance(n, ast.Constant) and isinstance(n.value, str) and ".." in re.split(r"[\\/]", n.value) for n in nodes):
        return False  # T-9982: a ../ step in a literal that is no join part (a concatenation, an f-string) leaves p.dir
    if any(_is_path_join(n) and not _join_local(n, func, local_fns, state) for n in nodes):
        return False  # a join whose base or parts the walk cannot place makes the whole path unplaced
    for n in nodes:
        if isinstance(n, ast.Attribute) and n.attr in STATE_ATTRS:
            return True
        if isinstance(n, ast.Call):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            dotted = f"{f.value.id}.{name}" if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else name
            if name in STATE_CALLS | set(local_fns) or dotted in local_fns or dotted in state:
                return True
        if isinstance(n, ast.Name) and n.id in STATE_NAMES:
            return True
    return False


def _local_return(expr, func, hops=3, state=(), local_fns=()):
    """A returned expression is local when it is built from a state path (as before), or when it is a name none of whose
    assignments in the function is a non-local expression (flow-insensitive, `hops` deep: `d = os.path.join(p.dir, …);
    return d`). A name with no assignment in the function (a parameter) is not local. state: the file's STATE_HELPERS.
    local_fns: its helpers whose every return is local, for a base such as _dir(p)."""
    if _provably_local(list(ast.walk(expr)), local_fns, state):
        return True
    if isinstance(expr, ast.Name) and hops:
        # A parameter is never local, even when the function reassigns it (`p = os.path.join(p.dir, x)`): its value is the caller's.
        params = {a.arg for a in [*func.args.posonlyargs, *func.args.args, *func.args.kwonlyargs]}
        params |= {a.arg for a in (func.args.vararg, func.args.kwarg) if a is not None}
        if expr.id in params:
            return False
        vals = _assigned(func, expr.id)
        return bool(vals) and all(_local_return(v, func, hops - 1, state, local_fns) for v in vals)
    return False


def _local_helpers(tree, state=()):
    """T-5033: the functions of one file whose every return is provably local, so a call to one (_path(p) returning
    os.path.join(p.dir, …)) is a state path. A helper with any return the walk cannot place is not one: it stays unplaced.
    One level: a helper that returns another helper's path is not followed."""
    out = set()
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef):
            rets = [r.value for r in ast.walk(fn) if isinstance(r, ast.Return) and r.value is not None]
            if rets and all(_local_return(r, fn, state=state) for r in rets):
                out.add(fn.name)
    return out


def _argv_items(args):
    """The argv a call passes, flattened in order: a list or tuple literal's items, and a starred one's (T-7615, T-7617).
    A starred run that is not a literal stays one item: unknown content, never dropped."""
    out = []
    for a in args:
        if isinstance(a, ast.Starred) and isinstance(a.value, (ast.List, ast.Tuple)):
            out.extend(_argv_items(a.value.elts))
        elif isinstance(a, (ast.List, ast.Tuple)):
            out.extend(_argv_items(a.elts))
        else:
            out.append(a)
    return out


def _commit_message(call, name):
    """git commit -m / -qm / -am / merge -m / tag -a -m: the message argument (it lands in the repo's history), whether
    the argv is passed as separate arguments, one list or tuple, or starred."""
    items = _argv_items(call.args)
    words = [a.value for a in items if isinstance(a, ast.Constant) and isinstance(a.value, str)]
    if not ({"commit", "merge", "tag"} & set(words)):
        return []
    out = []
    for i, a in enumerate(items[:-1]):
        if isinstance(a, ast.Constant) and isinstance(a.value, str) and re.fullmatch(r"-[a-zA-Z]*m", a.value):
            out.append(items[i + 1])
    return [a for a in out if not isinstance(a, ast.Constant)]  # a fixed message carries no text from anywhere


def _write_mode(call):
    mode = call.args[1] if len(call.args) > 1 else next((k.value for k in call.keywords if k.arg == "mode"), None)
    if mode is None:
        return False
    return not isinstance(mode, ast.Constant) or not isinstance(mode.value, str) or bool(set(mode.value) & set("wax+"))


def _is_os(call):
    return isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name) and call.func.value.id == "os"


def _os_write_flags(call):
    """os.open(path, flags): a write when the flags name WRONLY, RDWR, CREAT, APPEND or TRUNC."""
    flags = ast.unparse(call.args[1]) if len(call.args) > 1 else ""
    return any(w in flags for w in ("WRONLY", "RDWR", "CREAT", "APPEND", "TRUNC"))


def _written_in(call, func, parents):
    """What an open(...) write puts in the file: the arguments of every .write(...) / json.dump(...) inside its `with`
    (the whole function when it is not in one)."""
    scope = parents.get(call)
    while scope is not None and not isinstance(scope, (ast.With, ast.FunctionDef, ast.AsyncFunctionDef)):
        scope = parents.get(scope)
    scope = scope if isinstance(scope, ast.With) else func
    out = []
    for n in ast.walk(scope) if scope is not None else []:
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("write", "writelines", "dump"):
            out += n.args[:1]
    return out


def _fd_target(expr, func, alias):
    """T-7180: where an fd written through os.fdopen lands. A name the function assigns from tempfile.mkstemp(dir=X) lands
    in X (the folder is what decides whether it is the repo's, and mkstemp itself is scratch to the walk); any other fd
    is traced as its expression (os.open(path, …) carries its path)."""
    if isinstance(expr, ast.Name) and func is not None:
        for v in _assigned(func, expr.id):
            if isinstance(v, ast.Call) and _callee(v, alias) == "mkstemp":
                dirs = [k.value for k in v.keywords if k.arg == "dir"]
                if dirs:
                    return dirs
    return [expr]


def _sites(f, tree, targets, no_base=None):
    """Reduce one module to names, numbers and flags shared by both inventory checks. no_base, a set, gets each function
    with a write whose target has no placed base (the others' only gap is a later part of a join)."""
    alias = _alias_map(tree)
    nodes, parents, _ = _walked(tree)
    state = STATE_HELPERS.get(f, set())  # T-10249: this file's own unit-folder helpers, by file
    _CONSTS.clear()
    _CONSTS.update(_module_constants(tree))
    local_fns = _local_helpers(tree, state)
    based_fns = _by_base(lambda: _local_helpers(tree, state)) if no_base is not None else ()

    def enclosing(node):
        while node in parents and not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            node = parents[node]
        return node if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else None

    for n in nodes:
        if not isinstance(n, ast.Call):
            continue
        name, fn = _callee(n, alias), enclosing(n)
        if name in SINK_FUNCS and (len(n.args) > 1 or n.keywords or any(isinstance(a, ast.Starred) for a in n.args)):
            # review: a text passed by keyword or unpacked is still the text; with the shape unknown, every argument
            # is both the target and the content
            plain = [a for a in n.args if not isinstance(a, ast.Starred)]
            at, known = _text_at(n, name, f, alias)
            if n.args and len(plain) == len(n.args) and (known or len(n.args) > at):  # a known one may take its text by keyword, or none
                target, content = [n.args[0]], n.args[at:at + 1] + [k.value for k in n.keywords]
            else:
                every = list(n.args) + [k.value for k in n.keywords]
                target, content = every, every
        elif _commit_message(n, name):
            target, content = [], _commit_message(n, name)
        elif name in WRITE_METHODS and isinstance(n.func, ast.Attribute):
            target, content = [n.func.value], n.args[:1]
        elif name == "open" and n.args and (_write_mode(n) if not _is_os(n) else _os_write_flags(n)):
            target, content = [n.args[0]], _written_in(n, fn, parents)
        elif name == "fdopen" and n.args and _write_mode(n) and _written_in(n, fn, parents):
            # T-7180: tempfile.mkstemp(dir=X) + os.fdopen(fd, "w").write(body) is a write where the text is written; a
            # handle handed back with no write in its scope (serve's lock and lane-output wrappers) is not one: its file
            # was opened, and the walk sees that open where it happens
            target, content = _fd_target(n.args[0], fn, alias), _written_in(n, fn, parents)
        elif name in COPY_FUNCS and len(n.args) > 1 and isinstance(n.func, ast.Attribute) \
                and isinstance(n.func.value, ast.Name) and n.func.value.id in ("shutil", "os"):
            target, content = [n.args[1]], []  # a copy has no text to redact: never routed
        else:
            continue
        body = [m for e in content for m in _nodes(e, fn)]
        keys = _route_keys(body, f, alias)
        paths = [list(_nodes(t, fn, through_attr=False)) for t in target]
        bound = not paths or any(_repo_bound(path) for path in paths)
        strict = bound or any(not _provably_local(path, local_fns, state, fn) for path in paths)
        site = f, fn.name if fn is not None else ""
        if strict and no_base is not None and (bound or _by_base(
                lambda: any(not _provably_local(path, based_fns, state, fn) for path in paths))):
            no_base.add(site)
        if targets is not None and site in CHECKED_TARGETS:
            targets.setdefault(site, []).extend(ast.unparse(t) for t in target)
            # A relative name passed to write_atomic or os.open is only half the destination.
            targets[site].extend(ast.unparse(k) for k in n.keywords if k.arg in ("dirfd", "dir_fd"))
        yield (*site, n.lineno, bound, strict, keys)


def _inventory(modules, targets=None, no_base=None):
    """Drop each syntax tree and its node indexes before loading the next one."""
    routers, sites = set(), []
    for name, tree in modules:
        try:
            routers.update(_routers({name: tree}))
            sites.extend(_sites(name, tree, targets, no_base))
        finally:
            _WALKED.clear()
            _ASSIGNS.clear()
            _CONSTS.clear()
            del tree

    def result(strict):
        sinks = []
        for f, fn, line, bound, conservative, keys in sites:
            routed = keys is None or not keys.isdisjoint(routers)
            sinks.append((f, fn, line, routed or (conservative if strict else bound), routed))
        return sinks, {(f, fn) for f, fn, _, bound, routed in sinks if bound and not routed}

    return result(False), result(True), routers


def sink_findings(trees, strict=False, targets=None):
    """Analyze a supplied fixture with the same rules used for the full library."""
    normal, conservative, _ = _inventory(sorted(trees.items()), targets)
    return conservative if strict else normal


def _lib_module(name):
    return ast.parse(read_text(os.path.join(LIB, "sampo", name)))


@functools.lru_cache(maxsize=1)
def _library():
    """Keep only the shared findings, routers and observed destinations for both library checks."""
    paths = {f: os.path.join(d, f) for d in (os.path.join(LIB, "sampo"), LIB) for f in os.listdir(d)
             if f.endswith(".py")}
    targets, no_base = {}, set()
    modules = ((f, ast.parse(read_text(paths[f]))) for f in sorted(paths))
    normal, strict, routers = _inventory(modules, targets, no_base)
    return normal, strict, routers, targets, no_base


# the sites the task names (sync.py ~269 and ~375, repeats.py ~274 and ~305, draft.py ~170): the walk must see each as a
# routed write, and each router it names as one, or it has stopped looking. release.py ~545 wraps a name it shows (a router,
# not a file it writes); profile.py ~140 is the scrub its callers write through.
KNOWN_ROUTED = {("sync.py", "export"), ("repeats.py", "file"), ("repeats.py", "draft"), ("draft.py", "ahead"),
                ("cli.py", "_changelog_line"), ("cli.py", "_commit_task")}  # T-6772: the CHANGELOG and commit-line writers
KNOWN_ROUTERS = {("sync.py", "_outgoing"), ("profile.py", "scrub"), ("release.py", "shown")}

# T-9977: writes the walk cannot place (the target is a name, a helper's return or an attribute it does not follow), read
# by hand: each one's target is a state, temp or scratch path, and what it writes is the project's own state or a redacted
# run output. The walk cannot show these, so they are reviewed here rather than counted; a function the walk does place
# drops out of this list (the stale check below), and a new one must be read the same way.
REVIEWED_PLACED = {
    ("landlock.py", "_read_only_view"): "T-14434: the child's own /proc/self/uid_map, gid_map and setgroups, which are the kernel's: its "
                                        "uid and gid numbers and a fixed word, no file on disk and no text of a session",
    **{("checkrun.py", fn): "writes only through checkrun._write, which opens the folder from the root of the copy one run of a check "
                            "gets, no step through a link, and refuses one that leads out of it"
       for fn in ("_as_at_base", "_copy", "_put", "_unlinked", "export")},
    ("budget.py", "_save_agent"): "spend-reservations/paid/node-*.json in the state folder (its two callers join it to _path, from c.state_dir()): "
                                  "one agent charge in a 0600 file: project, task, role, model, amounts and times, no text of a session",
    ("checkguard.py", "decide"): "checkwriter/<task>.runs.json in the state folder (_runs, from p.dir): hashes of the trees an owner's "
                                 "check passed on, no text",
    ("checkwriter.py", "_save"): "checkwriter/<task>.json in the state folder (_record, from p.dir): the check a model wrote for a task, the "
                                 "names of its tests, the mistake it names, why it was refused, and until its proof has run the raw reply; "
                                 "state folder only, never committed: only the check reaches the lane, through place()",
    ("lanes.py", "_builder_there"): "builder-spend/<random id> under p.dir (_open_receipts lists that folder and takes only such names), mode 0600: the "
                                    "same receipt with the process that runs added; it holds a task's id, numbers, a host's id and a process, no text",
    ("lanes.py", "patch_run"): "T-6470: <task>.patch under p.dir/audits: the file the caller gave, byte for byte, because git applies it from there; state "
                               "folder only, sync mirrors no audits. The other write, the commit made of it, takes its message from _patch_msg (routed)",
    ("artexam.py", "make"): "T-15254: exam/art/<model>/<brief> under p.dir (cmd's place): the guide's own files and the pages a model drew for a fixed brief",
    ("artexam.py", "shots"): "T-15254: the pictures of those pages, beside them in the state folder",
    ("leadexam.py", "deliver"): "T-15253: a git bundle of the project's own past commits, in the exam's temporary folder, which only its sandbox sees",
    ("leadexam.py", "make"): "T-15253: exam/lead/request-N/key.json under p.dir: past commits, their tests and their own task text; never committed",
    ("reviewexam.py", "make"): "T-15429: exam/review/request-N/key.json under p.dir: the same for the review exam; never committed",
    ("reviewexam.py", "grade"): "T-15429: the tests a model wrote, put into two temporary trees that are graded and thrown away",
    ("papersexam.py", "opened"): "T-15513: made-up papers in a temporary folder the model works in",
    ("planexam.py", "work"): "T-15756: a made-up refit's files in the exam's temporary folder, which the model works in",
    ("reviewexam.py", "check"): "T-15429: the project's own past tests, put into a temporary tree",
    ("libgrow.py", "note"): "T-15256: lib-grow in the state folder, or the folder the user names with --into: a topic's name and what became of it",
    ("libgrow.py", "one"): "T-15256: a card about a public topic, from a prompt that holds the topic and other cards' names only, in that same folder",
    ("sealed.py", "copy_tree"): "T-15227: a copy of a tree the model works on, made beside it in the run's own temporary folder",
    ("sealed.py", "lay_over"): "T-15227: a file of a change, put into such a copy to try it",
    ("sealed.py", "write"): "T-15227: a file the model writes in its own copy of the repository; it reaches the project as a patch, which the user or a lane takes",
    ("lanepilot.py", "_andon_settle"): "T-9007: ANDON.md at the lane's root, the note its agent left there, with Sampo's question and answer put above it. "
                                       "The note can hold anything, so what counts is where it lies: core.SCRATCH_EXCLUDES keeps the file out of git, "
                                       "a close whose change holds it is refused (cli.py) and a big task's branch drops it (big.py)",
    ("pilotsig.py", "andon_withdraw"): "T-9007: the same ANDON.md, with Sampo's lines above the agent's note taken off again; nothing is added",
    ("treerun.py", "locked"): "T-15274: the lock file of one TREE, tree/<id> under p.dir, or ~/.cache/sampo-tree/<id> on the machine it works on",
    ("treerun.py", "snapshot"): "T-15593: src and src.part of that same folder: the files of one commit of the user's own repo, as git archive gives them",
    ("treerun.py", "spawn"): "T-15274: the log and the lock of that same folder: what the TREE's own process prints",
    ("treerun.py", "stop"): "T-15593: the lock file of that same folder, opened to hold it and never written",
    ("treerun.py", "write"): "T-15274: the plan, the state and the answers of that same folder; what it makes of them goes out through sampo capture",
    ("agents.py", "_record"): "T-5501: agent-hosts/<host>.written.json in the state folder (_state): the path and the hash of each role file "
                              "Sampo wrote for another agent program, never a file's text",
    ("agents.py", "renew"): "T-5501: agent-hosts/<host>.forms in the state folder: one hash over the times of Sampo's own source files",
    ("agents.py", "_mark_ran"): "T-10610: agent-hosts/<host>.ran in the state folder: an empty file, only its time is read",
    ("core.py", "_made_worktree"): "T-15181: sampo-stored in the git folder of a worktree that git has just made (_git_files reads which): an empty "
                                   "file, outside every checkout and never committed; only whether it is there is read",
    ("core.py", "proc_note"): "T-15144: proc-notes/<kind>-<pid>-<start>-<random> in the state folder (_notes_dir): an empty file, made with "
                              "O_EXCL and mode 0600, removed with its process",
    ("bus.py", "_joint_save"): "T-14945: bus/plans/<id>.json in the state folder (_joint_dir), mode 0600; joint_plans takes only a plan whose id is "
                               "its file's name. Titles, parts and posts are redacted, a sensitive project takes no part",
    ("bus.py", "cmd_joint"): "T-14945: the same file for a new plan, under the next number no file there has",
    ("hooks.py", "_interim_write"): "T-4779: p.dir/interim-stops/<agent id>, mode 0600 (_interim_base takes only an id of plain characters): the hook's "
                                    "own words about an agent's stop, its last message redacted, or only a count of tokens",
    ("hooks.py", "_keep_told"): "T-14634: sessions/<session>.selfstate in the state folder (_told_path takes only an id of plain characters): the rows "
                                "of Sampo's own state a session was told, never a prompt",
    ("sandbox.py", "_note_left"): "EDGES3: devcontainer/<checkout>.left in the state folder, where no job writes: the paths of what a job left that git "
                                  "could follow, with their device and inode numbers",
    ("hooks.py", "_due_interims"):"T-4779: renames and removes files of p.dir's interim-stops folder, by the names a listing of that very "
                                   "folder gave, and gives them no text (_interim_write writes it, its last message redacted)",
    ("sandbox.py", "_record"): "EDGES3: which files a checkout had before a job (paths, device and inode numbers), in a file of its own in the state "
                               "folder (box_folders), mode 0600, removed when the job ends; never in the checkout",
    ("sandbox.py", "__init__"): "EDGES3: _Turn's lock file, beside the same image home: the name of the container that is running "
                                 "(sampo, a process number, random digits), or nothing",
    ("sandbox.py", "_note"): "T-10595: beside the image home (_box_home's folder in the cache, mode 0700, or the temp home of a proof): a "
                             "checkout's path, to remove the homes of those that are gone, and a sha256 of the image and its command",
    ("cli.py", "_file_lane_note"): "T-14129: a lane's research draft as the task's own note in the state folder's research/, its name the "
                                   "task's id; redacted as `sampo research add` does, and the .sampo mirror redacts it again (sync)",
    ("workers.py", "_cmd_agent"): "T-11098: the diff a remote agent sent back, whole, so that it still applies: a 0600 file in the state "
                                  "folder's agents/, named by the worker, the time and the pid; no check or commit takes it from there",
    ("replay.py", "judge"): "T-12932: guard-mine.json in the state folder (its one caller gives no path): hashes of refused commands and "
                            "the category of each, never a command, mode 0600",
    ("hooks.py", "_note_scheduled"): "an empty file in the state folder's own list of scheduled texts (_scheduled_dir): its name is word "
                                     "counts and hashes, nothing of the text",
    ("budget.py", "_save_agent"): "T-15133 (7fddf33440): begin_agent and finish_agent save a 0600 receipt in the state folder's "
                                  "spend-reservations/paid/agent-charge-node-<id>. The lease, attribution and usage let "
                                  "recovery book the cost once. No prompt or answer is passed by workers._book_agent.",
    ("budget.py", "_partial_diff"): "T-6151: a held lane's unfinished diff, redacted part by part, in a 0600 file under the "
                                    "project's state folder (p.dir/builder-meters); never in the repo",
    ("sandbox.py", "git_view"): "a memfd: the cleaned git config a sandboxed job reads lives in memory and is never a file on disk",
    # T-7181: wt and lane are worktrees, so these writes went unflagged; each is reviewed here with its reason
    ("draft.py", "sparse_checkout"): "Writes the constant sparse-checkout line only after checking that the path is git's own "
                                     "info/sparse-checkout of this draft worktree (the create-only open of that path).",
    ("automations.py", "export_profile"): "copies the repo's validated .sampo/automations.toml to a new file the user named: "
                                          "redact_local would change the bytes the trust stamp covers",
    ("smithbench.py", "as_worktree"): "moves the files of a bench's or an exam's throwaway repo, under the run's own temporary folder, "
                                       "into a git worktree beside it: every caller made that folder itself",
    ("instructions.py", "_write_object"): "stores an instruction file's bytes by their digest under the store, or puts such bytes back "
                                            "over the file they were read from (sampo instructions): the user's own text, never a new one",
    ("long.py", "_plant_door"): "Plants the door file into the goal session's copy, a scratch tree copied under the run's own "
                                "temp folder, where git does not track the file. Never the project's tree.",
    ("train.py", "_first_in_line"): "Drops only dead tickets from the fair-lock ticket folder (core._fair_queue), a folder "
                                    "under the state folder that callers hand in.",
    ("train.py", "_new_map_file"): "Creates an empty map shard exclusively (O_EXCL, O_NOFOLLOW) in the detached merge worktree; "
                                   "no text is written, so there is no prose to redact.",
    ("train.py", "_write_plain"): "Writes a lane's own committed bytes, already through its gates, into the detached merge "
                                  "worktree over a plain file the check saw (no link, same inode). Not new prose.",
    ("serve.py", "_deny_records"): "The exclusive creates use a project state directory descriptor and four fixed "
                                    "basenames. Only the initial empty records, empty map and zero stamp are written.",
    ("serve.py", "_loose_ref"): "One ref's object id, 40 or 64 hex digits read from git, in that ref's own lock file, as git writes "
                                "it. No text of anyone's.",
    ("serve.py", "_refs_denied"):"One fixed line, the header git gives an empty packed-refs, exclusively created in the "
                                  "project's git folder so that a worker's deny binds. No text of anyone's.",
    ("cli.py", "_reverse_python_group"): "task_prove_hunks writes the compiled reversal of the selected Git hunks "
                                         "only to os.path.join(wt, f) in its detached fm-hunks scratch checkout",
    ("pymerge.py", "main"): "Git supplies %A as the merge result. Only the repository's source and possible conflict "
                             "markers return there. Redaction would corrupt source bytes.",
    ("cpu.py", "_write_control"): "T-6009 writes only a numeric ceiling, self membership or OOM score to existing "
                                   "kernel files. The detached worker uses O_NOFOLLOW and never creates a file.",
    ("homemove.py", "_prepare_pointers"): "T-5061 backs up original configuration bytes under a new private 0700 "
                                          "directory beside the migration manifest. Redaction would break byte-exact undo.",
    ("homemove.py", "_replace_pointers"): "T-5061 restores or rewrites only the checked install settings, plugin records, "
                                           "CLAUDE.md and user units. The exact file bytes must match the manifest.",
    ("homemove.py", "_sync_identity"): "T-5061 restores the original slug alias file inside the operator's Sampo home "
                                        "after checking the recorded aliases and the moved project's identity.",
    ("gatereach.py", "_flush"): "writes reachability tables to a private temporary file beside _cache_path's "
                                 "XDG_CACHE_HOME/sampo/gate-reach-*.json, then replaces that cache file",
    ("cardauthor.py", "_mutants"): "Only check.py in the private _try staging directory changes. Restore the original after testing.",
    ("cardauthor.py", "_publish_export"): "The two renames into dst install the strictly screened card or restore "
                                            "the prior export on rollback. Neither constructs new text.",
    ("core.py", "cargo_chain_shim"): "A content hash names a 0700 file relative to an opened private cargo-shims state directory. No project file is a target.",
    ("visuals.py", "place"): "preserves existing README bytes outside markers, inserts only private_hits-checked snippets",
    ("visuals.py", "_publish"): "generated JSON and SVG checked before publication, PNGs from readme.shots after page screening",
    ("readme.py", "_write_drafts"): "diagram specs checked by draft with private_hits then written under the pinned diagram directory",
    ("setup.py", "_replace_link"): "replace a rechecked Sampo command or rules symlink in the selected user's home",
    ("moonvec.py", "migrate"): "moonscale._dir passes p.dir/MOONS_DIR, both temporary and published files are under it",
    ("moonvec.py", "append"): "the same project cache, fd is the no-follow descriptor for vectors.bin, i is vectors.idx",
    ("core.py", "_refresh_fallback"): "Publish staged entries under the private inactive state fallback, refusing links",
    ("greenref.py", "record_smoke"): "The private receipt and staging file go into the checkout's absolute Git directory",
    ("steward_retrain.py", "_train"): "intake pair atomically stored under steward_head._folder's pinned state directory",
    ("modelup.py", "_put"): "models._settings returns the account models.json path under foreman_home",
    ("smaller.py", "_open"): "the guarded opener uses _store's project state directory fd with fixed measurement filenames",
    ("smaller.py", "_save"): "only serve-pick.json or smaller.json under the checked research/models directory fd",
    ("smaller.py", "report"): "the fixed report filename is relative to the guarded _store directory fd under p.dir",
    ("steward_head.py", "save"): "a validated HEADS entry under _folder's no-follow directory fd rooted at p.dir",
    ("commitments.py", "record"): "_write appends a promise to the ledger at _path(p), under p.dir",
    ("commitments.py", "_load_locked"): "the same _write for deferred ledger entries under p.dir",
    ("critic.py", "_pre_look"): "the sole caller passes pre_path in p.dir/critic, for the preliminary verdict",
    ("lanes.py", "_pm_revert"): "an internal merge id beside REVERT_HEAD and its record under p.dir/postmerge",
    ("louhi.py", "_arm_lock"): "the answer lock under _answers, rooted at p.dir/exam for this run and agent",
    ("louhi.py", "grade"): "the model stamp under _arm_dirs without an artifacts override, rooted at p.dir/exam",
    ("picture.py", "clear_clients"): "clears a picture on a tmux client terminal, never a file in the worktree",
    ("prof.py", "cmd"): "numeric sampling interval and timestamps under the profile cache ROOT",
    ("prof.py", "dump"): "renames the profiler temporary sample under RUNS, a child of the profile cache ROOT",
    ("shadow.py", "launch"): "opens os.devnull for the disposable child, no file content retained",
    ("shadow.py", "_relay_seed"): "the isolated model profile in the temporary child home passed by run",
    ("train.py", "_open_land_lock"): "both callers pass p.dir/land, creates the project lock file only",
    ("core.py", "_write_under_dir"): "the one write under a dirfd: write_atomic's dirfd, which only write_scratch passes "
                                     "(the scratch folder from _scratch_dir_fd), so its target is never the repo",
    ("fleet.py", "_unknown"): "a claim-cache entry (fleet-claims.json under p.dir, _path): a task id, a stamp and the holder's "
                              "machine and session, no task or user text",
    ("fleet.py", "refresh"): "the same claim-cache write as _unknown (p.dir/fleet-claims.json): a stamp before the refresh",
    ("fleet.py", "refusal"): "the same claim-cache write as _unknown (p.dir/fleet-claims.json): the holder's record of a refusal",
    ("fleet.py", "take"): "the same claim-cache write as _unknown (p.dir/fleet-claims.json): the stamp of a taken claim",
    ("edit.py", "_series_step"): _EDIT + " (T-14745: series._Replay.step refuses private additions and metadata. "
                                           "The pinned tree needs the reviewed bytes. _write's second argument "
                                           "holds only the destination file's prior bytes for rollback.)",
    ("edit.py", "stage"): "T-14596: the staged sibling of an Edit's change to a tracked source file. Its text is that "
                          "Edit's own new text (user or agent code) and rollback compares the staged bytes exactly, so it is "
                          "NOT redacted here (lead decision 2026-12-16, T-14596): the staged text is the session's own Edit, which the Edit writes into the repo anyway; redacting it would corrupt the edit and rollback's byte check",
    ("panels.py", "pin"): "T-14596: writes the panel pins fixture: sha256 digests of the drawings and the kit's kind names, "
                          "no text from a person, a task or the machine",
    ("examhard.py", "_replay_turn"): "T-14596: writes a recorded exam turn's files into the exam's own TemporaryDirectory "
                                     "(exam-replay-): a scratch copy of a throwaway pack, never the repo",
    ("examhard.py", "_freeze"): "T-5343: copies an admitted pack and its start tree into the caller's TemporaryDirectory (exam-replay-, "
                                ".run- under the state folder), never the repo",
    ("examhard.py", "_smith_arm"): "T-5343: copies the start tree inside the arm's own TemporaryDirectory (exam-arm-), never the repo",
    ("louhi.py", "_place"): "T-15063: a hidden check or an arm's own test copied into _copy's mkdtemp folder (fm-exam-); a path that "
                            "leaves that folder or passes a link in it is refused",
    ("louhi.py", "_smith_run"): "T-14215: a scenario's planted repo copied into the caller's TemporaryDirectory (fm-exam-), never the repo",
    ("smith.py", "begin"): "copies watched files into _Watch's tmp, an mkdtemp folder (fm-watch-): a temp copy, never the repo",
    ("train.py", "_keep_output"): "a red run's output, redacted (c.redact, last SHAPE_KEEP_BYTES), kept under the lane's p.dir "
                                  "(precheck-shape-*.log) for a refusal to name",
}


# A function-level review should not cover a new destination added to that function later.
# Keep the observed expressions, including repeated writes, alongside the reasons above.
CHECKED_TARGETS = {
    ("budget.py", "_save_agent"): ["path"],
    ("serve.py", "_deny_records"): ["dir_fd=directory", "fd", "name"],
    ("redfirst.py", "compare_tests"): ["backup", "target"],
    ("pymerge.py", "main"): ["a"],
    ("cardauthor.py", "_publish_export"): ["dst", "dst", "new", "os.path.join(new, fn)", "os.path.join(out, MANIFEST)", "previous"],
    ("cpu.py", "_write_control"): ["fd", "path"],
    ("homemove.py", "_prepare_pointers"): ["row['backup']"],
    ("homemove.py", "_replace_pointers"): ["path"],
    ("homemove.py", "_sync_identity"): ["aliases"],
    ("callcards.py", "_write_case_files"): ["p"],
    ("lanepilot.py", "_local_fix"): ["{path: updated}"],
    ("callcards.py", "_apply_locked"): ["os.path.join(root, rel)", "p"],
    ("callcards.py", "_apply_resolution"): ["dirfd=directory", "leaf"],
    ("cli.py", "_reverse_python_group"): ["path"],
    ("callcards.py", "_undo_locked"): ["full", "undo_path()"],
    ("edit.py", "_series_step"): ["changed", "marker"],
    ("edit.py", "stage"): ["os.path.dirname(path)"],
    ("examhard.py", "_replay_turn"): ["path"],
    ("panels.py", "pin"): ["PINS"],
    ("shadow.py", "_seed"): ["os.path.join(dst, 'meta.json')", "os.path.join(dst, 'tasks', names[0])",
                             "os.path.join(install, 'models.json')"],
    ("gatereach.py", "_flush"): ["os.path.dirname(path)", "path"],
    ("core.py", "cargo_chain_shim"): ["dirfd=directory", "name"],
    ("visuals.py", "make"): ["spec"],
    ("visuals.py", "place"): ["readme"],
    ("visuals.py", "_publish"): ["dirfd=fd", "dirfd=fd", "name", "tmp"],
    ("readme.py", "_write_drafts"): ["dirfd=fd", "dirfd=fd", "filename", "tmp"],
    ("setup.py", "_replace_link"): ["link"],
    ("moonvec.py", "migrate"): ["b", "data", "i", "index"],
    ("moonvec.py", "append"): ["b", "fd", "i"],
    ("core.py", "_activate_fallback"): ["alt", "marker", "os.path.join(stage, _STATE_MARKER)", "stage"],
    ("core.py", "_refresh_fallback"): ["target"],
    ("greenref.py", "record_smoke"): ["directory", "os.path.join(directory, 'sampo-hook-tested')"],
    ("steward_retrain.py", "_train"): ["'intake.json'", "dirfd=fd"],
    ("modelup.py", "_put"): ["path"],
    ("smaller.py", "_open"): ["name"],
    ("smaller.py", "_save"): ["dirfd=fd", "filename"],
    ("smaller.py", "report"): ["'smaller-report.md'", "dirfd=fd"],
    ("steward_head.py", "save"): ["dirfd=fd", "name"],
    ("critic.py", "_gaps"): ["verdict_path"],
    ("lanes.py", "brief_copy"): ["dest"],
    ("secscan.py", "_try_fix"): ["os.path.join(dst, rel)"],
    ("secscan.py", "_apply_to_tree"): ["os.path.join(root, rel)"],
    ("commitments.py", "record"): ["p"],
    ("commitments.py", "_load_locked"): ["p"],
    ("critic.py", "_pre_look"): ["path"],
    ("lanes.py", "_pm_revert"): ["_pm_revert_mark(main)", """os.path.join(_pm_dir(p), f"{o['sha']}.json")"""],
    ("louhi.py", "_arm_lock"): ["os.path.join(d, LOCK)"],
    ("louhi.py", "grade"): ["f"],
    ("picture.py", "clear_clients"): ["tty"],
    ("prof.py", "cmd"): ["ALWAYS", "UNTIL", "os.path.join(ROOT, 'since')"],
    ("prof.py", "dump"): ["path", "tmp"],
    ("shadow.py", "launch"): ["os.devnull"],
    ("shadow.py", "_relay_seed"): ["path"],
    ("train.py", "_open_land_lock"): ["os.path.join(directory, '.lock')"],
}


# T-5292: the writes whose folder the walk places (p.dir, the state or a temp folder) while a later part of the join is a
# name it cannot read, so an absolute value there would drop the folder. They were called local before, unnamed, and have
# not been read one by one. The list only shrinks: a new such write fails until its part is spelled as a relative one (a
# literal, or an f-string that starts with one) or the write is reviewed. One whose folder is no longer placed fails too.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "sink_unread_parts.json"), encoding="utf-8") as _fh:
    UNREAD_PARTS = frozenset((f, fn) for f, fns in json.load(_fh).items() for fn in fns)


# T-8308: the writes the walk cannot place, as (file, function) pairs. A new one fails the check by name, not by a count that a
# swap can keep level; a pair that is placed (REVIEWED_PLACED), routed or reviewed (REVIEWED_UNROUTED), or gone must be
# dropped from this set. Its history is in git (T-5033 through T-14596).
UNCLASSIFIED = frozenset({
    ("agents.py", "_save"),
    ("ambient.py", "_claim"),
    ("bench_swe.py", "_keep_trajectory"),
    ("benchtb.py", "run_bench"),
    ("benchtb.py", "run_task"),
    ("bigmodel.py", "write_row"),
    ("callcards.py", "_render"),
    ("claude.py", "_stream"),
    ("cli.py", "_export_adr"),
    ("cli.py", "_revert_hunk"),
    ("cli.py", "cmd_audit"),
    ("cli.py", "cmd_task"),
    ("cli.py", "task_wait"),
    ("concerns.py", "answer"),
    ("concerns.py", "apply"),
    ("concerns.py", "record_fold"),
    ("concerns.py", "record_sweep"),
    ("concerns.py", "remeasure"),
    ("concerns.py", "show"),
    ("concerns.py", "split"),
    ("core.py", "_edit_disk_section"),
    ("core.py", "_typed_write"),
    ("core.py", "append_line"),
    ("core.py", "book_urge"),
    ("core.py", "cargo_gate_slot"),
    ("core.py", "cargo_mark_lane"),
    ("core.py", "lock"),
    ("core.py", "lock_hold"),
    ("core.py", "lock_wait"),
    ("core.py", "rewrite_hot"),
    ("core.py", "save_brief"),
    ("core.py", "write_atomic"),
    ("cpu.py", "_sample_locked"),
    ("cpu.py", "_set_idle"),
    ("cpu.py", "_store_cpu"),
    ("demo.py", "_env"),
    ("demo.py", "_write"),
    ("demo.py", "demo"),
    ("design.py", "_design_tokens"),
    ("design.py", "brand"),
    ("design.py", "write_section"),
    ("design.py", "xray"),
    ("drill.py", "_plant"),
    ("drill.py", "drill"),
    ("edit.py", "_write"),
    ("edit.py", "cmd_sub"),
    ("editverdict.py", "_append"),
    ("editverdict.py", "take"),
    ("fastbuild.py", "_build_in"),
    ("fastbuild.py", "_write_beside"),
    ("fastbuild.py", "stage_registry"),
    ("fixes.py", "_append"),
    ("fixes.py", "_save"),
    ("fmguard.py", "_cache_store"),
    ("fmguard.py", "_index_spawn"),
    ("fmguard.py", "_stamp_with_memo"),
    ("foresight.py", "_save"),
    ("grants.py", "queue"),
    ("grants.py", "settle"),
    ("home.py", "_next_ids"),
    ("home.py", "_rollback"),
    ("home.py", "export"),
    ("homemove.py", "_backup"),
    ("homemove.py", "_undo"),
    ("homemove.py", "_write"),
    ("homemove.py", "migrate"),
    ("hooks.py", "_investigation_note"),
    ("hooks.py", "_lane_fault"),
    ("hooks.py", "_new_start_file"),
    ("hooks.py", "_read_save"),
    ("hooks.py", "_rustfmt"),
    ("hooks.py", "_session_start"),
    ("hooks.py", "_taint_locked"),
    ("hooks.py", "_wait_claim"),
    ("hooks.py", "temp_append"),
    ("idle.py", "_write"),
    ("img.py", "save"),
    ("infra.py", "put"),
    ("integrations.py", "_desk_write"),
    ("jeffexport.py", "train"),
    ("jeffexport.py", "write"),
    ("jobsreg.py", "_prune"),
    ("jobsreg.py", "end"),
    ("kalevala.py", "gen"),
    ("lake.py", "write"),
    ("lanes.py", "_done_counts"),
    ("lanes.py", "_restore_andon"),
    ("levelcache.py", "put"),
    ("lib.py", "_recover_sources"),
    ("lib.py", "_reindex_old"),
    ("lib.py", "cmd_lib"),
    ("live.py", "_keep"),
    ("long.py", "_cycle_failed"),
    ("long.py", "_goal_session"),
    ("long.py", "_overlay"),
    ("long.py", "_scenario"),
    ("long.py", "_shims"),
    ("long.py", "_smith_goal"),
    ("long.py", "run"),
    ("louhi.py", "_carry_runs"),
    ("louhi.py", "_forget_runs"),
    ("louhi.py", "_keyed"),
    ("louhi.py", "_run_agent"),
    ("louhi.py", "_session_arm"),
    ("louhi.py", "_shaped"),
    ("louhi.py", "_smith_arm"),
    ("louhi.py", "_template"),
    ("louhi.py", "one"),
    ("louhi.py", "render"),
    ("louhi.py", "stop"),
    ("louhi.py", "write"),
    ("mapmerge.py", "main"),
    ("marks.py", "_write"),
    ("migrate.py", "_alembic"),
    ("migrate.py", "_django"),
    ("mint.py", "_apply"),
    ("modelup.py", "_save"),
    ("modelup.py", "cmd_models"),
    ("moonscale.py", "_write_catalogue"),
    ("night.py", "install"),
    ("night.py", "save"),
    ("outside.py", "cmd_landscape"),
    ("panelmotion.py", "_write"),
    ("panels.py", "render"),
    ("pluginmove.py", "_undo"),
    ("prof.py", "report"),
    ("profile.py", "_clear"),
    ("profile.py", "_write"),
    ("profile.py", "link"),
    ("profile.py", "rebuild"),
    ("profile.py", "set_standing_autonomy"),
    ("prove.py", "_instrument"),
    ("py.py", "_rx_save"),
    ("py.py", "_save"),
    ("quality.py", "record"),
    ("readme.py", "_route"),
    ("recall.py", "_kept"),
    ("redfirst.py", "_copy_within"),
    ("regen.py", "save"),
    ("release.py", "_dump"),
    ("release.py", "_phase"),
    ("release.py", "_run_test"),
    ("release.py", "_setver"),
    ("relproof.py", "_npm"),
    ("repro.py", "build"),
    ("repro.py", "stage"),
    ("returnjobs.py", "_protect"),
    ("risk.py", "_unmark"),
    ("risk.py", "_write"),
    ("risk.py", "forgive"),
    ("risk.py", "note_block"),
    ("roll.py", "_save"),
    ("roll.py", "apply"),
    ("roll.py", "undo_roll"),
    ("rollback.py", "_copy"),
    ("rollback.py", "_tar_record"),
    ("rune.py", "read"),
    ("secfind.py", "_save_filed"),
    ("secscan.py", "autofix"),
    ("secscan.py", "write_report"),
    ("selfaware.py", "_store"),
    ("selfaware.py", "save"),
    ("selfgate.py", "_secret"),
    ("sentinel.py", "_restart_runner"),
    ("sentinel.py", "_save"),
    ("sentinel.py", "poll"),
    ("serve.py", "_run_pool"),
    ("serve.py", "_sandbox_denied"),
    ("serve.py", "ended"),
    ("session.py", "_queue"),
    ("session.py", "_spawn"),
    ("session.py", "_turn"),
    ("session.py", "run"),
    ("session.py", "stop"),
    ("session.py", "tail"),
    ("session.py", "write_meta"),
    ("settings.py", "_set_app"),
    ("settings.py", "_write_plugin"),
    ("settings.py", "set_apps"),
    ("setup.py", "_backup"),
    ("shadow.py", "_isolated_clone"),
    ("shot.py", "_write"),
    ("shot.py", "shoot"),
    ("smith.py", "_hold"),
    ("smith.py", "_keep_aside"),
    ("smith.py", "_load_task"),
    ("smith.py", "_proof_copy"),
    ("smith.py", "_put"),
    ("smith.py", "_put_mcp"),
    ("smith.py", "fit_verifies"),
    ("smith.py", "write"),
    ("smithtui.py", "photo"),
    ("smithtui.py", "quit"),
    ("smithtui.py", "show_home"),
    ("smithtui.py", "snapshot"),
    ("smithtui.py", "tour_svg"),
    ("steer.py", "_add"),
    ("steer.py", "run"),
    ("sync.py", "_fold"),
    ("sync.py", "_write"),
    ("taste.py", "rule_from_correction"),
    ("tidy.py", "_rewrite"),
    ("traces.py", "export"),
    ("traces.py", "keep"),
    ("update.py", "_locked"),
    ("update.py", "_write_record"),
    ("wardhead.py", "write_export"),
    ("watch.py", "_build_lock"),
    ("watch.py", "_follow"),
    ("watch.py", "_kept_or_built"),
    ("watch.py", "_record_refresh"),
    ("workers.py", "sync"),
    ("works.py", "_html_shots"),
    ("works.py", "_render"),
    # read when T-5292 made the walk stricter: each target is under the state folder, a temp folder, the plugin's own
    # homes or a folder the user named; the walk loses it at a parameter, a loop name or an unpacked pair
    ("autopsy.py", "mine"),
    ("bench.py", "_compactions"),
    ("bench.py", "_contest"),
    ("bench.py", "cmd_bench"),
    ("bench_swe.py", "run"),
    ("callcards.py", "_generator_copy"),
    ("callcards.py", "_run_in"),
    ("cardauthor.py", "_build_stage"),
    ("cardauthor.py", "_publish_build"),
    ("cardauthor.py", "_try"),
    ("cardauthor.py", "import_card"),
    ("core.py", "open_lock_file"),
    ("cost.py", "cmd_cost"),
    ("demo.py", "cmd_release_check"),
    ("drill.py", "restore"),
    ("fixes.py", "remove"),
    ("handclose.py", "_log"),
    ("handclose.py", "_review"),
    ("handclose.py", "_write_result"),
    ("home.py", "import_"),
    ("hooks.py", "_note_drop"),
    ("ideas.py", "_run_round"),
    ("implied.py", "_save"),
    ("implied.py", "mark_down"),
    ("lanepilot.py", "write"),
    ("lanes.py", "_close_strays"),
    ("lanes.py", "_wreck_aside"),
    ("live.py", "_session_under_lock"),
    ("long.py", "replica"),
    ("louhi.py", "putback"),
    ("louhi.py", "tick"),
    ("night.py", "write_staged"),
    ("pluginmove.py", "migrate"),
    ("problems.py", "_save"),
    ("pymerge.py", "record"),
    ("repeats.py", "file"),
    ("second.py", "claim_mark"),
    ("serve.py", "cmd_supervise"),
    ("tidy.py", "check_global"),
    ("watch.py", "_check_mod"),
    ("work.py", "_analysis_parts"),
    ("worksgrow.py", "keep_pictures"),
})


def unplaced_drift(strict):
    """(new, gone): the walk's unplaceable writes that UNCLASSIFIED does not name, and the names it no longer finds."""
    return sorted(strict - UNCLASSIFIED), sorted(UNCLASSIFIED - strict)


def over_reviewed(sinks, reviewed=None, counts=None):
    """T-14853: the reviewed (file, function) pairs that hold more unrouted repo-bound writes than were reviewed for them (one,
    unless REVIEWED_SINK_COUNT says more), each named with both numbers. The review was of the writes it counted."""
    reviewed = REVIEWED_UNROUTED if reviewed is None else reviewed
    counts = REVIEWED_SINK_COUNT if counts is None else counts
    held = collections.Counter((f, fn) for f, fn, _, bound, routed in sinks if bound and not routed)
    return [f"{f}:{fn} holds {n} unrouted writes, {counts.get((f, fn), 1)} reviewed"
            for (f, fn), n in sorted(held.items()) if (f, fn) in reviewed and n > counts.get((f, fn), 1)]


class PrivateSinkInventory(unittest.TestCase):
    def test_each_module_s_own_writer_is_read_at_the_argument_it_writes(self):  # T-15015: edit.py's was read at the old text
        own = {}
        for name in sorted(os.listdir(os.path.join(LIB, "sampo"))):
            if name.endswith(".py") and "def _write(" in read_text(os.path.join(LIB, "sampo", name)):
                own.update({name: [a.arg for a in n.args.args] for n in _lib_module(name).body
                            if isinstance(n, ast.FunctionDef) and n.name == "_write"})
        self.assertEqual(sorted(own), sorted(WRITERS), "a module with a _write of its own: name in WRITERS which argument is written")
        self.assertEqual({name: args[WRITERS[name][0]] for name, args in own.items()}, {name: word for name, (_, word) in WRITERS.items()})
        new, old = "c.redact_local(new)", "c.redact_local(old)"
        for f, call, routed in (("edit.py", f"_write({{path: {new}}}, {{path: old}})", True), ("edit.py", f"_write({{path: new}}, {{path: {old}}})", False),
                                ("x.py", f"edit._write({{path: new}}, {{path: {old}}})", False), ("x.py", f"_write(path, {new})", True),
                                ("marks.py", f"_write(root, c.redact_local(name), text=new)", False), ("marks.py", f"_write(root, name, text={new})", True),
                                ("automations.py", f"_write(root, {new}, value)", False)):
            with self.subTest(f, call=call):
                sinks, _ = sink_findings({f: ast.parse(f"def make(p, new, old, name, value):\n    path = os.path.join(p.root, 'a')\n    {call}\n")})
                self.assertEqual([r for *_, r in sinks], [routed])

    # Both full-library checks share one scan. The remaining cases read individual modules.
    run_whole = True

    def test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed(self):
        (sinks, unrouted), _, routers, _, _ = _library()
        self.assertEqual(sorted(unrouted - set(REVIEWED_UNROUTED)), [],
                         "a write bound for the repo that skips c.redact_local: wrap its text (strict: c.redact_local("
                         "c.redact(text))), or review it into REVIEWED_UNROUTED (file, function) with the reason")
        self.assertEqual(sorted(set(REVIEWED_UNROUTED) - unrouted), [],
                         "reviewed as unrouted, but it is routed now (or gone): drop it from REVIEWED_UNROUTED")
        self.assertEqual([k for k, why in REVIEWED_UNROUTED.items() if len(why) < 20], [], "say why each is safe")
        self.assertEqual(over_reviewed(sinks), [], "a reviewed function holds more unrouted writes than it was reviewed for: "
                         "review the new write, then raise its count in REVIEWED_SINK_COUNT")
        # the walk still sees what it knew (one test: each full walk of plugin/lib is seconds of CPU)
        routed = {(f, fn) for f, fn, _, _, r in sinks if r}
        self.assertEqual(sorted(KNOWN_ROUTED - routed), [], "the walk no longer finds a routed write it knew")
        self.assertEqual(sorted(KNOWN_ROUTERS - routers), [], "the walk no longer finds a router it knew")
        self.assertGreater(len(sinks), 200, "the walk found almost no write sites: it is not looking")

    def test_fm_new_writes_into_the_folder_the_user_gave_are_repo_bound_and_listed(self):  # T-7183
        sinks, unrouted = sink_findings({"new.py": _lib_module("new.py")})
        bound = {(f, fn) for f, fn, _, b, _ in sinks if b}
        self.assertIn(("new.py", "_scaffold"), bound, "the scaffold's folder (repo_root) is the user's project: repo-bound")
        self.assertIn(("new.py", "cmd_new"), bound, "fm new's page folder (repo_root) is repo-bound")
        self.assertEqual(sorted(unrouted - set(REVIEWED_UNROUTED)), [], "fm new's writes must be listed with a reason")

    def test_a_router_defined_after_its_caller_and_an_unrelated_sink_are_both_seen(self):
        trees = {"a.py": ast.parse("def save(p, text): c.write_atomic(p.root, later.scrub(text))\n"
                                   "def other(p, text): c.write_atomic(p.root, earlier.scrub(text))"),
                 "later.py": ast.parse("def scrub(text): return c.redact_local(text)")}
        normal, strict, routers = _inventory(iter(trees.items()))
        self.assertEqual(routers, {("later.py", "scrub")})
        for result in (normal, strict):
            self.assertEqual(result, sink_findings(trees))
            self.assertEqual(result[1], {("a.py", "other")})

    def test_release_the_previous_tree_before_scanning_the_next_module(self):
        import weakref
        def modules():
            for i in range(12):
                tree = ast.parse("def save(p, text):\n    x = p.root\n    c.write_atomic(x, text)")
                refs.append(weakref.ref(tree))
                yield f"{i:02}.py", tree
                self.assertFalse(_ASSIGNS)
                self.assertFalse(_WALKED)
                self.assertLessEqual(sum(ref() is not None for ref in refs), 1)
        refs = []
        normal, strict, _ = _inventory(modules())
        self.assertEqual(len(normal[0]), 12)
        self.assertEqual(len(strict[0]), 12)
        self.assertFalse(any(ref() is not None for ref in refs))

    def test_a_second_unrouted_write_in_a_reviewed_function_is_caught(self):  # T-14853
        one = "def make(p, body):\n    c.write_atomic(os.path.join(p.root, 'a.md'), body)\n"
        two = one + "    c.write_atomic(os.path.join(p.root, 'b.md'), body)\n"
        reviewed = {("x.py", "make"): "one write, reviewed as safe"}
        self.assertEqual(over_reviewed(sink_findings({"x.py": ast.parse(one)})[0], reviewed, {}), [])
        self.assertEqual(over_reviewed(sink_findings({"x.py": ast.parse(two)})[0], reviewed, {}),
                         ["x.py:make holds 2 unrouted writes, 1 reviewed"])
        self.assertEqual(over_reviewed(sink_findings({"x.py": ast.parse(two)})[0], reviewed, {("x.py", "make"): 2}), [])

    def test_a_synthetic_unwrapped_sink_is_caught(self):
        wrapped = ("from sampo import core as c\n\ndef good(p, body):\n    c.write_atomic(os.path.join(p.root, 'a.md'), "
                   "c.redact_local(c.redact(body)))\n")
        self.assertEqual(sink_findings({"x.py": ast.parse(wrapped)})[1], set())
        for why, src in {
            "write_atomic to the root": "def bad(p, body):\n    c.write_atomic(os.path.join(p.root, 'a.md'), body)\n",
            "an open() write to the CHANGELOG": "def bad(root, body):\n    with open(os.path.join(root, 'CHANGELOG.md'), 'a') as f:\n"
                                                "        f.write(body)\n",
            "a name assigned from the root": "def bad(p, body):\n    dest = os.path.join(p.root, 'docs', 'x.md')\n"
                                             "    path = dest\n    c.write_atomic(path, body)\n",
            "an aliased write_atomic": "from sampo.core import write_atomic as wa\n\ndef bad(p, body):\n    wa(p.root + '/x', body)\n",
            "write_text": "def bad(p, body):\n    Path(p.root, 'x.md').write_text(body)\n",
            "a copy into the mirror": "def bad(src, mirror):\n    shutil.copy(src, os.path.join(mirror, 'x.md'))\n",
            "a text redacted only for display": "def bad(p, body):\n    c.write_atomic(os.path.join(p.root, 'x.md'), "
                                                "c.redact_display(body))\n",
            "a helper that only displays": "def shown(t):\n    return c.redact_display(t)\n\ndef bad(p, body):\n"
                                           "    c.write_atomic(os.path.join(p.root, 'x'), shown(body))\n",
            "an unrouted write to --out": "def bad(args, body):\n    c.write_atomic(args.out, body)\n",  # T-6772
            "a name bound from --out": "def bad(args, body):\n    out = args.out\n    c.write_atomic(out, body)\n",
            "a close line to --out without its route": "def bad(args, task):\n    c.write_atomic(args.out, f'- {task}\\n')\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)})[1], {("x.py", "bad")}, why)
        routed_out = "def good(args, body):\n    c.write_atomic(args.out, c.redact_local(c.redact(body)))\n"  # T-6772
        self.assertEqual(sink_findings({"x.py": ast.parse(routed_out)})[1], set(), "a routed --out write is not a finding")

    def test_a_mkstemp_then_fdopen_write_is_a_sink_by_the_folder_it_is_made_in(self):  # T-7180
        for why, src in {
            "a temp file made in the root, written through fdopen": "def bad(p, body):\n    fd, tmp = tempfile.mkstemp(dir=p.root)\n"
                                                                    "    with os.fdopen(fd, 'w') as f:\n        f.write(body)\n",
            "the same, written with no with": "def bad(root, body):\n    fd, tmp = tempfile.mkstemp(dir=root)\n"
                                             "    os.fdopen(fd, 'w').write(body)\n",
            "a folder name assigned from the root": "def bad(p, body):\n    d = os.path.dirname(p.root)\n"
                                                    "    fd, tmp = tempfile.mkstemp(dir=d)\n    os.fdopen(fd, 'w').write(body)\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)})[1], {("x.py", "bad")}, why)
        for why, src in {
            "a temp file made in the state folder": "def ok(p, body):\n    fd, tmp = tempfile.mkstemp(dir=p.dir)\n"
                                                   "    with os.fdopen(fd, 'w') as f:\n        f.write(body)\n",
            "a temp file made in the root, routed": "def ok(p, body):\n    fd, tmp = tempfile.mkstemp(dir=p.root)\n"
                                                    "    with os.fdopen(fd, 'w') as f:\n        f.write(c.redact_local(c.redact(body)))\n",
            "a read through fdopen": "def ok(p):\n    fd, tmp = tempfile.mkstemp(dir=p.root)\n"
                                     "    with os.fdopen(fd, 'rb') as f:\n        return f.read()\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)})[1], set(), why)

    def test_a_write_under_a_parameter_named_wt_or_lane_is_not_known_local(self):  # T-7181
        for name in ("wt", "lane"):
            src = (f"def bad({name}, body):\n    with open(os.path.join({name}, 'x.md'), 'w') as f:\n"
                   "        f.write(body)\n")
            self.assertEqual(sink_findings({"x.py": ast.parse(src)}, strict=True)[1], {("x.py", "bad")}, name)

    def test_a_wrap_on_a_different_value_does_not_hide_an_unwrapped_sink(self):  # review finding: flow-insensitive routing
        for why, src in {
            "a wrap on another variable": "def bad(p, body, other):\n    safe = c.redact_local(other)\n"
                                          "    c.write_atomic(os.path.join(p.root, 'x'), body)\n",
            "a wrap on another variable, a second write": "def bad(p, a, b):\n"
                                                          "    c.write_atomic(os.path.join(p.root, 'x'), c.redact_local(a))\n"
                                                          "    c.write_atomic(os.path.join(p.root, 'y'), b)\n",
            "a keyword text": "def bad(p, body):\n    c.write_atomic(os.path.join(p.root, 'x'), text=body)\n",
            "a starred text": "def bad(p, args):\n    c.write_atomic(*args)\n"
                              "    c.write_atomic(os.path.join(p.root, 'x'), *args)\n",
            "a keyword path and text": "def bad(p, body):\n    c.write_atomic(path=os.path.join(p.root, 'x'), text=body)\n",
            "a commit message": "def bad(p, body):\n    _git(p.root, 'commit', '-qm', body)\n",
            "a commit message, split flag": "def bad(p, body):\n    _git(p.root, 'commit', '-m', body)\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)})[1], {("x.py", "bad")}, why)
        for why, src in {
            "a wrapped keyword text": "def ok(p, body):\n    c.write_atomic(os.path.join(p.root, 'x'), text=c.redact_local(body))\n",
            "a wrapped commit message": "def ok(p, body):\n    _git(p.root, 'commit', '-qm', c.redact_local(body))\n",
            "a state path": "def ok(p, body):\n    c.write_atomic(os.path.join(p.dir, 'x'), body)\n",
            "a fixed commit message": "def ok(p):\n    _git(p.root, 'commit', '-qm', 'init')\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)})[1], set(), why)

    def test_strict_mode_flags_a_target_it_cannot_show_is_local(self):
        for why, src in {
            "a path from an unlisted name": "def bad(checkout, body):\n    c.write_atomic(os.path.join(checkout, 'x'), body)\n",
            "a path built by a helper": "def bad(p, body):\n    c.write_atomic(_where(p, 'x'), body)\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)}, strict=True)[1], {("x.py", "bad")}, why)
        ok = "def ok(p, body):\n    c.write_atomic(os.path.join(p.dir, 'x'), body)\n"
        self.assertEqual(sink_findings({"x.py": ast.parse(ok)}, strict=True)[1], set())

    def test_a_join_is_local_by_its_base_and_relative_parts_and_a_rebound_name_is_not(self):  # T-5292
        # os.path.join drops its base for an absolute later part, so p.dir in the base does not place the path. A name
        # rebound by an item or attribute store, an import, except-as, def or class is not placed by its first binding.
        for why, src in {
            "an unknown name joined under p.dir": "def bad(p, checkout, body):\n    c.write_atomic(os.path.join(p.dir, checkout), body)\n",
            "an absolute constant of the module": "FILE = '/etc/x'\n\n\ndef bad(p, body):\n    c.write_atomic(os.path.join(p.dir, FILE), body)\n",
            "a constant a function rebinds": "FILE = 'x'\n\n\ndef move(v):\n    global FILE\n    FILE = v\n\n\ndef bad(p, body):\n"
                                             "    c.write_atomic(os.path.join(p.dir, FILE), body)\n",
            "a parameter with a constant's name": "FILE = 'x'\n\n\ndef bad(p, FILE, body):\n    c.write_atomic(os.path.join(p.dir, FILE), body)\n",
            "an f-string that starts with a value": "def bad(p, tid, body):\n    c.write_atomic(os.path.join(p.dir, f'{tid}.json'), body)\n",
            "an f-string with a ../ step": "def bad(p, tid, body):\n    c.write_atomic(os.path.join(p.dir, f'x/../{tid}'), body)\n",
            "a name bound to an absolute path": "def bad(p, body):\n    name = '/etc/x'\n    c.write_atomic(os.path.join(p.dir, name), body)\n",
            "a join nested in the base of a join with an unknown part": "def bad(p, checkout, body):\n"
                                                                    "    c.write_atomic(os.path.join(os.path.join(p.dir, 'a'), checkout), body)\n",
            "an item store into the name": "def bad(p, root, body):\n    d = os.path.join(p.dir, 'x')\n    d[0] = root\n    c.write_atomic(d, body)\n",
            "an attribute store into the name": "def bad(p, root, body):\n    d = os.path.join(p.dir, 'x')\n    d.k = root\n    c.write_atomic(d, body)\n",
            "a name bound by import": "def bad(p, body):\n    d = os.path.join(p.dir, 'x')\n    from elsewhere import d\n    c.write_atomic(d, body)\n",
            "a name bound by except-as": "def bad(p, body):\n    d = os.path.join(p.dir, 'x')\n    try:\n        pass\n"
                                        "    except OSError as d:\n        pass\n    c.write_atomic(d, body)\n",
            "a name bound by def": "def bad(p, body):\n    d = os.path.join(p.dir, 'x')\n    def d():\n        return ''\n"
                                   "    c.write_atomic(d, body)\n",
            "a name bound by class": "def bad(p, body):\n    d = os.path.join(p.dir, 'x')\n    class d:\n        pass\n"
                                     "    c.write_atomic(d, body)\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)}, strict=True)[1], {("x.py", "bad")}, why)
        for why, src in {
            "a relative literal part": "def ok(p, body):\n    c.write_atomic(os.path.join(p.dir, 'a', 'x.json'), body)\n",
            "a constant of the module": "FILE = 'x.json'\n\n\ndef ok(p, body):\n    c.write_atomic(os.path.join(p.dir, FILE), body)\n",
            "an f-string that starts with a literal": "def ok(p, tid, body):\n    name = f't-{tid}.json'\n    c.write_atomic(os.path.join(p.dir, name), body)\n",
            "a base from the file's own state helper": "def _dir(p):\n    return os.path.join(p.dir, 'x')\n\n\ndef ok(p, body):\n"
                                                     "    c.write_atomic(os.path.join(_dir(p), 'x.json'), body)\n",
            "a name bound to a relative literal": "def ok(p, body):\n    name = 'x.json'\n    c.write_atomic(os.path.join(p.dir, name), body)\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)}, strict=True)[1], set(), why)

    def test_a_dotdot_step_added_after_a_join_or_in_an_f_string_leaves_the_state_folder(self):  # T-9982
        # A ../ step in a literal that is not a join part (a concatenation, an f-string) escapes p.dir: the walk must not place it
        for why, src in {
            "a concatenated ../ step after a join": "def bad(p, body):\n"
                                                   "    c.write_atomic(os.path.join(p.dir, 'a') + '/../../repo/x.json', body)\n",
            "a ../ step in an f-string under p.dir": "def bad(p, body):\n"
                                                    "    c.write_atomic(f'{p.dir}/../../repo/x.json', body)\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)}, strict=True)[1], {("x.py", "bad")}, why)

    def test_a_helper_whose_every_return_is_local_places_its_callers_only(self):
        # T-5033: fleet._path(p) returns os.path.join(p.dir, …): its callers' writes are state writes. A helper with any
        # return the walk cannot place (another root, a variable) keeps its callers unplaced.
        local = ("def _path(p):\n    return os.path.join(p.dir, 'fleet.json')\n\n"
                 "def ok(p, body):\n    c.write_atomic(_path(p), body)\n")
        self.assertEqual(sink_findings({"x.py": ast.parse(local)}, strict=True)[1], set())
        mixed = ("def _path(p, branch):\n    if branch:\n        return os.path.join(p.dir, 'a')\n"
                 "    return os.path.join(p.root, 'a')\n\n"
                 "def bad(p, body, branch):\n    c.write_atomic(_path(p, branch), body)\n")
        self.assertEqual(sink_findings({"x.py": ast.parse(mixed)}, strict=True)[1], {("x.py", "bad")})
        # A parameter the helper reassigns from a local path is still the caller's value: the helper is not local.
        reassigned = ("def _path(p, name):\n    p = os.path.join(p.dir, name)\n    return p\n\n"
                      "def bad(p, body):\n    c.write_atomic(_path(p, 'x'), body)\n")
        self.assertEqual(sink_findings({"x.py": ast.parse(reassigned)}, strict=True)[1], {("x.py", "bad")})

    def test_card_and_gallery_exports_screen_the_bytes_before_the_rename(self):
        # A review of the two card renames must never cover an unscreened write of source or metadata.
        files = ("cardauthor.py", "worksgrow.py")
        trees = {f: ast.parse(read_text(os.path.join(LIB, "sampo", f))) for f in files}
        targets = {}
        sinks, unplaced = sink_findings(trees, strict=True, targets=targets)
        card = "cardauthor.py", "_publish_export"
        gallery = "worksgrow.py", "_write_if_changed"
        self.assertEqual(sorted(targets[card]), CHECKED_TARGETS[card])
        self.assertIn(card, REVIEWED_PLACED)
        self.assertNotIn(gallery, unplaced)
        for site, count in ((gallery, 1), (card, 2)):
            self.assertEqual(sum(routed for f, fn, _, _, routed in sinks if (f, fn) == site), count, site)

    def test_the_merge_driver_is_reviewed_only_for_gits_result_file(self):
        site = "pymerge.py", "main"
        tree = ast.parse(read_text(os.path.join(LIB, "sampo", site[0])))
        targets = {}
        _, unplaced = sink_findings({site[0]: tree}, strict=True, targets=targets)
        self.assertIn(site, unplaced)
        self.assertIn(site, REVIEWED_PLACED)
        self.assertEqual(targets[site], ["a"])

    def test_local_profile_add_has_only_a_provable_home_destination(self):
        file = "models.py"
        tree = ast.parse(read_text(os.path.join(LIB, "sampo", file)))
        sinks, unplaced = sink_findings({file: tree}, strict=True)
        self.assertNotIn((file, "add_profile"), unplaced)
        self.assertEqual([bound for _, fn, _, bound, _ in sinks if fn == "add_profile"], [False])

    def test_the_comparison_backup_and_restore_are_the_only_reviewed_moves(self):
        name = "redfirst.py"
        site = name, "compare_tests"
        targets = {}
        source = read_text(os.path.join(LIB, "sampo", name))
        _, unrouted = sink_findings({name: ast.parse(source)}, strict=True, targets=targets)
        self.assertIn(site, unrouted)
        self.assertIn(site, REVIEWED_UNROUTED)
        self.assertEqual(sorted(targets[site]), ["backup", "target"])
        self.assertEqual(CHECKED_TARGETS[site], ["backup", "target"])

    def test_a_reviewed_writer_cannot_add_a_destination_under_the_same_name(self):
        # The function stays on the reviewed list when a second write is added.
        # Collect the expressions as well so the extra destination still fails the inventory.
        site = ("examhard.py", "_replay_turn")
        self.assertIn(site, REVIEWED_PLACED)
        source = ("def _replay_turn(path, other, body):\n"
                  "    with open(path, 'w') as stream: stream.write(body)\n"
                  "    with open(other, 'w') as stream: stream.write(body)\n")
        targets = {}
        sink_findings({site[0]: ast.parse(source)}, strict=True, targets=targets)
        self.assertEqual(sorted(targets.get(site, [])), ["other", "path"])
        self.assertEqual(CHECKED_TARGETS[site], ["path"])

    def test_a_resolver_moving_the_same_leaf_to_another_directory_needs_review(self):
        site = ("callcards.py", "_apply_resolution")
        for parent in ("directory", "other"):
            tree = ast.parse(f"def _apply_resolution(): c.write_atomic(leaf, writes[rel], dirfd={parent})")
            targets = {}
            sink_findings({site[0]: tree}, strict=True, targets=targets)
            self.assertEqual(sorted(targets[site]) == CHECKED_TARGETS[site], parent == "directory")

    def test_findings_state_creation_has_only_the_reviewed_names_and_contents(self):
        from sampo import serve
        self.assertEqual(serve.RECORDS, {"security-findings.jsonl": "", "findings-deferred.jsonl": "",
                                         "secfind.filed.json": "{}", "secfind.stamp": "0"})
        site = ("serve.py", "_deny_records")
        for parent in ("directory", "other"):
            tree = ast.parse(f"""def _deny_records(folder):
                fd = os.open(name, os.O_WRONLY | os.O_CREAT, dir_fd={parent})
                with os.fdopen(fd, 'w') as f:
                    f.write(initial)
            """)
            targets = {}
            sink_findings({site[0]: tree}, strict=True, targets=targets)
            self.assertEqual(sorted(targets[site]) == CHECKED_TARGETS[site], parent == "directory")

    def test_the_target_the_walk_cannot_place_does_not_grow(self):
        """The inversion the heuristic lacks: every write whose target is not provably under the state folder, a temp
        folder or home. REVIEWED_UNROUTED lists the repo-bound ones by reason; these are the unclassified rest, kept as a
        ratchet (lower the number when one is routed or placed; a new one must be a state path or be routed)."""
        _, (sinks, unrouted), _, targets, no_base = _library()
        # the ratchet's writes the walk still cannot place. jobsreg, lanes, moondraw, moonstore and bus are placed by the walk
        # in the test's own state folder now (sinks report them bound), so they leave the ratchet: lowered, as it asks
        state_writes = {("modelcard.py", "tags"), ("carddiff.py", "_trials")}
        self.assertIn("authored_dir", _local_helpers(_lib_module("callcards.py")))
        state_writes.add(("cardauthor.py", "seal"))
        self.assertLessEqual(state_writes, {(f, fn) for f, fn, _, bound, _ in sinks if not bound})
        self.assertFalse(state_writes & no_base, "a state write no longer has a provably local folder")
        strict = unrouted - set(REVIEWED_UNROUTED)
        self.assertEqual({site: sorted(values) for site, values in targets.items()}, CHECKED_TARGETS)
        self.assertEqual(sorted(set(REVIEWED_PLACED) - strict), [],
                         "reviewed as placed, but the walk places it now (or it is gone): drop it from REVIEWED_PLACED")
        self.assertEqual([k for k, why in REVIEWED_PLACED.items() if len(why) < 20], [], "say why each is placed")
        strict = strict - set(REVIEWED_PLACED)
        parts = strict - no_base
        self.assertEqual(sorted(parts - UNREAD_PARTS), [], "a new write under a placed folder joins a name the walk cannot read: "
                         "start its file name with a literal, or review it into REVIEWED_PLACED")
        self.assertEqual(sorted(UNREAD_PARTS - parts), [], "placed, reviewed, gone, or its folder is not placed any more: "
                         "drop it from fixtures/sink_unread_parts.json")
        new, gone = unplaced_drift(strict & no_base)
        self.assertEqual(new, [], "a new write whose target the walk cannot place: build its path from p.dir / c.state_dir(), "
                         "or route its text through c.redact_local")
        self.assertEqual(gone, [], "named unplaced but placed, routed, reviewed or gone: drop it from UNCLASSIFIED")

    def test_a_new_unplaced_write_that_swaps_for_a_known_one_still_fails(self):  # T-8308: the names are compared, not a count
        swapped = (UNCLASSIFIED - {sorted(UNCLASSIFIED)[0]}) | {("new_unplaced.py", "fresh_write")}
        self.assertEqual(len(swapped), len(UNCLASSIFIED), "the same count: a count ratchet would pass this")
        self.assertEqual(unplaced_drift(swapped), ([("new_unplaced.py", "fresh_write")], [sorted(UNCLASSIFIED)[0]]))

    def test_nested_state_helpers_are_scoped_to_their_own_module(self):
        for module, call in (("lanes.py", "work.workspace(tid)"), ("lanepilot.py", "_pending_path(p, tid)"),
                             ("critic.py", "_keyfile()"), ("settings.py", "_state_file('macros.json')")):
            sample = ast.parse(f"def store(p, tid, body): c.write_atomic({call}, body)")
            with self.subTest(module=module):
                self.assertEqual(sink_findings({module: sample, "elsewhere.py": sample}, strict=True)[1],
                                 {("elsewhere.py", "store")})

    def test_a_unit_folder_helper_is_state_only_in_the_file_that_defines_it(self):  # T-10249: keyed by file, not bare name
        unit = "def bad(p, body):\n    c.write_atomic(os.path.join({call}, 'x'), body)\n"
        for f, call in (("serve.py", "unit_dir()"), ("sentinel.py", "sv.unit_dir()"), ("sentinel.py", "_service_path(p)")):
            with self.subTest(file=f, call=call):
                self.assertEqual(sink_findings({f: ast.parse(unit.format(call=call))}, strict=True)[1], set())
        for f, call in (("cpu.py", "unit_dir()"), ("night.py", "serve.unit_dir()"), ("cpu.py", "_service_path(p)"),
                        ("serve.py", "sv.unit_dir()")):
            with self.subTest(file=f, call=call):
                self.assertEqual(sink_findings({f: ast.parse(unit.format(call=call))}, strict=True)[1], {(f, "bad")})

    def test_the_walk_follows_a_wrap_through_an_alias_a_name_and_a_helper(self):
        for why, src in {
            "an aliased redact_local": "from sampo.core import redact_local as rl\n\ndef ok(p, body):\n"
                                       "    c.write_atomic(os.path.join(p.root, 'x'), rl(body))\n",
            "a name assigned from it": "def ok(p, body):\n    clean = c.redact_local(c.redact(body))\n    out = '# t\\n' + clean\n"
                                       "    c.write_atomic(os.path.join(p.root, 'x'), out)\n",
            "a helper of the file": "def _out(t):\n    return c.redact_local(c.redact(t))\n\ndef ok(p, body):\n"
                                    "    c.write_atomic(os.path.join(p.root, 'x'), _out(body))\n",
            "a write in a with": "def ok(root, body):\n    with open(os.path.join(root, 'CHANGELOG.md'), 'w') as f:\n"
                                 "        f.write(c.redact_local(body))\n",
            "a path outside the repo": "def ok(p, body):\n    c.write_atomic(os.path.join(p.dir, 'x'), body)\n",
            "a read": "def ok(root):\n    with open(os.path.join(root, 'CHANGELOG.md')) as f:\n        return f.read()\n",
        }.items():
            self.assertEqual(sink_findings({"x.py": ast.parse(src)})[1], set(), why)
        other = {"profile.py": ast.parse("def scrub(t):\n    return c.redact_local(t)\n"),
                 "y.py": ast.parse("def ok(p, body):\n    c.write_atomic(os.path.join(p.root, 'x'), profile.scrub(body))\n")}
        self.assertEqual(sink_findings(other)[1], set(), "another module's router, named as module.function")


class UnroutedSinksTheWalkFound(ForemanTestCase):
    """The three repo-bound writes the first walk found carrying user or task text with only c.redact (secrets), never the
    machine's layout or the private terms: AGENTS.md (fm export), the lessons' rule files (fm recall --export-rules) and the
    CHANGELOG line of a close. Each now reads /home/<name> as ~ (redact_local), and an unreadable list writes nothing."""

    HOME = "/home/wombat/proj"  # a made-up name: the layout redact_local hides is any /home/<name>

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def damage(self):
        with open(os.path.join(c.state_dir(), c.PRIVATE_TERMS), "wb") as f:
            f.write(b'["wombat')  # not JSON: the list exists and cannot be read

    def lesson(self, text, files):
        self.fm("task", "new", "Lesson", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        tid = c.load_briefs(self.p)[-1].id
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", "--lesson", text)
        b = next(x for x in c.load_briefs(self.p, include_archive=True) if x.id == tid)
        b.set_section("Files touched", "".join(f"- {f}\n" for f in files))
        c.save_brief(self.p, b)
        return tid

    def test_fm_export_writes_the_home_folder_as_a_tilde_and_refuses_on_an_unreadable_list(self):
        self.teach(f"boom in {self.HOME}/run.sh", "--do", f"rerun {self.HOME}/run.sh")
        target = os.path.join(self.repo, "AGENTS.md")
        self.damage()
        done = self.fm("export", "agents", check=False)
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse(os.path.exists(target), "an unreadable list: nothing written")
        os.remove(os.path.join(c.state_dir(), c.PRIVATE_TERMS))
        self.fm("export", "agents")
        text = read_text(target)
        self.assertIn("rerun ~/proj/run.sh", text)
        self.assertNotIn("wombat", text)

    def test_the_lessons_rule_files_write_the_home_folder_as_a_tilde_and_refuse_on_an_unreadable_list(self):
        tid = self.lesson(f"run {self.HOME}/run.sh from its folder", ["src/run.sh"])
        folder = os.path.join(self.repo, ".claude", "rules", "foreman-lessons")
        self.damage()
        self.assertNotEqual(self.fm("recall", "--export-rules", check=False).returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(folder, f"{tid}.md")), "an unreadable list: nothing written")
        os.remove(os.path.join(c.state_dir(), c.PRIVATE_TERMS))
        self.fm("recall", "--export-rules")
        text = read_text(os.path.join(folder, f"{tid}.md"))
        self.assertIn("run ~/proj/run.sh from its folder", text)
        self.assertNotIn("wombat", text)

    def test_a_retire_with_an_unreadable_list_refuses_before_it_changes_anything(self):
        from sampo import recall
        tid = self.lesson("keep it short", ["src/run.sh"])
        self.fm("recall", "--export-rules")
        self.damage()
        before = dict(recall.retired_lessons(self.p))
        done = self.fm("recall", "--lessons", "--retire", f"{tid}.1", "--why", "no longer helps", check=False)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(recall.retired_lessons(self.p), before, "refused before the retirement was recorded")

    def test_an_export_with_nothing_to_write_does_not_need_the_list(self):
        self.damage()
        self.fm("recall", "--export-rules")  # no lesson with files: nothing lands in the repo, so nothing to refuse

    def test_a_close_s_changelog_line_writes_the_home_folder_as_a_tilde_and_refuses_on_an_unreadable_list(self):
        from types import SimpleNamespace

        from sampo import cli
        path = os.path.join(self.repo, "CHANGELOG.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write("# Changelog\n\n## Unreleased\n\n- older (T-1000).\n")
        task = SimpleNamespace(id="T-9001", meta={})
        fields = {"changelog": f"fm no longer fails in {self.HOME}/run.sh (T-9001)."}
        self.damage()
        cli._changelog_line(self.p, task, fields)  # the task is done by now: reported, not raised (a half-closed task)
        self.assertNotIn("T-9001", read_text(path), "an unreadable list: nothing written")
        os.remove(os.path.join(c.state_dir(), c.PRIVATE_TERMS))
        cli._changelog_line(self.p, task, fields)
        text = read_text(path)
        self.assertIn("fm no longer fails in ~/proj/run.sh (T-9001).", text)
        self.assertNotIn("wombat", text)


class PrivateTermBoundaries(unittest.TestCase):  # T-14434: an underscore separates words, so term_x is the term
    def test_a_term_beside_an_underscore_is_redacted_and_a_longer_word_is_not(self):
        text = "see term_x, term, and terms or a_term"
        for regex, repl in c._private_res(("term",)):
            text = regex.sub(repl, text)
        self.assertEqual(text, "see <private>_x, <private>, and terms or a_<private>")


if __name__ == "__main__":
    unittest.main()
