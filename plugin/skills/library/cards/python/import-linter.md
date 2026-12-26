---
name: import-linter
title: import-linter (Python)
area: python
tags: [python, architecture, imports, linting, layers]
detect: [dep:import-linter]
related: [ruff, pytest, mypy]
---
import-linter: checks the import graph of a Python package against declared contracts (layers, forbidden imports, independence) and fails when one is broken.

## Verify
- `lint-imports`: checks every contract in the project config and exits non-zero on a broken one.
- `lint-imports --verbose`: shows which import chain breaks a contract, for a fix.
- `pip show import-linter`: the installed version, to match the project's pin.

## Test first
Add a contract that forbids one module from importing another, and check that a deliberate bad import fails the check.
```ini
[importlinter]
root_package = app

[importlinter:contract:core-no-web]
name = Core must not import web
type = forbidden
source_modules =
    app.core
forbidden_modules =
    app.web
```
Run `lint-imports` on a scratch copy with one bad import; it must exit non-zero before the real fix.

## Do
- Declare the contract types you need: `layers` for an ordering, `forbidden` for a banned edge, `independence` for modules that must not touch each other.
- Keep the contracts in the project config (pyproject or setup.cfg section) beside the code they guard.
- Run the check in CI so a bad import fails the build, not a review.
- Start with a few contracts on the boundaries that matter most, and add more as the layout settles.
- Use `ignore_imports` for a known exception, with a comment on why it exists.
- Make the root package name explicit so the graph is built for the right package.

## Avoid
- Setting `ignore_imports` broadly to silence a failing contract: the contract then checks nothing. Fix the import or make a narrow exception.
- Forgetting `root_package`: the analysis reads the wrong modules and the contracts pass for the wrong reason.
- Reading only the first broken chain: fix the edge and rerun, since removing one can reveal another.
- Using a layers contract with a missing layer name: the check misreads the order. Name every layer.
- Testing contracts with the real code only: a contract that never fails has never been tested. Break it on purpose once.
- Relying on it to catch runtime coupling: it sees static imports only. Lazy and dynamic imports slip through.

## Review
- [ ] Contracts live in the project config.
- [ ] lint-imports runs in CI.
- [ ] Each exception has a narrow ignore and a reason.
- [ ] A contract has been seen to fail once.
