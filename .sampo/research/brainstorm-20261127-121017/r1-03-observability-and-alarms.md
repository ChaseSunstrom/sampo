# Brainstorm — lens: observability and alarms

- **Alarm when a lane outlives its stage's measured p90**: FEATURE, value 5, effort M, risk low, category: stuck-lane alarms
  Why: builder-done to trunk has a median of 39.97 h and a p90 of 136 h, and 16 lanes sat parked past 2 h. The only signal was the lead reading logs. The thresholds (RECOVERIES_MAX = 2, EXCEPTION_TRIES = 3, 45 min cooldown) are hand-picked, so alarms should derive from each stage's measured p90.
  Done when: a fixture lane parked past its stage p90 raises exactly one alert within one watchdog tick, and a lane inside p90 raises none.

- **Group refusals by signature and alarm on the repeat**: FEATURE, value 5, effort S, risk low, category: refusal clustering
  Why: "[lane pilot: not started]" held 27 lanes for one cause (T-7414). One signature across many lanes is one incident, not many silent holds.
  Done when: 27 lanes refused for the same reason produce one incident with a count and the first lane's evidence line.

- **Cap alarm fatigue: one page per signature per 30 min, then a digest**: FEATURE, value 4, effort S, risk low, category: alert hygiene
  Why: per-lane, per-tick alerts would bury the lead, who already reads 100+ waiting items by hand.
  Done when: a burst of 200 events yields at most two pages plus one digest line with the total.

- **Show a latency waterfall for every landed task**: FEATURE, value 4, effort M, risk low, category: stage attribution
  Why: "why is landing slow" took a full investigation. Each lane's transitions already exist as state and log lines, but nothing sums time per stage.
  Done when: `sampo why T-N` prints each stage with start, duration and wait cause, and the stages sum to builder-done-to-trunk within one second.

- **Count lead turns per landed lane and alarm on a climb**: FEATURE, value 5, effort S, risk low, category: lead cost
  Why: fewer lead turns is the main lever on weekly usage, yet no metric tracks it. The problem was found by hand.
  Done when: the board shows turns per landed lane over 7 days, and a 30% rise over the prior week raises one alert.

- **Forecast weekly exhaustion and alarm once when the projection crosses reset**: FEATURE, value 4, effort M, risk medium, category: usage forecast
  Why: weekly usage is on pace to run out about 28 h early, and nothing warns until someone computes it. Only weekly, token and USD limits apply; no 5-hour window.
  Done when: a recorded usage series projects exhaustion, fires once when the projection passes the reset time, and stays silent when it doesn't.

- **Capture every stuck-state log line as a deduped discovered task**: FEATURE, value 5, effort M, risk low, category: self-capture
  Why: causes A to F were all found by reading run-foreman, land.log and pilot.log hours later. Those lines already name the state.
  Done when: replaying the pack's logs yields one discovered task per distinct cause with its evidence line, and a rerun adds none.

- **Alarm on a landing flatline while lanes wait**: FEATURE, value 3, effort S, risk low, category: runner health
  Why: the runner built fine while the backlog grew, so "healthy" was judged by build throughput. Landings per hour is the rhythm that matters.
  Done when: zero landings over a window while lanes wait fires one alert, and a clean drain fires none.

- **Record when each alarm rule last fired and re-test it on an incident**: CLEAN, value 3, effort S, risk low, category: alarm audit
  Why: no record shows which alarms ever fired, so an alarm that stayed silent during a known incident is unverified.
  Done when: `sampo alarms` lists each rule with its last-fired time, and replaying a known incident fixture re-fires the expected rule.

- **Write an incident capsule on every stall**: FEATURE, value 4, effort M, risk low, category: incident capture
  Why: lanes, locks, tips and pilot verdicts are spread over files that keep changing while you look.
  Done when: one command writes a hashed snapshot, and replaying it reproduces the same classification.

- **Wild: a pulse that stops when the runner stops**: FEATURE, value 2, effort S, risk low, category: ambient alarm
  Why: wild. Assumption: the user watches a terminal while working, so a stall should be heard or seen in the corner of the eye without opening the board.
  Done when: killing the runner silences the pulse within 10 s, and it resumes after restart.

- **Wild: animate a stall as a one-minute film of the lanes**: FEATURE, value 3, effort M, risk low, category: replay
  Why: wild. A stall is easier to understand when it is watched; the event log already has every transition.
  Done when: a 24 h fixture renders a file in which each lane's state change is one frame.

- **Wild: let a stuck lane explain itself in its own alarm**: FEATURE, value 3, effort M, risk medium, category: lane self-report
  Why: wild. When a lane alarms, its builder gets one short cheap local-model prompt for a one-line status, which is attached to the alarm.
  Done when: an alarm for a fixture lane carries the reply, and a lane that doesn't answer gets a timeout note instead.

Next question: Which alarms fired in the last 30 days and were acted on, and which fired into logs nobody read?
Next question: What does one landed lane cost the lead in dollars today, against the one-tenth baseline, and which stage drives most of it?
