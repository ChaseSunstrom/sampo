---
id: T-6197
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-1231, T-3138, T-3149, T-3150, T-3177, T-3197, T-3202, T-3525, T-3556, T-3604, T-3606, T-3622, T-3624, T-3631, T-3632, T-3643, T-3646, T-3706, T-3781, T-3900, T-3903, T-3913, T-3915, T-3924, T-3939, T-3966, T-3975, T-3979, T-4002, T-4180, T-4248, T-4251, T-4259, T-4287, T-4298, T-4343, T-4460, T-4463, T-4483, T-4534, T-4537, T-4555, T-4791, T-4878, T-4882, T-4900, T-4901, T-5093, T-5094, T-5098, T-5099, T-5100, T-5101, T-5111, T-5118, T-5119, T-5183, T-5301, T-5365, T-5431, T-5432, T-5433, T-5435, T-5438, T-5441, T-5451, T-5456, T-5458, T-5463, T-5480, T-5485, T-5486, T-5508, T-5546, T-5554, T-5570, T-5585, T-5593, T-5596, T-5606, T-5645, T-5671, T-5679, T-5686, T-5694, T-5695, T-5696, T-5697, T-5703, T-5704, T-5715, T-5716, T-5732, T-5742, T-5743, T-5744, T-5751, T-5754, T-5755, T-5756, T-5758, T-5761, T-5767, T-5768, T-5780, T-5789, T-5799, T-5825, T-5826, T-5859, T-5869, T-5881, T-5925, T-5934, T-5937, T-5947, T-5948, T-5949, T-5952, T-5960, T-5962, T-5965, T-5967, T-5971, T-5977, T-6021, T-6040, T-6045, T-6069, T-6085, T-6096, T-6098, T-6120, T-6185, T-6192, T-6196, T-6168, T-6200, T-6201]
source: discovered
created: 2026-11-23T05:46:40Z
updated: 2026-12-03T12:49:25Z
asked: derived
---
# Generality: every Sampo feature works for any project, repo and language, not just this repo: the lane, pilot, train, ship and verify chain, gates and caches through per-language adapters, proven end to end on fixture repos
## Raw request
> Generality: every Sampo feature works for any project, repo and language, not just this repo: the lane, pilot, train, ship and verify chain, gates and caches through per-language adapters, proven end to end on fixture repos
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a fixture matrix (Python, Rust, JS/TS, Go repos with no Sampo-specific files) runs brief, build stub, pilot review, accept, train, merge, close and ship-check end to end in each, with no foreman path, run.py or Python-only assumption on the path — verify with `python3 plugin/tests/run.py test_generality -k FixtureMatrix`
- [ ] an audit lists every repo- or language-specific assumption in the lane chain (dependents map, bytecode and build caches, merge drivers, test runner, known-red records, criteria test names) with its adapter or a named gap — verify with `python3 plugin/tests/run.py test_generality -k AssumptionAudit`
- [ ] every builder brief and pilot review asks whether the change assumes this repo or one language, so new debt stops now — verify with `python3 plugin/tests/run.py test_lanes -k BriefAsksGeneral`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] brief and review line first (stop new debt)  <- CURRENT
2. [ ] audit of the lane chain's assumptions, model-read not grep-labelled
3. [ ] adapters: test runner, dependency map, caches, merge drivers per language
4. [ ] fixture matrix end to end
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T05:46:40Z created
- 2026-11-23T05:56:25Z set depends_on=['T-1231', 'T-3138', 'T-3149', 'T-3150', 'T-3177', 'T-3197', 'T-3202', 'T-3525', 'T-3556', 'T-3604', 'T-3606', 'T-3622', 'T-3624', 'T-3631', 'T-3632', 'T-3643', 'T-3646', 'T-3706', 'T-3781', 'T-3900', 'T-3903', 'T-3913', 'T-3915', 'T-3924', 'T-3939', 'T-3966', 'T-3975', 'T-3979', 'T-4002', 'T-4180', 'T-4248', 'T-4251', 'T-4259', 'T-4287', 'T-4298', 'T-4343', 'T-4460', 'T-4463', 'T-4483', 'T-4534', 'T-4537', 'T-4555', 'T-4791', 'T-4878', 'T-4882', 'T-4900', 'T-4901', 'T-5093', 'T-5094', 'T-5098', 'T-5099', 'T-5100', 'T-5101', 'T-5111', 'T-5118', 'T-5119', 'T-5183', 'T-5301', 'T-5365', 'T-5431', 'T-5432', 'T-5433', 'T-5435', 'T-5438', 'T-5441', 'T-5451', 'T-5456', 'T-5458', 'T-5463', 'T-5480', 'T-5485', 'T-5486', 'T-5508', 'T-5546', 'T-5554', 'T-5570', 'T-5585', 'T-5593', 'T-5596', 'T-5606', 'T-5645', 'T-5671', 'T-5679', 'T-5686', 'T-5694', 'T-5695', 'T-5696', 'T-5697', 'T-5703', 'T-5704', 'T-5715', 'T-5716', 'T-5732', 'T-5742', 'T-5743', 'T-5744', 'T-5751', 'T-5754', 'T-5755', 'T-5756', 'T-5758', 'T-5761', 'T-5767', 'T-5768', 'T-5780', 'T-5789', 'T-5799', 'T-5825', 'T-5826', 'T-5859', 'T-5869', 'T-5881', 'T-5925', 'T-5934', 'T-5937', 'T-5947', 'T-5948', 'T-5949', 'T-5952', 'T-5960', 'T-5962', 'T-5965', 'T-5967', 'T-5971', 'T-5977', 'T-6021', 'T-6040', 'T-6045', 'T-6069', 'T-6085', 'T-6096', 'T-6098', 'T-6120', 'T-6185', 'T-6192', 'T-6196', 'T-6168']
- 2026-11-23T05:56:25Z steer: the user, 2026-11-22: all cost and performance work is in place before this sweep, so the sweep runs on the cheap fast pipeline; depends on every open PERFORMANCE task and T-6168
- 2026-11-23T05:57:41Z set depends_on=['T-1231', 'T-3138', 'T-3149', 'T-3150', 'T-3177', 'T-3197', 'T-3202', 'T-3525', 'T-3556', 'T-3604', 'T-3606', 'T-3622', 'T-3624', 'T-3631', 'T-3632', 'T-3643', 'T-3646', 'T-3706', 'T-3781', 'T-3900', 'T-3903', 'T-3913', 'T-3915', 'T-3924', 'T-3939', 'T-3966', 'T-3975', 'T-3979', 'T-4002', 'T-4180', 'T-4248', 'T-4251', 'T-4259', 'T-4287', 'T-4298', 'T-4343', 'T-4460', 'T-4463', 'T-4483', 'T-4534', 'T-4537', 'T-4555', 'T-4791', 'T-4878', 'T-4882', 'T-4900', 'T-4901', 'T-5093', 'T-5094', 'T-5098', 'T-5099', 'T-5100', 'T-5101', 'T-5111', 'T-5118', 'T-5119', 'T-5183', 'T-5301', 'T-5365', 'T-5431', 'T-5432', 'T-5433', 'T-5435', 'T-5438', 'T-5441', 'T-5451', 'T-5456', 'T-5458', 'T-5463', 'T-5480', 'T-5485', 'T-5486', 'T-5508', 'T-5546', 'T-5554', 'T-5570', 'T-5585', 'T-5593', 'T-5596', 'T-5606', 'T-5645', 'T-5671', 'T-5679', 'T-5686', 'T-5694', 'T-5695', 'T-5696', 'T-5697', 'T-5703', 'T-5704', 'T-5715', 'T-5716', 'T-5732', 'T-5742', 'T-5743', 'T-5744', 'T-5751', 'T-5754', 'T-5755', 'T-5756', 'T-5758', 'T-5761', 'T-5767', 'T-5768', 'T-5780', 'T-5789', 'T-5799', 'T-5825', 'T-5826', 'T-5859', 'T-5869', 'T-5881', 'T-5925', 'T-5934', 'T-5937', 'T-5947', 'T-5948', 'T-5949', 'T-5952', 'T-5960', 'T-5962', 'T-5965', 'T-5967', 'T-5971', 'T-5977', 'T-6021', 'T-6040', 'T-6045', 'T-6069', 'T-6085', 'T-6096', 'T-6098', 'T-6120', 'T-6185', 'T-6192', 'T-6196', 'T-6168', 'T-6200']
- 2026-11-23T05:57:51Z set depends_on=['T-1231', 'T-3138', 'T-3149', 'T-3150', 'T-3177', 'T-3197', 'T-3202', 'T-3525', 'T-3556', 'T-3604', 'T-3606', 'T-3622', 'T-3624', 'T-3631', 'T-3632', 'T-3643', 'T-3646', 'T-3706', 'T-3781', 'T-3900', 'T-3903', 'T-3913', 'T-3915', 'T-3924', 'T-3939', 'T-3966', 'T-3975', 'T-3979', 'T-4002', 'T-4180', 'T-4248', 'T-4251', 'T-4259', 'T-4287', 'T-4298', 'T-4343', 'T-4460', 'T-4463', 'T-4483', 'T-4534', 'T-4537', 'T-4555', 'T-4791', 'T-4878', 'T-4882', 'T-4900', 'T-4901', 'T-5093', 'T-5094', 'T-5098', 'T-5099', 'T-5100', 'T-5101', 'T-5111', 'T-5118', 'T-5119', 'T-5183', 'T-5301', 'T-5365', 'T-5431', 'T-5432', 'T-5433', 'T-5435', 'T-5438', 'T-5441', 'T-5451', 'T-5456', 'T-5458', 'T-5463', 'T-5480', 'T-5485', 'T-5486', 'T-5508', 'T-5546', 'T-5554', 'T-5570', 'T-5585', 'T-5593', 'T-5596', 'T-5606', 'T-5645', 'T-5671', 'T-5679', 'T-5686', 'T-5694', 'T-5695', 'T-5696', 'T-5697', 'T-5703', 'T-5704', 'T-5715', 'T-5716', 'T-5732', 'T-5742', 'T-5743', 'T-5744', 'T-5751', 'T-5754', 'T-5755', 'T-5756', 'T-5758', 'T-5761', 'T-5767', 'T-5768', 'T-5780', 'T-5789', 'T-5799', 'T-5825', 'T-5826', 'T-5859', 'T-5869', 'T-5881', 'T-5925', 'T-5934', 'T-5937', 'T-5947', 'T-5948', 'T-5949', 'T-5952', 'T-5960', 'T-5962', 'T-5965', 'T-5967', 'T-5971', 'T-5977', 'T-6021', 'T-6040', 'T-6045', 'T-6069', 'T-6085', 'T-6096', 'T-6098', 'T-6120', 'T-6185', 'T-6192', 'T-6196', 'T-6168', 'T-6200', 'T-6201']
- 2026-11-25T16:02:47Z steer: T-6438 (repo automation profile at session start) is the mechanism for the adapters: a drafted, checked, self-repairing per-repo template instead of hand-coded adapters for every case.
- 2026-12-03T12:49:25Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
