# T-3007 hidden-state probe: inputs check (2026-11-28)

Step 1 done: 26,525 model calls exported from 1,061 exam runs (scripts and turns.jsonl in ~/.cache/claude-ops/T-3007/).
17,769 calls are labelled by the next check's outcome; 10,967 of those passed. Stated confidence is per run (0-5), not per turn.

Step 2 cannot run:
- No exact model inputs: the kept Smith journals (answers/smith/<scenario>.journal.jsonl) are absent. Only the events logs remain, with token counts, actions and check results, not the prompts, so hidden states cannot be taken on the same inputs the model saw.
- /models/hf is empty (no Qwen3.5 4B/9B or Gemma 4 12B weights).
- torch, transformers, numpy and scikit-learn are not installed.

To unblock: keep each exam turn's prompt messages (the journal), place the weights in /models/hf, and install torch and transformers.
