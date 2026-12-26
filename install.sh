#!/usr/bin/env bash
# Sampo bootstrap. Public repo:
#   curl -fsSL https://raw.githubusercontent.com/ChaseSunstrom/sampo/main/install.sh | bash
# Private repo (uses your gh login):
#   gh repo clone ChaseSunstrom/sampo ~/.claude/sampo && ~/.claude/sampo/install.sh
#
# Options:
#   --build          open Claude Code on the Sampo build (rebuild or resume from BUILD_PROMPT.md)
#   --desktop        also install Foreman Desktop from its newest release (Linux x86_64 AppImage, macOS app)
#   --no-plugins     skip setup-plugins.sh
#   --bypass         make bypassPermissions the default permission mode without asking
#   --no-bypass      don't set it, and don't ask (on a terminal the installer asks; with no terminal it doesn't set it)
#   --local-models   pull the pinned Ollama embedding models (bge-m3, nomic-embed-text) for the moons funnel; needs ollama installed
#   --no-local-models  don't, and don't ask (on a terminal the installer asks; with no terminal it doesn't pull)
#   --no-mod         don't install the sampo-ui mod (band above the prompt, dashboard pane, toasts)
#   --no-wiring      don't wire Sampo into ~/.claude (statusLine wrapper, deny rules, CLAUDE.md block, rules symlink)
#   --no-native      don't build the native guard binary (step 10; the full doctor run passes it)
#   --no-migrate     don't move an install under the old plugin id to sampo@sampo (the full doctor run passes it)
#   anything else    passed through to setup-plugins.sh (e.g. --security, --docs, --apply-conflicts)
# Environment:
#   SAMPO_REPO     git URL to clone (default below)
#   SAMPO_HOME     where to put it (fresh ~/.claude/sampo, established ~/.claude/foreman updated in place)
#   SAMPO_DESKTOP_REPO  GitHub owner/repo the desktop app's releases come from (default below)
#   (the old FOREMAN_REPO, FOREMAN_HOME and FOREMAN_DESKTOP_REPO still work; the SAMPO_ name wins when both are set)
set -euo pipefail

SAMPO_REPO="${SAMPO_REPO:-${FOREMAN_REPO:-https://github.com/ChaseSunstrom/sampo.git}}"
# T-5296: match core.foreman_home when either home exists. A real legacy folder wins over
# a stray new directory. The link left by a completed move names the new checkout.
SAMPO_HOME="${SAMPO_HOME:-${FOREMAN_HOME:-}}"
if [ -z "$SAMPO_HOME" ]; then
  SAMPO_HOME="$HOME/.claude/sampo"
  old_home="$HOME/.claude/foreman"
  if [ -d "$old_home" ] && { [ ! -L "$old_home" ] || [ ! -d "$SAMPO_HOME" ]; }; then
    SAMPO_HOME="$old_home"
  fi
fi
SAMPO_DESKTOP_REPO="${SAMPO_DESKTOP_REPO:-${FOREMAN_DESKTOP_REPO:-ChaseSunstrom/foreman-desktop}}"

EMBED_PINS="bge-m3:567m nomic-embed-text:v1.5"   # T-2880: exact tags (doctor.EMBED_PINS is the same list)

BUILD=0 PLUGINS=1 BYPASS=ask LOCAL=ask WIRING=1 MOD=1 NATIVE=1 MIGRATE=1 DESKTOP=0 PASS=()

for arg in "$@"; do
  case "$arg" in
    --build) BUILD=1 ;;
    --desktop) DESKTOP=1 ;;
    --no-plugins) PLUGINS=0 ;;
    --bypass) BYPASS=1 ;;
    --no-bypass) BYPASS=0 ;;
    --local-models) LOCAL=1 ;;
    --no-local-models) LOCAL=0 ;;
    --no-mod) MOD=0 ;;
    --no-wiring) WIRING=0 ;;
    --no-native) NATIVE=0 ;;
    --no-migrate) MIGRATE=0 ;;
    -h|--help) sed -n '2,24p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) PASS+=("$arg") ;;
  esac
done

say() { printf '\033[1m==>\033[0m %s\n' "$*"; }
die() { printf 'sampo: %s\n' "$*" >&2; exit 1; }
# Every step reports one line: ✓ done, • skipped (with the reason), ! needs you (with the action). The lists feed finish().
DONE=() SKIPPED=() NEEDS=()
ok()   { printf '  ✓ %s\n' "$*"; DONE+=("$*"); }
skip() { printf '  • %s\n' "$*"; SKIPPED+=("$*"); }
need() { printf '  ! %s\n' "$*"; NEEDS+=("$*"); }

command -v git >/dev/null 2>&1 || die "'git' is required but not on PATH"
# Claude Code is one surface, not a requirement (T-2174): without it the CC-only steps (plugins, the plugin itself,
# the permission mode, ~/.claude wiring) are skipped and Sampo goes into whichever other agents are here.
CLAUDE=1; command -v claude >/dev/null 2>&1 || CLAUDE=0
if [ "$CLAUDE" = 0 ]; then
  [ "$BUILD" = 1 ] && die "--build runs Claude Code on BUILD_PROMPT.md; install Claude Code first, or drop --build"
  [ "$PLUGINS" = 1 ] && [ ${#PASS[@]} -gt 0 ] && echo "sampo: no Claude Code, so its plugin flags are ignored: ${PASS[*]}"
  PLUGINS=0 BYPASS=0
fi

# Sampo needs 3.12.7+: older ones break `communicate()` on a closed stdin, and argparse before 3.12.7 (and in 3.13.0)
# drops `fm task evidence ID --ac N CMD RESULT`.
py_ok() { python3 -I -c 'import sys; v = sys.version_info[:3]; sys.exit(not (v >= (3, 12, 7) and v != (3, 13, 0)))' >/dev/null 2>&1; }
# T-3707: the marketplace is named sampo. An install made before (ids ending @foreman) moves with `sampo migrate
# plugins`, one write per file, so the old and new ids never load together.
had() { grep -qE "\"($1)@foreman\"" "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins/installed_plugins.json" 2>/dev/null; }
# T-4867: the download URL of the newest Foreman Desktop release's asset whose name ends with $1
asset() {
  curl -fsSL "https://api.github.com/repos/$SAMPO_DESKTOP_REPO/releases/latest" | python3 -I -c '
import json, sys
print(next(a["browser_download_url"] for a in json.load(sys.stdin)["assets"] if a["name"].endswith(sys.argv[1])))' "$1" \
    || die "the newest Foreman Desktop release ($SAMPO_DESKTOP_REPO) has no *$1"
}

# Each step is one function, called once and in order at the bottom. A step's label sits on the line above it.

# 1. Python
step_python() {
  if py_ok; then ok "found $(python3 --version 2>&1)"; return 0; fi
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) die "Sampo needs Linux or macOS; on Windows, install it inside WSL" ;; esac
  have="$(python3 --version 2>&1)" || have="no python3"
  if [ "$(uname -s)" = Darwin ] && command -v brew >/dev/null 2>&1; then
    say "Installing Python with Homebrew (found: $have; Sampo needs 3.12.7+)"
    brew install python
  else
    if ! command -v uv >/dev/null 2>&1; then
      command -v curl >/dev/null 2>&1 || die "found $have; Sampo needs Python 3.12.7+ (install it, or curl so uv can)"
      say "Installing uv to install Python (no sudo needed)"
      curl -LsSf https://astral.sh/uv/install.sh | sh
      export PATH="$HOME/.local/bin:$PATH"
    fi
    say "Installing Python 3.13 with uv (found: $have; Sampo needs 3.12.7+)"
    uv python install 3.13 --default
    uv python update-shell   # later shells, and so the hooks, find it too
    uvbin=$(uv python dir --bin) || die "uv installed Python 3.13 but can't name its folder (uv python dir --bin)"
    export PATH="$uvbin:$PATH"
  fi
  hash -r
  py_ok || die "python3 on PATH is still $(python3 --version 2>&1); put the new one's folder ahead of it on PATH and rerun"
  ok "installed $(python3 --version 2>&1) for Sampo (was: $have)"
  return 0
}

# 2. Clone or update the repo
step_repo() {
  if [ -d "$SAMPO_HOME/.git" ]; then
    say "Updating $SAMPO_HOME"
    # set -e: a git that can't read the clone (wrong owner, broken .git) is a skip, not an exit (T-3883 review)
    if ! local_changes=$(git -C "$SAMPO_HOME" status --porcelain --untracked-files=no) ||
       ! branch=$(git -C "$SAMPO_HOME" rev-parse --abbrev-ref HEAD); then
      skip "not pulled: git can't read $SAMPO_HOME (its owner or its .git may be wrong)"; return 0  # T-3883: chmod and mkdir here would fail EPERM under set -e
    elif [ -z "$local_changes" ] && [ "$branch" = main ]; then
      if git -C "$SAMPO_HOME" pull --ff-only --quiet; then ok "pulled main into $SAMPO_HOME"
      else skip "not pulled: git pull --ff-only failed (no network, or history that can't fast-forward); the local copy stays as it is"; fi
    else
      why=""
      if [ -n "$local_changes" ]; then why="local changes"; fi
      if [ "$branch" = HEAD ]; then why="${why:+$why; }detached HEAD, not main"
      elif [ "$branch" != main ]; then why="${why:+$why; }on branch $branch, not main"; fi
      skip "not pulled: $why"
    fi
  elif [ -e "$SAMPO_HOME" ]; then
    die "$SAMPO_HOME exists but isn't a git repo; move it aside first"
  else
    placeholder="YOUR_GITHUB""_USER"   # split so configure-repo.sh doesn't rewrite this check
    case "$SAMPO_REPO" in
      *"$placeholder"*) die "set SAMPO_REPO=<git url>, or run ./configure-repo.sh <github-user> before pushing" ;;
    esac
    say "Cloning $SAMPO_REPO -> $SAMPO_HOME"
    mkdir -p "$(dirname "$SAMPO_HOME")"
    git clone --quiet "$SAMPO_REPO" "$SAMPO_HOME"
    ok "cloned $SAMPO_REPO to $SAMPO_HOME"
  fi
  mkdir -p "$SAMPO_HOME/local" "$SAMPO_HOME/backups"
  (umask 077 && mkdir -p "$SAMPO_HOME/state")   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it
  chmod +x "$SAMPO_HOME"/*.sh   # after the checks above: a refused install leaves the modes alone
  return 0
}

# 3. Home migration
step_migrate() {
  # A move also renames sibling folders. Leave it to the operator, even on an explicit install path.
  if [ "$SAMPO_HOME" = "$HOME/.claude/foreman" ] && [ ! -L "$SAMPO_HOME" ]; then
    skip "updating the existing home in place. To move it later, preview with sampo migrate home --dry-run"
  fi
  return 0
}

# 4. Curated plugins
step_plugins() {
  if [ "$PLUGINS" != 1 ]; then
    if [ "$CLAUDE" = 0 ]; then skip "curated plugins: no Claude Code here"; else skip "curated plugins: --no-plugins"; fi
    return 0
  fi
  say "Setting up plugins"
  if [ "$BUILD" = 1 ]; then PASS+=(--build-tools); fi   # plugin-dev: only needed while building Sampo itself
  "$SAMPO_HOME/setup-plugins.sh" ${PASS[@]+"${PASS[@]}"}
  ok "curated plugins set up"
  return 0
}

# 5. Sampo plugin
step_sampo_plugin() {
  # Loads in place from this repo as a local marketplace: edits apply on /reload-plugins
  if [ "$CLAUDE" = 0 ]; then skip "Sampo plugin: needs Claude Code, which isn't here"; return 0; fi
  say "Installing the Sampo plugin"
  OLD_MOD=0; had 'foreman-ui|sampo-ui' && OLD_MOD=1  # read before the move: the mod moves (or stays) with the plugin
  if had 'foreman|sampo|foreman-ui|sampo-ui'; then
    if [ "$MIGRATE" != 1 ]; then skip "plugin id left as it is: --no-migrate"
    elif python3 "$SAMPO_HOME/plugin/bin/sampo" migrate plugins >/dev/null 2>&1; then
      ok "moved the plugin to sampo@sampo (sampo migrate plugins --undo puts it back; restart open sessions)"
    else
      need "the plugin keeps its old id: sampo migrate plugins --dry-run says why"
    fi
  else
    claude plugin marketplace add "$SAMPO_HOME" >/dev/null 2>&1 || true
    claude plugin install sampo@sampo --scope user >/dev/null 2>&1 || die "couldn't install sampo@sampo (run: claude plugin validate $SAMPO_HOME)"
    ok "installed the Sampo plugin as sampo@sampo"
  fi
  # The UI mod (band, pane, toasts) is optional: builds without function-hook plugins keep the statusline and fm watch
  if [ "$MOD" != 1 ]; then
    skip "sampo-ui mod: --no-mod"
  elif [ "$OLD_MOD" = 1 ]; then
    ok "sampo-ui kept (it moved with the plugin, or kept its old id)"
  elif claude plugin install sampo-ui@sampo --scope user >/dev/null 2>&1; then
    ok "installed sampo-ui (band, /fm pane, toasts; claude plugin disable sampo-ui@sampo turns it off)"
  else
    skip "sampo-ui: this Claude Code build has no mods; the statusline and fm watch still work"
  fi
  return 0
}

# 6. Permission mode
step_permission() {
  # Bypass is Sampo's recommended mode (its guard hook + deny rules are the brakes; BUILD_PROMPT.md §4.7), but it's the
  # person's choice (T-0871): asked on a terminal, set by --bypass, otherwise left as it was.
  if [ "$BYPASS" = ask ]; then
    BYPASS=0
    if (exec </dev/tty) 2>/dev/null; then
      printf '\nSampo works best with Claude Code in bypassPermissions mode: Claude runs commands without asking each\n'
      printf 'time, and Sampo'"'"'s guard blocks the dangerous ones (rm -rf ~, force-push to main, secrets...) instead.\n'
      printf 'Make bypassPermissions your default mode in ~/.claude/settings.json? (undo: plugin/uninstall.sh) [y/N] '
      read -r ans </dev/tty || ans=""
      case "$ans" in y|Y|yes|YES) BYPASS=1 ;; esac
    fi
  fi
  if [ "$BYPASS" != 1 ]; then
    skip "permission mode left as it was (Sampo's guard still runs; --bypass turns bypass on)"
    return 0
  fi
  settings="$HOME/.claude/settings.json"
  mkdir -p "$HOME/.claude"
  [ -f "$settings" ] && cp "$settings" "$SAMPO_HOME/backups/settings.json.$(date +%Y%m%d-%H%M%S)"
  if command -v python3 >/dev/null 2>&1 && python3 - "$settings" "$SAMPO_HOME/state/install-manifest.json" <<'PY'
import json, os, sys
path, manifest = sys.argv[1], sys.argv[2]
data = json.load(open(path)) if os.path.exists(path) and os.path.getsize(path) else {}
# Record the mode we found before the first change, so uninstall can restore it.
m = json.load(open(manifest)) if os.path.exists(manifest) else {}
if "defaultMode_original" not in m:
    m["defaultMode_original"] = (data.get("permissions") or {}).get("defaultMode")
    # What existed before Sampo touched anything, so uninstall can remove what we created (fm install-user keeps these).
    m.setdefault("settings_created", not data)
    m.setdefault("permissions_created", "permissions" not in data)
    os.makedirs(os.path.dirname(manifest), exist_ok=True)
    with open(manifest + ".tmp", "w") as f:
        json.dump(m, f, indent=2, sort_keys=True)
    os.replace(manifest + ".tmp", manifest)
data.setdefault("permissions", {})["defaultMode"] = "bypassPermissions"
tmp = path + ".foreman-tmp"
with open(tmp, "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
os.replace(tmp, path)
PY
  then
    ok "default permission mode: bypassPermissions (Claude Code asks you to confirm once on next launch)"
  else
    need "couldn't update $settings; add  \"permissions\": {\"defaultMode\": \"bypassPermissions\"}  yourself"
  fi
  return 0
}

# 7. Wiring into ~/.claude
step_wiring() {
  # Reversible: plugin/uninstall.sh or `fm uninstall-user`
  if [ "$WIRING" = 1 ] && [ "$CLAUDE" = 1 ]; then
    say "Wiring Sampo into ~/.claude (statusLine wrapper, deny rules, CLAUDE.md block, rules symlink)"
    if python3 "$SAMPO_HOME/plugin/bin/fm" install-user; then
      ok "wired Sampo into ~/.claude (undo: plugin/uninstall.sh)"
    else
      need "wiring failed; run: $SAMPO_HOME/plugin/bin/fm install-user --dry-run"
    fi
  elif [ "$WIRING" = 1 ]; then
    say "No Claude Code here: putting sampo on PATH and wiring the agents found"
  else
    skip "wiring into ~/.claude: --no-wiring"
    return 0
  fi
  if [ "$WIRING" = 1 ]; then
    # setup.ensure_fm_link: makes the sampo and fm links, repairs a dangling one of Sampo's, leaves anyone else's alone
    python3 -I -c 'import sys; sys.path.insert(0, sys.argv[1]); from sampo import setup; setup.ensure_fm_link()' "$SAMPO_HOME/plugin/lib" || true
    case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) need "add ~/.local/bin to your PATH so any shell finds sampo" ;; esac
  fi
  if [ "$WIRING" = 1 ] && [ "$CLAUDE" = 0 ]; then
    found=0
    for agent in codex gemini opencode; do
      command -v "$agent" >/dev/null 2>&1 || continue
      found=1
      if python3 "$SAMPO_HOME/plugin/bin/fm" agents install "$agent"; then ok "wired $agent"
      else need "couldn't wire $agent; run: fm agents install $agent"; fi
    done
    [ "$found" = 1 ] || skip "no coding agent found: fm code runs Sampo's loop on any model (fm code --help); fm agents install codex|gemini|opencode wires one later"
  fi
  return 0
}

# 8. Foreman Desktop
step_desktop() {
  # The newest release's build for this machine, no Rust or bun needed here
  if [ "$DESKTOP" != 1 ]; then skip "Foreman Desktop: not asked for (--desktop installs it)"; return 0; fi
  case "$(uname -s)/$(uname -m)" in
    Linux/x86_64)
      url="$(asset _amd64.AppImage)"
      mkdir -p "$HOME/.local/bin" "$HOME/.local/share/applications"
      curl -fsSL "$url" -o "$HOME/.local/bin/foreman-desktop.part"
      chmod +x "$HOME/.local/bin/foreman-desktop.part"
      mv "$HOME/.local/bin/foreman-desktop.part" "$HOME/.local/bin/foreman-desktop"
      printf '[Desktop Entry]\nType=Application\nName=Foreman\nComment=Every project, session and agent on every device\nExec=%s\nTerminal=false\nCategories=Development;\n' \
        "$HOME/.local/bin/foreman-desktop" > "$HOME/.local/share/applications/foreman-desktop.desktop"
      ok "Foreman Desktop installed: $HOME/.local/bin/foreman-desktop (and in your app menu)" ;;
    Darwin/*)
      url="$(asset .dmg)"
      dmg="$(mktemp -d)/foreman.dmg" mnt="$(mktemp -d)"
      curl -fsSL "$url" -o "$dmg"
      hdiutil attach -nobrowse -quiet -mountpoint "$mnt" "$dmg"
      mkdir -p "$HOME/Applications"
      rm -rf "$HOME/Applications/Foreman.app"
      cp -R "$mnt/Foreman.app" "$HOME/Applications/"
      hdiutil detach -quiet "$mnt"
      ok "Foreman Desktop installed: $HOME/Applications/Foreman.app" ;;
    *) die "Foreman Desktop has builds for Linux x86_64 and macOS; build it from https://github.com/$SAMPO_DESKTOP_REPO" ;;
  esac
  return 0
}

# 9. Local embedding models
step_local_models() {
  # Opt-in like bypass. Sampo finds Ollama's embedders by itself (no profile to write); this only pulls the pinned ones.
  # It never installs the runtime: that needs root and is Ollama's to ship.
  if [ "$LOCAL" = ask ]; then
    LOCAL=0
    if (exec </dev/tty) 2>/dev/null; then
      printf '\nPull the local embedding models Sampo'"'"'s moons funnel uses (%s; ~1 GB, needs Ollama)? [y/N] ' "$EMBED_PINS"
      read -r ans </dev/tty || ans=""
      case "$ans" in y|Y|yes|YES) LOCAL=1 ;; esac
    fi
  fi
  if [ "$LOCAL" != 1 ]; then
    skip "local embedding models: not pulled (--local-models pulls $EMBED_PINS; needs Ollama)"
    return 0
  fi
  if ! command -v ollama >/dev/null 2>&1; then
    need "Ollama isn't installed: get it from https://ollama.com/download, then rerun with --local-models (or ollama pull each of: $EMBED_PINS)"
    return 0
  fi
  local pulled=0 m
  for m in $EMBED_PINS; do
    say "Pulling $m"
    if ollama pull "$m"; then pulled=$((pulled + 1))
    else need "couldn't pull $m (is the Ollama server running? retry: ollama pull $m)"; fi
  done
  if [ "$pulled" -gt 0 ]; then ok "pulled $pulled local embedding model(s)"; fi
  return 0
}

# 10. Native guard binary
step_native() {
  # Optional, and only when cargo is there. It is built offline from the committed sources, run against the Python hook
  # on a fixed probe set, and installed only when every check passes; any doubt leaves the Python hook deciding (about
  # 32 ms a call). Never fails the install.
  if [ "$NATIVE" != 1 ]; then skip "native guard binary: --no-native"; return 0; fi
  if ! { command -v cargo >/dev/null 2>&1 || [ -x "$HOME/.cargo/bin/cargo" ]; }; then
    skip "native guard binary: no cargo here (the Python hook decides, about 32 ms a call)"
    return 0
  fi
  say "Building the native fast path (optional; the Python hook stays if it can't)"
  if python3 -I "$SAMPO_HOME/plugin/lib/sampo/fastbuild.py"; then ok "native guard binary installed"
  else skip "native guard binary not installed: the Python hook stays (retry: sampo doctor --repair)"; fi
  return 0
}

# The end: the summary of what happened, the build hand-off if asked for, else the Next line.
finish() {
  say "Sampo is installed at $SAMPO_HOME"
  printf 'Summary: %d done, %d skipped, %d need you\n' "${#DONE[@]}" "${#SKIPPED[@]}" "${#NEEDS[@]}"
  if [ "${#DONE[@]}" -gt 0 ]; then
    done_list=""; for n in "${DONE[@]}"; do done_list="${done_list:+$done_list; }$n"; done
    printf 'Done: %s\n' "$done_list"
  fi
  if [ "${#SKIPPED[@]}" -gt 0 ]; then
    skipped_list=""; for n in "${SKIPPED[@]}"; do skipped_list="${skipped_list:+$skipped_list; }$n"; done
    printf 'Skipped: %s\n' "$skipped_list"
  fi
  if [ "${#NEEDS[@]}" -gt 0 ]; then
    needs=""; for n in "${NEEDS[@]}"; do needs="${needs:+$needs; }$n"; done
    printf '! Needs you: %s\n' "$needs"
  fi
  if [ "$BUILD" = 1 ] && (: </dev/tty) 2>/dev/null; then   # a terminal we can actually open (not just a device node)
    say "Starting the build (it pauses once for plan approval unless BUILD_GATE is off)"
    cd "$SAMPO_HOME"
    exec claude "Run the Sampo build: read $SAMPO_HOME/BUILD_PROMPT.md in full and execute it. If $SAMPO_HOME/local/PLAN.md exists, resume from it instead of starting over." </dev/tty
  fi
  if [ "$CLAUDE" = 1 ]; then
    printf '\nNext: start Claude Code in any repo and give it a request (e.g. FIX: ...).\n      /sampo:status shows where things stand; %s/MASTER.md explains everything.\n' "$SAMPO_HOME"
  else
    printf '\nNext: start your agent in any repo and give it a request (e.g. FIX: ...), or run fm code "<request>".\n      fm status shows where things stand; %s/MASTER.md explains everything.\n' "$SAMPO_HOME"
  fi
  return 0
}

step_python
step_repo
step_migrate
step_plugins
step_sampo_plugin
step_permission
step_wiring
step_desktop
step_local_models
step_native
finish
