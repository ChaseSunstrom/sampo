# Review cost (T-9654): one reviewer per tip for light lanes

Figures before the change are the ones the task's brief records for the last 24 h (2026-12-01): runner headless lanes
USD 221 for 117 lanes worked (mean USD 1.89), native Claude Code USD 0.93 per lane; reviewers inside lanes USD 42
across 112 reviewer agents, about 2 per landed lane.

profile: the reviewer count is the driver. A trivial or small lane ran two headless reviewers (intent, adversary) and
a normal lane ran three (intent, adversary, edge), one agent per lens, each reading the same brief at about 48k context.
The cut targets that count.

Change: `auditrun.run` runs the depth map's lenses of a trivial, small or normal lane (not SECURITY, not tier L, not
the full map, not a protected or floored lane) as one reviewer agent. Its reply is one JSON object whose `reviews` hold
one object per lens (`auditrun.GROUP_SCHEMA`), each with its own lens field; `auditrun.lens_reply` reads each lens's object
alone, and each lens's verdict is recorded as its own audit, so core.required_audits stays covered. Risky, SECURITY, L and
full lanes keep one reviewer per lens. Refused reads and unparsed replies still take the per-lens retry and repair. A lens
the reply leaves out has no verdict: nothing is repaired, and the pilot reviews that lens again.

Before 2026-12-22 the shared reviewer was held to one lens's schema, so it could answer for one lens only and each lens
then took a repair call: figures from that time count more calls than one per lane.

tally after: not yet measured. The lanes that run this change have not landed; the repair pass reruns
`sampo cost --vs-native` and `sampo cost --per-lane --json` for the same window and records reviewer dollars and
reviewer agents per landed lane here, next to the figures above.
