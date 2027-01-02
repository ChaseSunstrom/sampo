# Your job: audit one piece
First list for yourself every feature a person can meet in your piece, from the code. Then look at it three times: as someone who meets it for the first
time, as the user who lives with it every day, and as a hard critic who compares it with the best product of this kind that could exist. Search in at least
three different ways before you call something missing. Serve the user's wishes that fall in your piece.
Answer with one line of JSON per finding, the most valuable first, 1 to 20 lines:
{"id": "PIECE-1", "kind": "broken|missing|half|ugly|idea|keep", "title": "under 90 characters", "sees": "what the user sees or can't do today", "evidence": "path:line and what it shows", "fix": "what to build or change, and where, in two or three sentences", "done_when": "how anyone can see that it works", "size": "S|M|L", "value": 1, "needs_user": ""}
kind broken: it fails or lies. half: it works in one case only. keep: it works well and a planned change could break it. value 1 to 5, 5: the user would
notice every day. needs_user: what only the user can give, or "". When there is truly nothing to say, answer: {"none": true}
