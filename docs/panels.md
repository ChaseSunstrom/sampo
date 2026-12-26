# Panel kit

A panel is a picture of one mechanism. The same JSON supplies an SVG renderer for the web and a terminal renderer for cells. Try a small drawing before checking the whole kit.

```sh
sampo panels live --json > /tmp/board.json
sampo panels render /tmp/board.json --term --width 80
sampo panels qa /tmp/board.json
sampo measure kit-gaps --max 0
```

## Model and empty state

A spec holds an ordered `panels` array and optionally a name, title and style (`board`, `paper` or `blueprint`). Each panel has a registered `kind`, a `title` and that kind’s `data`. A panel can add a stat, foot, accent index, chip number (`n`), width (`w`) and height (`h`). A `project` slug on an object records provenance. The renderer leaves it out of the picture. Omit data and supply `empty` to show the reason in the content box.

```json
{"panels":[{"kind":"tiles","title":"Tests","data":{"tiles":[{"label":"parser","state":"ok"}]}},
           {"kind":"cluster","title":"Lanes","empty":"Waiting for builder lanes"}]}
```

## Commands

- `sampo panels kinds` lists the registered drawings.
- `sampo panels sample` prints an example for every kind.
- `sampo panels plan [ROOT]` reads repository parts and prepares a spec. Use `--out FILE` to save it.
- `sampo panels live` reads the Board for this project. Use `--json` for the spec. An uninitialized checkout shows waiting panels. The explicit `live queue,lanes,cost` form selects the machine report. That form, `--stats` and a `.json` output file use the older sources. The stats feed follows their order.
- `sampo panels render SPEC.json` writes paired dark and light SVG files. Both render and live support `--out DIR`, `--html --out PAGE.html`, `--term` and `--cells --frames 2 --width 160`. HTML can poll a `--feed URL` for stats. SVG and HTML exports check the drawing and private text before writing.
- `sampo panels sheet SPEC.json --out STEM` combines the panels into one sheet per scheme.
- `sampo panels qa [SPEC.json|--live]` checks the file, current Board, or the registered samples if neither is given.
- `sampo panels pin` compares registered samples to their drawing digests.

## Renderers and motion subset

SVG files contain the moving elements. The terminal renderer samples the SVG, draws shapes with half blocks and braille, and sets text in real cells. Cell JSON includes the width, panels per row (`per`), panel width (`pane`) and frames. Each frame lists panels, each panel lists rows, and each row lists runs of text, foreground and background. The default is one frame at 80 columns.

The supported SMIL subset uses indefinite repetition. `animate` changes numeric geometry, opacity, stroke width or dash offset, or font size. `animateMotion` follows one path with M L H V C Q Z, absolute or relative. `animateTransform` rotates, translates or scales by replacement or addition. Key times, linear or discrete interpolation and phase shifts set timing. Unsupported motion fails by name.

## Feed map

`panelfeed.spec` reads the snapshot without collecting new facts. Except for top-level `models`, fields below belong to `board`. Counts in a foot explain extra rows. Missing parts retain their positions.

| Part | Kind | Fields |
|---|---|---|
| lanes | cluster | lanes, tasks and leased file counts |
| train | funnel | train.landed and landed_24h |
| cpu | load | cpu.minutes, kinds, cores and goal_pct |
| loop | brief | loop.words, criteria, steps, choice and stage |
| library | globe | library.hourly and calling |
| models | arch | models, names and locations |
| sampo | terminal | commands and outcomes |
| state | filetree | state.tree and doc |
| tests | tiles | tests.modules and states |
| bigs | lanes | bigs, done and total |
| asks | river | asks.rows and stages |
| sessions | arch | sessions.rows and tasks |
| ship | lanes | ship.sha and ci jobs or runs |
| usage | tanks | usage.windows and spend against cap |
| guard | gate | guard counts and recent rules |

## Gate, measure and pins

The design gate checks minimum, default and doubled dimensions with each style, dark and light, at phases 0, 0.25, 0.5 and 0.75. SVG checks use the kit’s monospace advance, text boxes and rectangular backgrounds. They flag labels outside the panel, overlaps, cut words without ellipses, empty content and text contrast below 4.5 to 1. Cells at 80 and 160 columns flag blank panels, excess row width and cut words. Prefix comparisons can detect a shortened label when the source word survives in the spec or SVG. They cannot identify every omitted word. Faults include the rendering coordinates. The summary counts all faults and lists up to 100.

In an initialized project, the `panel_qa` ledger event records counts. `sampo measure kit-gaps --max 0` requires a clean latest run in the measurement window. Missing evidence fails the bound.

The `panel_pins.json` fixture records SVG and terminal digests for every registered kind, size and scheme. Each digest covers the three styles. Review a drawing change and its QA results, then increment `panelkit.KIT_VERSION` and run `sampo panels pin` at the root of the Sampo source checkout. Include the refreshed fixture with the drawing change.

## Kinds

| Kind | Drawing | Moves |
|---|---|---|
| cluster | a graph of clusters: dot clouds with a label pill each, faint links between them | each cluster's dot cloud drifts a few pixels and back |
| funnel | sources flow in ribbons through a gate into one output | packets ride each ribbon into the gate |
| transform | a page becomes a clean output: a wireframe, chevrons, a document card | the chevrons pulse in turn from the page toward the output |
| globe | a dotted globe over a histogram skyline | the meridians turn and the dots turn with them |
| lanes | pipeline lanes: rails with stations, a cart on each lane at its stage | a cart on each lane rolls toward the next station and back |
| filetree | a file tree with one file opened as a document card, joined by a connector | a packet runs from the focused file to the document card |
| terminal | a terminal running a command above a status table with state pills | still |
| tanks | tanks filled to a level, joined by a manifold of pipes and valves | each tank's surface rises and falls a little |
| orbit | a hub with its nodes on two orbits, joined by spokes | a satellite circles each of the two orbits |
| coremap | a chip die: a core, module blocks and the traces that wire them, pins along the edge | still |
| river | a timeline river: three streams carrying buoys, labelled by events in order | a buoy floats down each stream |
| gate | one stream hits a gate and splits: allowed items continue, refused ones are stopped | packets ride the stream into the gate and out along the allowed paths |
| arch | architecture boxes in ranks with packets flowing along the edges between them | packets ride every edge between the boxes |
| constellation | a codebase as a night sky: modules are stars sized by weight and coloured by heat, imports are the lines between them with traffic riding them | stars twinkle and traffic rides the import lines |
| sequence | swimlanes: actors on lifelines, each message a timed arrow between them, replayed in order over a timeline of when each one ran | each message arrow is replayed in order along the timeline |
| statemachine | a state machine: states on a ring, transitions as arrows weighted and counted by how often they fire, the current state lit | tokens ride the transitions and the current state pulses |
| conveyor | an assembly line: queued jobs ride a moving belt into machines that work them, a progress bar on each, finished crates dropping into a done bin | jobs ride the belt into the machines, progress bars fill and crates drop |
| network | a network topology: devices drawn as what they are (cloud, router, switch, servers, databases, clients), each link marked with its latency and packets crossing it, a lossy one dashed and dropping some | packets cross the links and a lossy link drops some |
| chord | a chord diagram: groups as arcs round a ring sized by their traffic, ribbons between them as wide as each flow, particles riding the ribbons | particles ride the ribbons between the groups |
| layers | a protocol stack: layers as slabs, a request carried down through each one and the response back up, the packet growing a header at every layer and shedding them on the way up | a packet is carried down through each layer and back up |
| circuit | a circuit board: each stage a chip in its state (lit, blinking busy, warning, failed, idle), traces carrying current from the input pad through the chips to the output, dark after a failure | current runs along the traces and a busy chip blinks |
| metro | a git history as a metro map: each branch a coloured line off the trunk with its commits as stations, forks and merges as interchanges, tags as flags, trains running every line and the open heads pulsing | trains run every line and the open heads pulse |
| flame | a trace waterfall: each span a bar on a shared clock, nested under its parent and coloured by service, a flame strip of the whole call on top, a playhead replaying it and a failed span marked | a playhead replays the whole call across the spans |
| treemap | a treemap: each file a tile its area by size, grouped by folder, coloured by how often it changes, the changing ones flashing and the hottest breathing | the changing tiles flash and the hottest breathe |
| rain | log rain: each source a column its events fall down as streaks coloured by level, errors splashing where they land, a level bar and counts under each and the latest lines on a ticker | events fall down each column as streaks and errors splash where they land |
| radar | health checks on a radar: each a blip set out by its latency on log rings in its group's sector, lit as the beam sweeps past, a failure pinging, the readings listed beside the scope | the beam sweeps round, lighting each blip as it passes, and a failure pings |
| hourglass | budgets as hourglasses: what is left as sand up top, what is used piled below in strata by part, the stream falling between, with the percent left and the numbers beside | sand falls between the halves |
| dtree | a decision tree: questions as boxes left to right, each branch as wide as the cases that took it, outcomes with their confidence at the leaves and cases flowing down the paths in proportion | cases flow down the paths in proportion |
| bloom | a circle pack: each group a circle of circles, every item's area by its size, the whole breathing in a slow wave out from each group's middle | the circles breathe in a slow wave out from each group's middle |
| tiles | a tile per item coloured by its state (ok, busy, warn, fail, idle), the tiles sized to fill the panel, with a count of each state above | a busy tile pulses |
| brief | the words asked flowing into a brief card: the criteria met or not, the steps with the current one lit, the choice's confidence as a ring and the stage track | a dashed stem runs from the words asked into the card |
| waterfall | a bridge chart: a start total, each step a bar floating from the level before it (rises in one accent, falls in the other), connectors between the bars and a closing total | still |
| heatmap | a heatmap: rows by columns, each cell shaded from the panel to the accent by its value on 0 to 100, the row and column labels at its edges | still |
| load | work by kind over 30 minutes as stacked bars against a dashed goal line, the cores busy now | the goal line and the cores busy now pulse |

## Terminal and desktop view data

`sampo ui --json --kit 60` requests the 15 live feed panels at 60 columns per panel.
Use a width from 20 to 120. Add `--kit-svg` to include each dark SVG under `kit.svg`.
The first poll may return an empty panel list while the next detached Board refresh
prepares the requested width. On subsequent polls, pass `--kit-have DIGEST` with the
last `kit.digest`. An unchanged response contains the panel index and omits both
`frames` and `svg`.

For each panel key, `kit.frames` holds three phases of the loop. Use the first for
reduced motion. Decode each base64 frame into rows of `kit.cols` cells. Each cell is
three unsigned little-endian 32-bit words giving the character code, foreground and
background. A wide character uses a placeholder and a space to preserve alignment.

The existing Board refresh keeps only the latest requested width in the project's
private cache. A request expires after two minutes. `FOREMAN_NO_BACKGROUND=1`
prevents new rendering. Sensitive projects receive no kit payload. The refresh
uses the project's ledger for models and its local shipped tip for Ship and CI.
It never requests a model or forge service to fill a panel.
