"""T-5036 (slice of T-4333): every path the library derives from the real home (os.path.expanduser, Path.home, the HOME
variable, the passwd entry) is on a reviewed list. SampoTestCase isolates HOME, FOREMAN_HOME and XDG_STATE_HOME.
Paths outside these locations and tests with a different fixture still need independent review. An AST walk over plugin/lib finds each such derivation, names its enclosing function, guesses whether that
function writes, and fails for any (file, function) that is not on the list with a kind and a reason, for a kind the walk
contradicts (a read that gained a write), and for a stale entry (listed, but the derivation is gone).

What the walk does not see: a value that leaves its function (a helper returns a home path and a caller writes through
it: the helper's entry is reviewed as a write, by hand), a home spelled as a plain string (~ in a literal that a shell or
a child expands), and a derivation through a name it cannot resolve (getattr, exec). The list is a review aid, not a proof."""
import ast
import json
import os
import unittest

from helpers import lib_trees, SampoTestCase

# what each REVIEWED entry looked at: its set of derivation kinds and how many there are (state_write_pins.json). A reviewed
# function that gains a use or a second derivation fails until it is reviewed again and its pin is updated by hand
# (pins_of(inventory(lib_trees())) lists the current ones)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "state_write_pins.json"), encoding="utf-8") as _fh:
    PINS = {tuple(k.split("::")): (tuple(v[0]), v[1]) for k, v in json.load(_fh).items()}

# the call names that make a function a writer. A heuristic over the one function: a helper that only returns a home
# path reads as a read here, and its entry on the list says "write" by hand, naming who writes through it
WRITE_ATTRS = frozenset((
    "write_text", "write_bytes", "mkdir", "makedirs", "touch", "unlink", "rmtree", "rename", "renames", "symlink", "copy2",
    "copyfile", "copytree", "chmod", "utime", "truncate", "write", "writelines", "write_atomic", "append_line", "write_meta",
    "atomic_write"))
SHARED_NAMES = frozenset(("replace", "remove", "link", "copy", "move"))  # str.replace, list.remove: a write only via os, shutil
# a function that names one of these is routed through the sandbox's env: the real home is only its fallback
ROUTED_NAMES = frozenset(("FOREMAN_HOME", "XDG_STATE_HOME", "FOREMAN_STATE"))  # the env names themselves, never a helper:
# setup.paths() names foreman_home() for its link targets and still builds its settings and link paths from the real home
OPEN_WRITE = frozenset("wax+")
KINDS = ("read", "mixed", "write")


def _review(kind, reason, *names):
    """{(file under plugin/lib, qualified function): (kind, reason)} for names written 'file::function'."""
    return {tuple(n.split("::")): (kind, reason) for n in names}


# kind "read": the function only reads the real home, or matches a path against it. "mixed": it writes, but somewhere
# else (the state folder, a temp home): the real home is only read. "write": the real home is a place it, or a caller
# through the path it returns, writes to on purpose; the reason says what keeps a test off the real one. Never a real
# path, name or host in a reason: placeholders only.
REVIEWED = {
    **_review("read", "on another machine: the person's ~/requests, whose notes count as sources of a TREE when they name the project "
              "(T-15274); opens them to read only", "sampo/treerun.py::sources"),
    **_review("read", "on another machine: the claude program in ~/.local/bin, which ssh's PATH often lacks (T-15274); names the file, writes "
              "nothing there", "sampo/treerun.py::own_launch"),
    **_review("mixed", "on another machine: expands the ~ of the project folder that the user named with --host (T-15274); it writes run.json "
              "and stop into the TREE's own folder only, never under that path", "sampo/treerun.py::far"),
    **_review("read", "expands the ~ of a file tool's path (T-6535) to test it against the headless scope and the hooks log; "
              "returns the paths only, opens nothing", "sampo/hooks.py::_mcp_paths"),
    **_review("read", "expands the home folder to name the folders a headless pilot's shell may read and the folders held off it "
              "(T-6535); returns them as a tuple, opens nothing", "sampo/hooks.py::_shell_scope"),
    **_review("read", "compares the account's home folder with the example paths of a check's text (/home/user), so that the real one is "
              "never taken for an example; opens nothing", "sampo/checkwriter.py::_unfit"),
    **_review("read", "counts the files and bytes of the operations cache under the account's cache folder beside Sampo's state and "
              "the transcripts, for `sampo annals` (names and sizes only); a caller can name another folder", "sampo/annals.py::catalogue"),
    **_review("read", "reads a hard exam session's own transcript for its commands. bench._compactions, reviewed below as a write, "
              "then takes that one file away; the session id is a plain name and CLAUDE_CONFIG_DIR moves the folder",
              "sampo/examhard.py::_transcript_events"),
    **_review("read", "reads at most 1 MiB of the settings.json the claude child reads itself, only for its switches to a cloud "
              "account; CLAUDE_CONFIG_DIR moves it", "sampo/ideas.py::_cloud_models"),
    **_review("read", "names the credential folders and login files the kernel's bounds hide from an unattended run; opens none "
              "of them (fence.logins reads the account pool in Sampo's state)", "sampo/sandbox.py::run_hidden"),
    **_review("write", "the reachability cache uses XDG_CACHE_HOME or the account cache for per-library files. "
              "The worker tests supply a temporary cache and cover the missing-home fallback", "sampo/gatereach.py::_cache_path"),
    **_review("read", "self-verification locates existing Rust and browser tool directories before old helpers replace "
              "HOME. It imports no project state. The installation test uses a temporary home", "sampo/lanes.py::_pm_tool_homes"),
    **_review("mixed", "uses the account home only to refuse writes there. The timing file must be under a fixed temp "
              "root, regular, owned and without other links", "sampo/hooks.py::temp_append"),
    **_review("mixed", "names the account's Rust toolchains, Go module cache and Cargo registry for a check's run, which reads them "
              "read-only in the job sandbox. It writes only in the run's own temporary home, links to the registry among it",
              "sampo/checkrun.py::_run"),
    **_review("read", "tests file type and execute permission at the child shell's literal ~/ plugin runner. "
              "Never opens it or writes home. The fixture passes a temporary HOME", "sampo/cli.py::_missing_plugin_runner"),
    **_review("read", "writes nothing: spells out the ~ of a path the caller typed, so the guard judges the place the verb would "
              "write. Its result goes to the guard's write rule before the verb runs. The tests give a temporary HOME",
              "sampo/cli.py::guard_named_writes"),
    **_review("read", "reads a bounded tail of the router log in XDG_CACHE_HOME or the account cache. "
              "Tests provide an isolated cache or temporary HOME", "sampo/watch.py::_router_rows"),
    **_review("write", "only explicit chat-shot passes HOME to a signed-in chat child that can update account state. "
              "Mod tests use a temporary home. Preview tests mock Popen with a disposable HOME",
              "sampo/watch.py::_check_mod"),
    **_review("write", "profile samples and switches default to the user cache. An absolute XDG_CACHE_HOME scopes "
              "both to a test's scratch directory. The fallback is tested under a disposable HOME",
              "sampo/prof.py::<module>", "sampo/py.py::_profile"),
    **_review("read", "locates other tools' session or review files for reading. Sweep bookkeeping goes to project state",
              "sampo/cost.py::_home", "sampo/secfind.py::state_dir"),
    **_review("read", "passes HOME to Git for listing and diffing paths only", "sampo/secscan.py::_git"),
    **_review("read", "normalizes configured state paths for the job's read-only inputs",
              "sampo/sandbox.py::_state_reads", "sampo/sandbox.py::job_env"),
    **_review("read", "compares a path against the home directory without writing it",
              "sampo/serve.py::_worker_tree", "sampo/specexpand.py::_spec_text"),
    **_review("mixed", "T-15846: makes the account's own tool caches (~/.cache/pip, uv, go-build, sampo and ccache's entries) before a worker "
              "starts, which can't make them in its sandbox, and lists the cache folders the worker may write. They are caches, never state; "
              "a test hands in a home of its own or has HOME in its temp folder", "sampo/sandbox.py::session_caches"),
    **_review("mixed", "compares worktree locations with cache paths. The placeholder goes in the supplied Git directory",
              "sampo/serve.py::_sandbox_denied"),
    **_review("read", "compares the config directory to account registrations. The error record goes to Sampo state",
              "sampo/modelup.py::_record_error"),
    **_review("read", "expands a cd target or a Read path only to compare it with a checkout or a file the call names; "
              "nothing is opened for writing",
              "sampo/hooks.py::_builder_from_main",  # T-5776: the cd folder a builder's verb runs in, compared with the repo
              "sampo/hooks.py::_read_target"),  # T-6182: the file a Read opens, resolved so the source gate judges it
    **_review("write", "writes a share page: to the state folder by default (a test's FOREMAN_HOME covers it), or to the out "
              "path the user names (an explicit path is the user's own choice, never a default)",
              "sampo/session.py::share_page"),
    **_review("write", "expands the cargo root the user names in SAMPO_CARGO_ROOT or its FOREMAN_ twin (an explicit absolute "
              "path is the user's own choice, never a default); unset, it is the state folder a test's FOREMAN_HOME covers",
              "sampo/core.py::cargo_lanes_home"),  # T-5440, T-6710
    **_review("write", "the sealed answer-key folder must sit outside the repo and every mission-visible path, so its default "
              "is a fixed host folder; SAMPO_GENESIS_SEALED or its FOREMAN_ twin moves it; only the genesis ledger verb "
              "writes there, and the seal tests pass their own temp folder to genledger.seal",
              "sampo/rune.py::_sealed_dir"),  # T-3891, T-6694
    **_review("read", "expands or matches a path of a command, file or scope it is judging (guard verdict, scope check, "
              "replay of a recorded command); the real home is only compared, nothing is opened for writing",
              "fmguard.py::_expand", "fmguard.py::_here", "fmguard.py::_real_fm.same", "fmguard.py::_run_dir",
              "fmguard.py::_writes_unrun_draft",
              "fmguard.py::_lone_cd",  # T-3911: expands a lone cd's target only to compare it with the cwd; nothing opened
              "fmguard.py::_draft_read",  # T-6668: expands each script or path word a command names, to test it for a draft; read only
              "fmguard.py::_draft_read.imported_drafts",  # T-13999: a ~ in a folder a script puts on sys.path, to look for its modules there; read only
              "fmguard.py::_trusted_tree",  # T-8407: the trusted scratch roots, only to test a path lies under one; nothing is made
              "sampo/hooks.py::_cd_path", "sampo/hooks.py::_credential_read",
              "sampo/workers.py::ssh_dir",  # T-11091: ~/.ssh only to test a worker's identity file lies under it; nothing written
              "sampo/core.py::_config_sig",  # T-13806: stats the user's git config files to key a cache; nothing opened
              "sampo/core.py::home_inputs",  # T-14394: stat .git markers above HOME for the environment hash, no writes
              "sampo/hooks.py::_search_like", "sampo/hooks.py::_root_hit",
              "sampo/hooks.py::_prompt_outline",  # T-5607: expands a prompt-named path to test it lies in the repo
              "sampo/hooks.py::_abs_path", "sampo/hooks.py::_headless_paths", "sampo/hooks.py::_read_range", "sampo/hooks.py::_guard_ctx", "sampo/hooks.py::_rule_hits", "sampo/hooks.py::_ui_changed",
              "sampo/cli.py::_argv", "sampo/cli.py::_guard_ctx", "sampo/cli.py::_queue_preview",
              "sampo/core.py::_until_path", "sampo/core.py::lint_verify",
              "sampo/base/paths.py::_account",  # T-5378: the account's home from the password database; only read, to compare
              "sampo/core.py::real_state_dirs",  # T-5378: the user's own state folders, read for a restriction; a marker is only read
              "sampo/core.py::undo_ok", "sampo/core.py::unrunnable", "sampo/doors.py::_ctx", "sampo/doors.py::_full",
              "sampo/edit.py::_check", "sampo/lanes.py::land_holds", "sampo/recall.py::explain", "sampo/replay.py::_ctx",
              "sampo/replay.py::_store_cwd", "sampo/replay.py::resolve_cwd", "sampo/replay.py::mine",
              "sampo/replay.py::score", "sampo/replay.py::verdicts", "sampo/risk.py::_names", "sampo/risk.py::_rewrite",
              "sampo/risk.py::_targets", "sampo/oracle.py::disagreements", "sampo/oracle.py::ran_in",
              "sampo/smith.py::Run.hidden", "sampo/smith.py::Run.judge", "sampo/smith.py::_snapshot",
              "sampo/smith.py::_strict", "sampo/board.py::part_tests", "sampo/deps.py::_grep",
              "sampo/long.py::_activity", "sampo/tidy.py::dead_paths",
              "sampo/sync.py::_from_mirror", "sampo/rune.py::card", "sampo/settings.py::_guard_block",
              "sampo/callcards.py::<module>", "sampo/callcards.py::_system_reads", "sampo/homemove.py::_parent",
              "sampo/sandbox.py::_homes", "sampo/secrets.py::_claude", "sampo/bench.py::_forms",
              "sampo/hooks.py::_cargo_note.place", "sampo/lanes.py::is_credential", "sampo/localruns.py::rows_path",
              "sampo/smith.py::search_tree_refusal", "sampo/budget.py::_wf_read", "sampo/budget.py::_wf_named",
              "sampo/jobsreg.py::is_secret", "sampo/jobsreg.py::log_ok"),  # T-5911: a script, workflow or log path only read or compared  # T-5553: the path a command names is only compared or read
    **_review("read", "takes the account's login or home name to scrub or recognize it in text; never opens a path under it",
              "sampo/core.py::_home_names", "sampo/profile.py::_home", "sampo/profile.py::_logins", "sampo/page.py::_private",
              "sampo/readme.py::private_hits", "sampo/lake.py::collect", "sampo/sync.py::_namer"),
    **_review("read", "T-15181: says which hooks a person's own commit in a worktree has, and reads the config's hook path; "
              "writes nothing", "sampo/core.py::commit_goes_without"),
    **_review("read", "reads Claude Code's or another tool's files under the real home (transcripts, settings, installed "
              "plugins, its json state, the toolchain); a test that reads them sees this machine's, and only reads",
              "sampo/claude.py::config_dir", "sampo/cost.py::_window", "sampo/cost.py::burn_findings",
              "sampo/cost.py::transcripts_dir", "sampo/friction.py::_transcript_commands", "sampo/plugins.py::claude_dir",
              "sampo/sandbox.py::_settings_path", "sampo/serve.py::_sandbox", "sampo/serve.py::_transcript_mark",
              "sampo/serve.py::trusted", "sampo/settings.py::rows", "sampo/which.py::binary", "sampo/which.py::mcp",
              "sampo/core.py::installed_ids", "sampo/base/paths.py::claude_path", "sampo/core.py::_cargo_config_files",
              "sampo/py.py::find", "sampo/shot.py::chrome", "sampo/relproof.py::_rust", "sampo/find.py::_tool_env",
              "sampo/models.py::secrets_path", "sampo/fastbuild.py::_account_name", "sampo/tidy.py::memory_dir",
              "sampo/doctor.py::_enabled_plugin_paths", "sampo/doctor.py::_login_fm", "sampo/doctor.py::check_dual_install",
              "sampo/doctor.py::check_file_map", "sampo/doctor.py::check_fm_link", "sampo/doctor.py::check_invisible_text",
              "sampo/doctor.py::check_mod_release", "sampo/doctor.py::check_name_collisions",
              "sampo/doctor.py::check_rule_conflicts", "sampo/doctor.py::check_rules_symlink",
              "sampo/doctor.py::check_sampo_link", "sampo/doctor.py::check_usage_burn", "sampo/doctor.py::cmd_wiring",
              "sampo/doctor.py::instruction_files", "sampo/doctor.py::rule_files", "sampo/doctor.py::run_all",
              "sampo/hooks.py::session_context", "sampo/bench.py::_audit", "sampo/bench.py::_transcript_asks"),
    **_review("read", "asks where a folder is, or what the account's home is, and only checks it (the default state folder's "
              "name, the account database's home, a cache folder under XDG_CACHE_HOME or ~/.cache); nothing is opened for "
              "writing", "sampo/base/paths.py::_default_home", "sampo/map.py::_run_cache"),
    **_review("read", "reads where Claude Code's config folder is (CLAUDE_CONFIG_DIR, or the account's default) to test whether "
              "a lane's path sits under it, which Claude Code treats as sensitive; read-only (T-5889)",
              "sampo/pilotsig.py::_claude_folder"),
    **_review("read", "reads aider's own config files in the account's home and in the git root and cwd, to tell whether a "
              "worker runs a Claude model; read-only, and a config that can't be read counts as Claude (T-5849)",
              "sampo/smith.py::_aider_claude"),
    **_review("read", "reads the Codex and Gemini CLI config files in the account's home (CODEX_HOME moves the Codex one), to "
              "tell whether a worker runs a Claude model; read-only, and a config that can't be read counts as Claude (T-5849)",
              "sampo/smith.py::_cli_config_claude"),
    **_review("read", "sizes the state folders no project owns, the test runner's cache and Claude Code's plugin cache, for "
              "tidy's footprint; sizing only, a removal is tidy --apply's", "sampo/tidy.py::_machine_units"),
    **_review("read", "lists the test runner's cache files (XDG_CACHE_HOME, or the account's cache folder) with the project each "
              "belongs to, for tidy's footprint; listing only", "sampo/tidy.py::_run_cache_rows"),
    **_review("mixed", "the function writes the state folder (FOREMAN_HOME, XDG_STATE_HOME: sandboxed in a test) or a temp "
              "folder it makes; the real home is only read, or it is the temporary HOME the function sets for a child",
              "sampo/cli.py::_attachment", "sampo/cli.py::_sign_receipt",  # cmd_audit's read moved to design_shots (T-10811)
              "sampo/demo.py::cmd_release_check", "sampo/mcp.py::cmd_new",
              "sampo/replay.py::cmd_replay", "sampo/smith.py::install_warning", "sampo/tidy.py::check_global"),
    **_review("write", "removes or moves the session file of the id a bench run just kept, under the Claude config folder; "
              "a test points CLAUDE_CONFIG_DIR at a temp folder (test_bench)", "sampo/bench.py::_compactions"),
    **_review("write", "returns the cache folder a benchmark download writes into; real by design (a cache survives a run)",
              "sampo/benchtb.py::cache_dir"),
    **_review("write", "returns the folders sampo link writes the rules into for each agent (Codex, Gemini, OpenCode); "
              "FOREMAN_NO_LINK and CODEX_HOME keep a test out of them", "sampo/agents.py::_config_dirs"),
    **_review("write", "returns the folder the Jeff export trains and writes into; SAMPO_JEFF_HOME or FOREMAN_JEFF_HOME "
              "moves it", "sampo/jeffexport.py::jeff_home"),
    **_review("write", "the plugin-folder migration rewrites settings.json and the plugin files under this folder; "
              "CLAUDE_CONFIG_DIR moves it", "sampo/pluginmove.py::config_dir"),
    **_review("write", "makes a 0700 child root in XDG_CACHE_HOME or ~/.cache if XDG_RUNTIME_DIR is unsafe. "
              "The child and its parents are checked for ownership before use. Tests isolate the cache and HOME",
              "sampo/ideas.py::safe_root"),
    **_review("write", "returns the folder of the systemd user units sampo serve installs; XDG_CONFIG_HOME moves it",
              "sampo/serve.py::unit_dir"),
    **_review("read", "the factory unit's HOME: where the account's home is a link, the unit gets the real folder. Reads the "
              "home to name it in the unit file and writes nothing", "sampo/factory/serve.py::_run_env"),
    **_review("write", "returns Claude Code's settings folder, which sampo install and doctor repair rewrite; "
              "CLAUDE_CONFIG_DIR moves it but only inside the home folder", "sampo/settings.py::claude_dir"),
    **_review("write", "the signing path is account-scoped. helpers.py substitutes temporary files for these "
              "two functions in the test process and its Python children",
              "sampo/selfgate.py::_keyfile", "sampo/critic.py::_keyfile"),
    **_review("read", "abbreviates the selected checkout relative to HOME when generating managed install text",
              "sampo/setup.py::_block"),
    **_review("read", "compares both standard install aliases and the target before allowing a PATH link update",
              "sampo/setup.py::_moved_bin"),
    **_review("write", "SampoTestCase supplies a fresh account HOME for settings, links, and Codex config, "
              "including subprocesses. SettingsHome exercises both paths.",
              "sampo/setup.py::paths", "sampo/modelup.py::codex_newest"),
    **_review("write", "the home the native fast path installs and looks up cargo files in: the account's, never the "
              "caller's $HOME; fastbuild's callers pass home= to a test", "sampo/fastbuild.py::account_home"),
    **_review("write", "expands the checkout a user names (`sampo update --repo PATH`, a ~ as the shell would) or the one this "
              "sampo runs from, and writes that install's own files; it is not state. Every test names a temp checkout "
              "(test_update's --repo and its temp roots)", "sampo/update.py::run"),
    **_review("read", "reads the free space of the account's home filesystem for the disk floor a watch tick checks; "
              "a read of the disk's size, nothing is opened or made (T-8407)", "sampo/watchdog.py::overnight"),
    **_review("write", "returns the default scratch root under the cache home (XDG_CACHE_HOME, or the account's ~/.cache), "
              "which scratch_base writes Sampo's scratch trees into: a write by hand through this path, not a read of a home "
              "(it is not one of the five read-only expanduser sites). FOREMAN_SCRATCH_ROOT moves it, and a test names that (T-4735)",
              "sampo/core.py::scratch_default"),
    **_review("read", "reads the lane's git config, the attributes files of its git dirs and the core.attributesFile path, "
              "expanded the way git expands it (a ~ too), to refuse a driver before a git call; read-only, runs nothing "
              "(T-5707, a2d4511b6)", "sampo/lanepilot.py::_driver_problem"),
    **_review("read", "takes the account's home for a credential folder to compare the path with (near), and the Ward's "
              "list; a denied path is only tested against it, nothing is opened (T-7730)", "sampo/auditrun.py::_credential_paths"),
    **_review("read", "forms the scratch-folder name prefixes a pilot's cwd may carry, under the account's XDG cache (default ~/.cache) "
              "or XDG_RUNTIME_DIR; the sweep that removes folders (prune_pilot_transcripts) works under the Claude config "
              "folder, which a test points at a temp one (T-6350)", "sampo/ideas.py::_pilot_prefixes"),
    **_review("read", "names the test runner's run-record folder for a repo (XDG_CACHE_HOME, or the account's ~/.cache); the "
              "runner writes it, and this only lists and reads its records", "sampo/measure.py::runs_folder"),
    **_review("read", "names the git config files a hub reads for merge drivers: the account's ~/.gitconfig and the XDG git "
              "config (XDG_CONFIG_HOME, or ~/.config); read-only (T-7339)", "sampo/serve.py::_hub_sources"),
    **_review("read", "the replay root for a command with no project: the account's home, which the replay only compares with "
              "a recorded command's cwd; nothing is opened", "sampo/wardhead.py::replay_verdict.verdict"),
    **_review("read", "reads the guard's own test corpora under tests/fixtures and replays their commands; the account's home "
              "is only the replay root for a case with no cwd; nothing is written", "sampo/wardhead.py::corpus_families"),
    **_review("mixed", "writes the watcher's systemd user unit under XDG_CONFIG_HOME or the account's ~/.config (the only folder "
              "systemd --user loads from) and enables it with systemctl --user; the cpu-when tests set HOME to their own "
              "folder and stub systemctl (T-8475)", "sampo/cpu.py::_install_watch"),
    **_review("write", "returns the folder a user's panels.json is written into (XDG_CONFIG_HOME, or the account's ~/.config): "
              "_edit writes it for sampo board panel add --user; the tests point XDG_CONFIG_HOME at a temp folder (T-8475)",
              "sampo/custompanels.py::config_dir"),
    **_review("read", "opens a user's panel data file under the config folder or the project with O_NONBLOCK and O_NOFOLLOW, "
              "and reads it; nothing is written (T-8475)", "sampo/custompanels.py::_file_data"),
    **_review("read", "runs the user's own panel command (a user panel only, never a repo's) with the config folder as its cwd, "
              "and reads its output; Sampo writes nothing of its own (T-8475)", "sampo/custompanels.py::_cmd_data"),
    **_review("read", "expands an account's config folder (a registry entry, the session's CLAUDE_CONFIG_DIR or ~/.claude) only "
              "to compare it with the pool's folders; the registry and ledger it writes live in the state folder "
              "(T-6403)", "sampo/accounts.py::accounts", "sampo/accounts.py::here_name",
              "sampo/accounts.py::fail_over_dir"),
    **_review("mixed", "expands the folder the user registers (refused when it is the home folder itself) and makes it, and "
              "links ~/.claude's shared settings into it; the real home is only read, the writes land in the account's "
              "own folder, a temp folder in the tests, which point HOME at a temp home (T-6403)",
              "sampo/accounts.py::add", "sampo/accounts.py::_seed"),
    **_review("read", "returns the default scratch root path under the cache home, making nothing; its callers make it, "
              "and the tests set XDG_CACHE_HOME or FOREMAN scratch to a temp folder (T-9185)", "sampo/core.py::scratch_default"),
    **_review("read", "reads the free disk space of the home folder's filesystem for the overnight note; nothing is "
              "written there (T-8186)", "sampo/watchdog.py::overnight"),
    **_review("read", "expands a path only to judge it (a draft a python command would run, a tree Sampo's code later "
              "executes); the guard opens nothing for writing (T-6668, T-6189)", "fmguard.py::_draft_read",
              "fmguard.py::_trusted_tree"),
    **_review("read", "resolves the path replay --candidate names, to read the guard's verdict; nothing is written",
              "fmguard.py::_loads_a_guard"),
    # T-10811: the 104-lane merge (2026-12-04) brought these in untested; each was read before it was placed here
    **_review("read", "expands a screenshot name a brief quotes, skips any under a dot-folder, and keeps the ones that exist "
              "for the design reviewer to look at; nothing is opened for writing (T-6187)", "sampo/cli.py::design_shots"),
    **_review("read", "makes a child's FOREMAN_STATE, FOREMAN_HOME, XDG_STATE_HOME, HOME and temp-dir values absolute so a "
              "child started in / reads the paths its parent did; it opens nothing (T-6343)", "sampo/core.py::detached_env"),
    **_review("read", "expands an edit's ~/ target so the edit hooks judge the file it really names; the hook only compares "
              "the path (T-3935)", "sampo/hooks.py::_edit_path"),
    **_review("read", "lists the agent transcript folders (CLAUDE_CONFIG_DIR first) to read which outside scripts sessions "
              "ran; nothing is written there (T-3935)", "sampo/repeats.py::_all_folders"),
    **_review("read", "the home folder is only the upward walk's stop when looking for the git repo a script sits in "
              "(T-3935)", "sampo/repeats.py::_in_repo"),
    **_review("read", "expands a ~/ word of a recorded command to the script path it names, which is then only read and "
              "compared (T-3935)", "sampo/repeats.py::_expand"),
    **_review("write", "returns the test runner's cache folder (XDG_CACHE_HOME first) whose old timing files sampo tidy "
              "removes; the tests point XDG_CACHE_HOME at their own temp folder (helpers) (T-5948)",
              "sampo/tidy.py::run_cache_dir"),
    # reviewed when the repo-shape train found them (T-11363)
    **_review("read", "resolves a command's cd target, expanded, to test whether it is a git checkout (a builder's verb is "
              "refused from the main tree); nothing is opened for writing", "sampo/hooks.py::_builder_from_main",
              "sampo/hooks.py::_shell_places"),  # T-14279
    **_review("read", "resolves a Read's path, expanded, to its real file for the source gate and the line count; nothing "
              "is written", "sampo/hooks.py::_read_target"),
    **_review("write", "writes the share page to the path the user gives with --out (expanded; default the state folder's "
              "shares/ID.html); the share tests pass a temp --out, never the real home (T-8909)",
              "sampo/session.py::share_page"),
    # reviewed for the big merge: each function read to its end, and its callers where it returns a path
    **_review("read", "resolves a path the judged command names (a program, a copy's target, a script, a tmux socket, a verify "
              "file) as the shell would, to compare it or to read that file; nothing is written", "fmguard.py::_cmd_file",
              "fmguard.py::_copy_lands", "fmguard.py::_far_text", "fmguard.py::_home_tool", "fmguard.py::_made_program", "fmguard.py::_path_gains_tools", "fmguard.py::_settings_asked",
              "fmguard.py::_tmux_check", "fmguard.py::_verify_texts"),
    **_review("read", "spells ~ or $HOME out in a path a judged command or script names, as the shell would, to compare it or to "
              "read that script; nothing is written", "fmguard.py::_check_once", "fmguard.py::_script_read",
              "fmguard.py::_own_bench",
              "fmguard.py::_state_follow", "fmguard.py::_state_walk", "fmguard.py::_Words.named"),
    **_review("read", "puts the home folder into a pattern that finds a command's own move of ~/.claude; nothing is opened",
              "fmguard.py::_names_state"),
    **_review("read", "reads a file a builder's command sources, up to 256 KB and only a regular one, to learn whether it writes "
              "a task or moves the shell", "sampo/hooks.py::_hidden_move"),
    **_review("read", "takes HOME from the environment `sampo prove` made for its copy, a temp folder, never the account's",
              "sampo/sandbox.py::check_box"),
    **_review("read", "hands the home folder to the credential list, to test the paths of a git command against it; nothing "
              "is opened", "fmguard.py::_git_history_credential"),
    **_review("read", "takes the login's name from the passwd entry, to compare the user a command names with it",
              "fmguard.py::_user_name"),
    **_review("mixed", "reads the script a judged command runs, through os.open with O_RDONLY (T-14032). The walk takes an "
              "os.open with computed flags for a write; this one can't make or change a file", "fmguard.py::_script_text"),
    **_review("read", "stops the walk for a .git entry at the home folder, which it only compares with",
              "sampo/accounts.py::_in_a_repo"),
    **_review("read", "looks whether the shared files are in ~/.claude and linked in the account's folder; _seed, reviewed on "
              "its own, makes the links", "sampo/accounts.py::_seed_state"),
    **_review("read", "expands the session's config folder to find its account in the pool; the ledger it reads is in the "
              "state folder", "sampo/accounts.py::reset_passed", "sampo/modelup.py::drive_blocked"),
    **_review("read", "names the folder of organization.toml and automations.toml (SAMPO_CONFIG_DIR, or ~/.config/sampo). "
              "Its one caller lists the two files to read", "sampo/automations.py::config_dir"),
    **_review("read", "expands the words of an entry's command, to find the scripts it names and tell whether one changed since the "
              "user's trust (T-5476); it only reads them", "sampo/automations.py::_command_files"),
    **_review("write", "names a probe file in the home folder that the jail must refuse: only when the jail fails can the probe "
              "child make it, and the check is red then. Its own scratch is a temp folder", "sampo/doctor.py::check_card_jail"),
    **_review("read", "looks with lstat whether a path that an ls named is missing; a name that is still ~ after expansion is a home "
              "Python can't name, and is not looked at (T-12275)", "sampo/hooks.py::_ls_path_missing"),
    **_review("read", "works out the folder that a recorded card call's `cd` led to, and compares it as text with the paths of later "
              "events (T-8802): nothing is opened or looked up", "sampo/callcards.py::_call_cwd"),
    **_review("read", "compares a repository's root with the home folder, to save less of a home that is a repository "
              "(T-14395); the snapshot goes to that repository's own refs", "sampo/hooks.py::_snapshot_note"),
    **_review("write", "names the user's CLAUDE.md and the project's memory index (CLAUDE_CONFIG_DIR, or ~/.claude): `sampo "
              "instructions revert ID --apply` writes an earlier version back to them; the tests run under a temporary HOME",
              "sampo/instructions.py::stack"),
    **_review("read", "names the transcripts folder (CLAUDE_CONFIG_DIR, or ~/.claude) and reads the sessions in it; what it "
              "files goes to the state folder", "sampo/mine.py::sweep"),
    **_review("read", "compares a sensitive project's root with the home folder, to hide its path written with ~ too; nothing "
              "is opened (T-13670)", "sampo/profile.py::host_memories"),
    **_review("read", "reads the host names of ~/.ssh/config, so that a publication can be checked for them",
              "sampo/profile.py::machine_names"),
}


def _is_write_call(n):
    fn = n.func
    name = fn.attr if isinstance(fn, ast.Attribute) else fn.id if isinstance(fn, ast.Name) else ""
    if name == "open":
        mode = n.args[1] if len(n.args) > 1 else next((k.value for k in n.keywords if k.arg == "mode"), None)
        if mode is None:
            return False
        return not isinstance(mode, ast.Constant) or bool(OPEN_WRITE & set(str(mode.value)))
    if name in SHARED_NAMES:
        base = fn.value if isinstance(fn, ast.Attribute) else None
        return isinstance(base, ast.Name) and base.id in ("os", "shutil")
    return name in WRITE_ATTRS


def _home_use(n, alias):
    """Why a node is a derivation from the real home, or ''. alias: {local name: the name it was imported as}."""
    if isinstance(n, ast.Call):
        fn = n.func
        name = fn.attr if isinstance(fn, ast.Attribute) else alias.get(fn.id, fn.id) if isinstance(fn, ast.Name) else ""
        if name == "expanduser":
            return "expanduser"
        if name == "expandvars" and n.args and isinstance(n.args[0], ast.Constant) and "HOME" in str(n.args[0].value):
            return "expandvars"
        if name == "home" and isinstance(fn, ast.Attribute):
            b = fn.value
            if (isinstance(b, ast.Name) and alias.get(b.id, b.id) == "Path") or (isinstance(b, ast.Attribute) and b.attr == "Path"):
                return "Path.home"
        if name == "getpwuid":
            return "getpwuid"
        if name in ("get", "getenv", "pop") and n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value == "HOME":
            return "HOME"
    if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Load) and isinstance(n.slice, ast.Constant) \
            and n.slice.value == "HOME":
        return "HOME"  # a read of the variable: env["HOME"] = tmp sets a child's home, it derives nothing
    return ""


def _is_routed_name(n):
    return (isinstance(n, ast.Constant) and n.value in ROUTED_NAMES) or (isinstance(n, ast.Name) and n.id in ROUTED_NAMES)


def _reads_routed(n):
    """True when a node reads one of the sandbox env names: env.get(NAME), getenv(NAME), env[NAME], NAME in env. A bare
    mention (env.pop(NAME), a scrub list, a keep tuple) routes nothing."""
    if isinstance(n, ast.Call):
        fn = n.func
        name = fn.attr if isinstance(fn, ast.Attribute) else fn.id if isinstance(fn, ast.Name) else ""
        return name in ("get", "getenv") and bool(n.args) and _is_routed_name(n.args[0])
    if isinstance(n, ast.Subscript):
        return isinstance(n.ctx, ast.Load) and _is_routed_name(n.slice)
    if isinstance(n, ast.Compare):
        return _is_routed_name(n.left) and any(isinstance(o, (ast.In, ast.NotIn)) for o in n.ops)
    return False


def home_uses(tree):
    """({(qualified function, use): [line, ...]} of the real-home derivations in one parsed file that are not routed,
    {qualified function: True if it writes}). A function that reads FOREMAN_HOME, XDG_STATE_HOME or FOREMAN_STATE keeps
    the real home as a fallback only: routed, not reported."""
    alias = {a.asname: a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) for a in n.names if a.asname}
    uses, writes, named = {}, {}, {}

    def scope(node, trail):
        here = trail
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            here = trail + [node.name]
        q = ".".join(here) or "<module>"
        why = _home_use(node, alias)
        if why:
            uses.setdefault((q, why), []).append(node.lineno)
        if isinstance(node, ast.Call) and _is_write_call(node):
            writes[q] = True
        if _reads_routed(node):
            named[q] = True
        for ch in ast.iter_child_nodes(node):
            # a decorator and a default belong to the scope around the function, not to it
            outside = isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and (
                ch in node.decorator_list or ch in node.args.defaults or ch in node.args.kw_defaults)
            scope(ch, trail if outside else here)

    scope(tree, [])
    return {k: v for k, v in uses.items() if not named.get(k[0])}, writes


def inventory(trees):
    """{(file, function): (expected kind, [uses], [lines])} for (file, tree) pairs. The expected kind is "mixed" when the
    function writes at all, else "read": whether the real home is what it writes to is the reviewer's to say."""
    found = {}
    for f, tree in trees:
        uses, writes = home_uses(tree)
        del tree  # drop the previous module before requesting the next one
        for (q, why), lines in uses.items():
            _, seen, at = found.get((f, q), ("", [], []))
            found[(f, q)] = ("mixed" if writes.get(q) else "read", sorted(set(seen) | {why}), at + lines)
    return found


def pins_of(found):
    """{(file, function): (sorted uses, number of derivations)}: what a review looked at."""
    return {k: (tuple(v[1]), len(v[2])) for k, v in found.items()}


def judge(found, reviewed, pins=None):
    """The problems between what the walk found and a reviewed list: [] when they agree. A reviewed "write" stands on
    either expected kind (a helper that returns the path writes nothing itself); "read" and "mixed" must match the walk."""
    out = []
    for key, (expected, uses, lines) in sorted(found.items()):
        f, q = key
        if key not in reviewed:
            out.append(f"{f}:{min(lines)} {q}: {'/'.join(uses)} reaches the real home ({expected}): route it through "
                       f"FOREMAN_HOME or XDG_STATE_HOME, or review it into REVIEWED with a reason")
        elif reviewed[key][0] not in (expected, "write"):
            out.append(f"{f}:{min(lines)} {q}: reviewed as {reviewed[key][0]}, but the walk finds a {expected} now: "
                       f"review it again")
    for key, (expected, uses, lines) in sorted(found.items()) if pins is not None else ():
        if key in reviewed and key in pins and (not set(uses) <= set(pins[key][0]) or len(lines) > pins[key][1]):
            out.append(f"{key[0]}:{min(lines)} {key[1]}: {'/'.join(uses)} x{len(lines)} goes beyond what was reviewed "
                       f"({'/'.join(pins[key][0])} x{pins[key][1]}): review it again, then update PINS")
        elif key in reviewed and key not in pins:
            out.append(f"{key[0]} {key[1]}: reviewed but not pinned: add it to PINS")
    for key in sorted(set(reviewed) - set(found)):
        out.append(f"{key[0]} {key[1]}: reviewed, but no longer reaches the real home: drop it from REVIEWED")
    for key, (kind, reason) in sorted(reviewed.items()):
        if kind not in KINDS or not reason.strip() or reason.lstrip().upper().startswith("GAP"):
            out.append(f"{key[0]} {key[1]}: a kind (read, mixed or write) and a reason are both needed")
    return out


def parsed(**files):
    """(name, tree) pairs for sources given as name=text, the way lib_trees returns them."""
    return [(name.replace("__", "/") + ".py", ast.parse(text)) for name, text in files.items()]


class SettingsHome(SampoTestCase):
    def test_the_setup_links_and_model_repair_write_only_under_this_test_home(self):
        from pathlib import Path
        from unittest import mock
        from sampo import modelup, setup
        root = Path(self.tmp)
        home = Path.home().resolve()
        self.assertTrue(home.is_relative_to(root))
        for key, path in setup.paths().items():
            if key not in ("rules_target", "fm_target", "sampo_target", "wrapper"):
                self.assertTrue(Path(path).resolve().is_relative_to(root), key)
        settings = home / ".codex"
        settings.mkdir()
        config = settings / "config.toml"
        config.write_text('model = "old"\n')
        (settings / "models_cache.json").write_text('{"models": [{"slug": "current", "priority": 1}]}')
        with mock.patch.object(modelup, "newest_on", return_value=True), mock.patch.object(modelup, "pinned", return_value=False):
            self.assertEqual(modelup.codex_newest(), "old -> current")
        self.assertEqual(config.read_text(), 'model = "current"\n')

    def test_python_children_inherit_the_same_private_account(self):
        import subprocess
        import sys
        from pathlib import Path
        target = subprocess.check_output([sys.executable, "-c", "from pathlib import Path; print(Path.home())"],
                                         text=True).strip()
        self.assertTrue(Path(target).resolve().is_relative_to(Path(self.tmp)))
        self.assertEqual(Path(target), Path.home())


class StateWriteInventory(unittest.TestCase):
    def test_a_gap_cannot_be_a_review_reason(self):
        key = ("setup.py", "paths")
        finding = {key: ("write", ("HOME",), (1,))}
        self.assertTrue(judge(finding, {key: ("write", "  GAP: unconfined write")}))
        self.assertFalse(judge(finding, {key: ("write", "private test HOME")}))

    def test_file_inventory_releases_the_previous_tree_before_parsing_the_next_one(self):
        import weakref

        def sources():
            node = ast.parse("import os\nplace = os.path.expanduser('~')")
            first = weakref.ref(node)
            yield "one.py", node
            del node
            self.assertIsNone(first())
            yield "two.py", ast.parse("from pathlib import Path\nplace = Path.home()")
        result = inventory(sources())
        self.assertEqual(set(result), {("one.py", "<module>"), ("two.py", "<module>")})

    def test_every_real_home_derivation_in_the_library_is_reviewed(self):
        self.maxDiff = None  # the whole list of findings, not a cut of it
        found = inventory(lib_trees())
        self.assertGreater(len(found), 50, "the walk found about 120: a walk that finds none is broken, not clean")
        self.assertEqual(judge(found, REVIEWED, PINS), [])

    def test_a_synthetic_home_write_is_caught(self):
        # the walk's own proof: each way to reach the real home, written into a made-up module, is found and named
        src = {"fresh": (
            "import os\nfrom pathlib import Path\nfrom os.path import expanduser as eu\n\n"
            "def save(text):\n    path = os.path.join(os.path.expanduser('~'), '.notes')\n"
            "    with open(path, 'w') as f:\n        f.write(text)\n\n"
            "def alias_save():\n    Path(eu('~/x')).write_text('y')\n\n"
            "def lib_save():\n    (Path.home() / 'y').mkdir()\n\n"
            "def env_save():\n    os.makedirs(os.environ['HOME'] + '/z')\n\n"
            "def getenv_save():\n    os.makedirs(os.getenv('HOME'))\n\n"
            "def var_save():\n    os.makedirs(os.path.expandvars('$HOME/w'))\n")}
        found = inventory(parsed(**src))
        self.assertEqual(sorted(q for _, q in found), ["alias_save", "env_save", "getenv_save", "lib_save", "save", "var_save"])
        self.assertEqual({v[0] for v in found.values()}, {"mixed"}, "each one writes")
        problems = judge(found, {})
        self.assertEqual(len(problems), 6, problems)
        self.assertIn("fresh.py:6 save: expanduser reaches the real home (mixed)", problems[-2])

    def test_a_reviewed_entry_is_kept_honest(self):
        src = parsed(fresh="import os\n\ndef peek():\n    return open(os.path.expanduser('~/.rc')).read()\n")
        found = inventory(src)
        self.assertEqual(found, {("fresh.py", "peek"): ("read", ["expanduser"], [4])})
        self.assertEqual(judge(found, {("fresh.py", "peek"): ("read", "only reads the user's rc file")}), [])
        # a read that gained a write: the walk now says mixed, so the old review stands no longer
        grown = parsed(fresh="import os\n\ndef peek():\n    p = os.path.expanduser('~/.rc')\n    os.remove(p)\n")
        again = judge(inventory(grown), {("fresh.py", "peek"): ("read", "only reads")})
        self.assertEqual(len(again), 1, again)
        self.assertIn("reviewed as read, but the walk finds a mixed now", again[0])
        self.assertEqual(judge(inventory(grown), {("fresh.py", "peek"): ("write", "removes the rc on purpose")}), [])
        # stale: reviewed, the derivation gone
        gone = judge({}, {("fresh.py", "peek"): ("read", "only reads")})
        self.assertEqual(len(gone), 1, gone)
        self.assertIn("no longer reaches the real home", gone[0])
        # a bare entry: no reason, and a kind that is not one
        bare = judge(found, {("fresh.py", "peek"): ("read", "  ")})
        self.assertEqual(len(bare), 1, bare)
        self.assertEqual(len(judge(found, {("fresh.py", "peek"): ("maybe", "text")})), 2)

    def test_a_derivation_routed_through_the_sandbox_env_is_not_reported(self):
        routed = parsed(core=(
            "import os\n\ndef foreman_home():\n    h = os.environ.get('FOREMAN_HOME')\n    if h:\n        return h\n"
            "    return os.path.join(os.path.expanduser('~'), '.state')\n\n"
            "def other():\n    return os.path.expanduser('~')\n"))
        self.assertEqual([q for _, q in inventory(routed)], ["other"], "only the unrouted one")
        # a helper's name is not the env's: setup.paths() names foreman_home() and still builds real-home paths
        helper = parsed(setup="import os\n\ndef paths():\n    fh = foreman_home()\n    return os.path.expanduser('~'), fh\n")
        self.assertEqual([q for _, q in inventory(helper)], ["paths"])

    def test_the_walk_finds_a_nested_function_and_a_class_method_by_name(self):
        src = parsed(fresh=(
            "import os\n\nclass Run:\n    def go(self):\n        def inner():\n            return os.path.expanduser('~')\n"
            "        return inner\n"))
        self.assertEqual([q for _, q in inventory(src)], ["Run.go.inner"])

    def test_a_reviewed_function_cannot_gain_a_home_use(self):
        old = parsed(fresh="import os\n\ndef keep():\n    os.makedirs(os.path.expanduser('~/.a'))\n")
        found = inventory(old)
        pins = pins_of(found)
        reviewed = {("fresh.py", "keep"): ("mixed", "writes its own folder")}
        self.assertEqual(judge(found, reviewed, pins), [])
        # a second kind of derivation in the same function
        grown = parsed(fresh="import os\nfrom pathlib import Path\n\ndef keep():\n    os.makedirs(os.path.expanduser('~/.a'))\n"
                       "    (Path.home() / 'x').mkdir()\n")
        again = judge(inventory(grown), reviewed, pins)
        self.assertEqual(len(again), 1, again)
        self.assertIn("Path.home", again[0])
        # a second derivation of the same kind
        twice = parsed(fresh="import os\n\ndef keep():\n    os.makedirs(os.path.expanduser('~/.a'))\n"
                       "    os.makedirs(os.path.expanduser('~/.b'))\n")
        self.assertEqual(len(judge(inventory(twice), reviewed, pins)), 1)
        # a reviewed entry with no pin is a problem too
        self.assertEqual(len(judge(found, reviewed, {})), 1)

    def test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing(self):
        src = parsed(fresh=(
            "import os\nfrom pathlib import Path\n\ndef scrub():\n    os.environ.pop('FOREMAN_HOME')\n"
            "    Path.home().joinpath('.x').write_text('y')\n\n"
            "def keep():\n    k = ('FOREMAN_HOME', 'PATH')\n    return os.path.expanduser('~'), k\n\n"
            "def routed():\n    return os.environ.get('FOREMAN_HOME') or os.path.expanduser('~')\n\n"
            "def routed_in():\n    if 'FOREMAN_HOME' in os.environ:\n        return os.environ['FOREMAN_HOME']\n"
            "    return os.path.expanduser('~')\n"))
        self.assertEqual(sorted(q for _, q in inventory(src)), ["keep", "scrub"])


if __name__ == "__main__":
    unittest.main()
