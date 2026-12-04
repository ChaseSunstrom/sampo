**1. Answer**
Your mechanism is confirmed for the metadata hash (the unit identity), but I found no evidence on the mtime part. Cargo hashes path packages with the workspace prefix removed, so the same crate name, version and relative location gives the same hash in every worktree. The two worktrees therefore share one unit and one fingerprint slot. It is an open cargo bug (#12516, S-needs-design), and the cargo team says it is unlikely to change the relative paths. The safe design is per-worktree target dirs with a shared compile cache. If the toolchain is too old for that, use per-worktree dirs with no sharing.

**2. Findings**
- **Hash ignores the worktree.** Cargo issue #12516 (opened Aug 2023, still open, activity to Nov 14 2026). A maintainer says the hash code does "For paths, remove the workspace prefix so the same source will give the same hash in different locations." Reports on cargo 1.99.0 and 1.99.1 show the second build "returns success without compiling the changed second source" (https://github.com/rust-lang/cargo/issues/12516, primary, high).
- **Team stance.** epage (Aug 2026) is "unlikely to change the relative paths because of the benefits." He also said that with checksums "each worktree would be overwriting the cache entries for local packages" (same URL, high).
- **The mtime sequence is not confirmed from a source.** I could not read the fingerprint docs (the fetch returned 404). From my own knowledge, not read: cargo compares the dep-info file's mtime against the mtimes of the source files. A plausible collision is A builds, then B's older-mtime files look fresh and are skipped. That is inferred (low confidence). The #12516 reports show a collision even when the other side's files differ, so content is evidently not checked.
- **(a) `-Z checksum-freshness`** is unstable. It is `build.fingerprint = "content"` under `[unstable]`, tracking issue #14136, with no stabilization version (https://doc.rust-lang.org/nightly/cargo/reference/unstable.html, primary, high). It does not fix the collision. The two worktrees still share one slot, and epage says each would overwrite the other's entries. It would only turn silent staleness into thrashing.
- **(b) `build.build-dir`** is documented in the stable config reference: "The directory where intermediate build artifacts will be stored." Its default is `build.target-dir`, and `{workspace-path-hash}` is a template variable (https://doc.rust-lang.org/cargo/reference/config.html, primary). The page gives no version, so I think it is stable in recent cargo, but check `cargo --version` (low-medium). It does not help if shared, because the intermediate artifacts are where the collision happens. Used per worktree (`{workspace-path-hash}`), it separates the intermediates and lets final outputs be shared.
- **(c) sccache or `CARGO_BUILD_RUSTC_WRAPPER`** is documented (config page, primary). `build.rustc-wrapper` is an official knob, so per-worktree target dirs plus a wrapper is supported. I did not verify that sccache caches path crates across different absolute paths. Its key includes the working directory and paths, so I expect poor hits for workspace crates but good hits for registry crates (inferred, low). That is the right split.
- **(d) Per-worktree hashing of members.** `[profile.*.package.<name>] rustflags` (`profile-rustflags`) is unstable, tracking issue #10271 (unstable.html, primary, high). I did not research `-C metadata` or `CARGO_ENCODED_RUSTFLAGS`. Changing global rustflags rehashes registry crates too, so it loses the sharing.
- **(e) Touching sources** is racy. It only works if every switch is serialized, and it forces rebuilds on every switch. I did not verify it.
- **(f) Hardlink or reflink seeding.** Not researched. A reflink copy (`cp --reflink`) is safe. `cp -al` is risky if rustc or cargo writes in place, because the write would reach both trees (unverified).
- **(g)** I found no official cargo-team recommendation for worktrees. The dcreager "Shared target directory" notes and the #5931 thread are related but unread.

**3. Recommendation**
Give each worktree its own target dir. For disk, share only third-party compilation through sccache (`CARGO_BUILD_RUSTC_WRAPPER`), and optionally seed new target dirs by reflink copy where the filesystem supports it. This is correct by construction, because no unit slot is ever shared. It keeps the saving on registry crates but not on workspace crates. Fallback for an old toolchain: fully separate target dirs with no sharing, and drop the shared `CARGO_TARGET_DIR`.

**4. Risks / surprises**
- The collision persists on cargo 1.99.x, so a newer cargo is not a fix.

**5. Not checked**
- The fingerprint source and docs (404 on the page I tried).
- The sccache path-keying docs.
- The `-C metadata` and `CARGO_ENCODED_RUSTFLAGS` options.
- Whether `build-dir` is stable, and since which version.
- Whether rustc writes by rename or in place.
- The cargo issues #5931 and #17312.

**Noticed:** none

Sources:
- https://github.com/rust-lang/cargo/issues/12516
- https://doc.rust-lang.org/nightly/cargo/reference/unstable.html
- https://doc.rust-lang.org/cargo/reference/config.html
