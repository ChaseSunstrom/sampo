---
name: jinja2
title: Jinja2 (Python)
area: python
tags: [python, templates, jinja2, rendering, escaping]
detect: [dep:jinja2]
related: [fastapi, flask, pytest]
---
Jinja2: the Python template engine, with an Environment that loads templates, escapes markup and renders them against a context.

## Verify
- `python -m pytest -q`: the render tests pass with their expected output.
- `pip show jinja2`: the installed version, to match the project's pin.
- `python -c "import jinja2; print(jinja2.__version__)"`: confirms the import in the test environment.

## Test first
Render a template with strict undefined variables and assert the output, so a renamed variable fails the test.
```python
def test_strict_undefined_fails_on_typo():
    import pytest
    from jinja2 import Environment, StrictUndefined
    env = Environment(undefined=StrictUndefined)
    tpl = env.from_string("Hello {{ nme }}")
    with pytest.raises(Exception):
        tpl.render(name="kith")
```

## Do
- Build one `Environment` per application and reuse it; parsing templates is the costly step.
- Turn autoescape on for HTML templates with `select_autoescape` on the template names.
- Use `StrictUndefined` in tests and development so a misspelled variable fails loudly.
- Load templates through a `FileSystemLoader` or `PackageLoader` pointed at a fixed folder.
- Pass plain data to `render`, not objects with side effects in their properties.
- Mark a value safe with `|safe` only after you have checked that it is already escaped or trusted.

## Avoid
- Rendering a template built from user input: the template language can reach attributes and call methods. Render only shipped templates.
- Autoescape off for HTML output: user input reaches the page as markup. Turn it on by default.
- Default undefined behaviour in tests: a missing variable renders as an empty string and the test passes. Use StrictUndefined.
- Building an Environment inside each request handler: the templates are re-parsed each time. Build once at startup.
- Using `|safe` on data from a database without checking it: that is a stored cross-site scripting hole. Escape it.
- Loading templates from a path a request controls: the loader can read arbitrary files. Fix the folder.

## Review
- [ ] One Environment is built and reused.
- [ ] Autoescape is on for HTML templates.
- [ ] Tests use StrictUndefined.
- [ ] Only shipped templates are rendered and `safe` is reviewed.
