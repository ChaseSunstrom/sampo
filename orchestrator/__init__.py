"""orchestrator: measure, tune and route local LLM engines without lowering quality (T-12981).

Modules: profile (the box), engines (adapters and probes), bench (agent traffic), gate (quality), tune (lossless-first
search), swap (llama-swap config), gateway (the proxy that replaces llm_router.py), cli (`python3 -m orchestrator`).
Stdlib only; no engine is forked or patched.
"""
