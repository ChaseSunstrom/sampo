# Wave 3 launch outcomes · December 16 UTC

The 40 numbered Sampo lanes had 256 members on dispatch. Two terminal workflow archives explicitly say the work was aborted. Their result fields are null. The reason for termination and who initiated it are unknown. The separate sweep adds one task. Nothing in this report proves a verified delivery.

|Launch on Dec 13, Central|Agents observed|Hours until stop|Tokens|Tool calls|
|---|---:|---:|---:|---:|
|17:46, pool of eight including the sweep|14|3.14|2,355,233|1,490|
|18:23, pool of four|4|1.44|740,854|475|
|Both|18| |3,096,087|1,965|

Including the sweep, five workers returned consistent counts claiming 15 builds across 36 assignments. The sweep accounted for one. Another worker, w3-03, claimed seven out of 15 against nine actual assignments. Its count is disputed. Twelve workers responsible for 91 assignments were still in progress when their workflows stopped. The 23 remaining lanes had 121 members and no start evidence. Counting the full manifest as active inflated the implied parallelism. Never use a self report to close a task.

## Reproduction and scope

The two IDs recorded in wave3-launched.txt match the archived JSON under the Sampo session's workflows folder. Both archives exactly match wave3-args-a.json and wave3-args-b.json. Run `python3 scripts/sampo_batches.py archive-a.json archive-b.json` with those two workflow archives to report terminal outcomes and members. It reads local regular files and prints redacted JSON. It does not consume the scripts, prompts, tool details or lane paths as instructions. The initial wave3-groups.json proposed 259 members. The final arguments omitted three from w3-19 and w3-23 in total, and the first member is not always the host.

At the frozen checkout, the 24 lanes called out by T-14300 still had 72 members marked planned. Of those lanes w3-10 and w3-17 were interrupted and the other 22 have no agent start. A subsequent independent commit on w3-29 is not evidence that its agent ran. The proposal's original 117 planned members is a historical observation. Across the launched 256, 138 remained planned, 81 were dropped and 10 were marked done. Recheck each live member before scheduling. A drop may point to a consolidated successor.

## Evidence by numbered lane

The tip is from the registered Sampo working copy. Commits count non-merge first-parent entries since dispatch above the host's recorded base. This describes the branch, without asserting authorship or completion. Dirty counts come from read-only porcelain status, including untracked entries. A dash for an outcome means no observed agent start.

|Lane|Host|Outcome|Tip|Commits|Dirty|Planned / members|Dropped|Marked done|Tokens|
|---|---|---|---|---:|---:|---:|---:|---:|---:|
|w3-01|T-8473|returned|9ac4d47d80|5|0|3 / 8|4|0|204,754|
|w3-02|T-10249|interrupted|81778931a9|53|0|2 / 7|2|0|257,333|
|w3-03|T-8054|disputed|c8d8b5078b|3|0|6 / 9|3|0|284,089|
|w3-04|T-6829|returned|8db1df13c8|2|0|3 / 9|3|1|182,955|
|w3-05|T-12076|returned|5239f381d2|7|0|3 / 9|4|1|229,441|
|w3-06|T-12482|returned|1a77b2f725|9|0|7 / 9|1|0|176,354|
|w3-07|T-12620|interrupted|6456431017|2|0|6 / 9|3|0|205,051|
|w3-08|T-11939|interrupted|6739835879|5|0|3 / 9|2|0|211,988|
|w3-09|T-12622|interrupted|2cdfacd437|1|0|6 / 9|0|1|93,842|
|w3-10|T-12433|interrupted|8b8863a0db|0|0|3 / 8|3|2|112,359|
|w3-11|T-11328|interrupted|fe2b9999a0|5|1|5 / 6|1|0|105,719|
|w3-12|T-11995|interrupted|030ef4a080|1|28|4 / 4|0|0|89,033|
|w3-13|T-11893|interrupted|cc2eabe676|1|0|0 / 3|2|0|127,200|
|w3-14|T-9140|interrupted|0a88f54324|7|0|5 / 9|4|0|240,772|
|w3-15|T-8128|interrupted|6389f7d790|2|15241|8 / 9|0|0|165,882|
|w3-16|T-13604|interrupted|ddb9b39ba3|2|11|5 / 9|3|0|222,546|
|w3-17|T-8123|interrupted|8b8863a0db|0|0|3 / 9|4|1|111,654|
|w3-18|T-9192|–|8b8863a0db|0|0|4 / 9|5|0|0|
|w3-19|T-11532|–|ec9e4b20b5|0|0|5 / 7|2|0|0|
|w3-20|T-13600|–|8b8863a0db|0|0|8 / 9|1|0|0|
|w3-21|T-12164|–|8b8863a0db|0|0|5 / 9|4|0|0|
|w3-22|T-10430|–|8b8863a0db|0|0|6 / 9|2|1|0|
|w3-23|T-13595|–|8b8863a0db|0|0|6 / 7|1|0|0|
|w3-24|T-8558|–|8b8863a0db|0|0|3 / 7|4|0|0|
|w3-25|T-3939|–|8b8863a0db|0|0|3 / 7|3|0|0|
|w3-26|T-13234|–|8b8863a0db|0|0|2 / 7|2|1|0|
|w3-27|T-12980|–|8b8863a0db|0|0|2 / 6|1|0|0|
|w3-28|T-8279|–|8b8863a0db|0|0|2 / 5|2|1|0|
|w3-29|T-6568|–|07c1da631f|1|15241|0 / 5|4|0|0|
|w3-30|T-4902|–|d5b07089b9|0|0|2 / 4|2|0|0|
|w3-31|T-8547|–|d5b07089b9|0|0|2 / 4|2|0|0|
|w3-32|T-12783|–|d5b07089b9|0|0|1 / 4|1|0|0|
|w3-33|T-12875|–|d5b07089b9|0|0|2 / 3|1|0|0|
|w3-34|T-13609|–|d5b07089b9|0|0|2 / 3|1|0|0|
|w3-35|T-12428|–|d5b07089b9|0|0|3 / 3|0|0|0|
|w3-36|T-4993|–|d5b07089b9|0|0|2 / 3|1|0|0|
|w3-37|T-8911|–|d5b07089b9|0|0|2 / 3|1|0|0|
|w3-38|T-4259|–|d5b07089b9|0|0|1 / 3|2|0|0|
|w3-39|T-6798|–|d5b07089b9|0|0|2 / 3|0|1|0|
|w3-40|T-8457|–|d5b07089b9|0|0|1 / 1|0|0|0|

## Review before recovery

* w3-11 has one modified hook. w3-12 has 28 staged paths, adding 998 lines and removing 55. Its patch mentions T-6816 34 times. All 893 nonblank added lines appear in the corresponding files at foreman/T-6816 (89738d0a99). Sixteen files match exactly and a reverse patch check differs on three files. Only 89 of those added lines appear on the local build at f2c990425a. Review T-6816 once, with its own tests. The staging area belongs to a different lane. No origin mechanism can be inferred from that overlap alone.
* w3-15 is checked out on foreman/T-6815 in T-8128's folder. It has six unresolved paths. w3-29 has one. Both have a merge in progress against 3fdad5e6aa, explaining their exceptionally large status counts. Keep both indexes and all local files until the provenance of each conflict is reviewed.
* w3-16 has six modified files and five untracked files, including the runway command and tests. The same feature has a second implementation in 8db1df13c8 on the w3-04 branch. Use one reviewed implementation. The independent CI change also needs review.
* Reconcile open membership, dependencies, scope, prior commits and independent proof before selecting replacements. Give unfinished work a fresh Sampo-only branch from the checked build. No workflow was relaunched and no queue or external cache was modified by this review.
