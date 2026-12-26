---
name: catboost
title: CatBoost (Python)
area: python
tags: [python, catboost, gradient-boosting, ml, categorical]
detect: [dep:catboost]
related: [numpy, pandas, pytest]
---
CatBoost: gradient-boosted trees that take categorical columns directly, trained with fit and saved with save_model.

## Verify
- `python -m pytest -q`: the model tests pass on a fixed seed.
- `pip show catboost`: the installed version, to match the one the project pins.
- `python -c "import catboost; print(catboost.__version__)"`: confirms the import works in the environment the tests use.

## Test first
Fit a tiny model on fixed data with a fixed seed and assert the score clears a floor, so a broken pipeline fails.
```python
def test_fits_separable_data(tmp_path):
    from catboost import CatBoostClassifier
    X = [[0, 1], [1, 0], [0, 0], [1, 1]] * 20
    y = [1, 1, 0, 0] * 20
    model = CatBoostClassifier(iterations=20, random_seed=0, verbose=0)
    model.fit(X, y)
    preds = model.predict(X)
    assert sum(int(p) == t for p, t in zip(preds, y)) / len(y) > 0.9
```

## Do
- Pass categorical columns through `cat_features` (names or indices) rather than encoding them as numbers yourself.
- Set `random_seed` and `verbose=0` in tests and training scripts, so runs repeat.
- Use `Pool` with the feature and label arrays when you train on large data; it avoids repeated conversions.
- Save with `save_model` in CatBoost's own format and load with `load_model` from the same version.
- Hold out a validation set and pass it as `eval_set` with an early-stopping rounds value.
- Record the CatBoost version next to every saved model, since the format can change between releases.

## Avoid
- Passing a categorical column as a float: CatBoost treats it as numbers and the model learns a false order. List it in `cat_features`.
- Training and predicting on different category sets without handling unseen values: predictions fall back silently. Test unseen categories.
- Loading a model saved by a different major version: the load can fail or produce different predictions. Pin the version.
- Tuning on the test set: the score is then optimistic. Keep a separate validation split.
- Leaving `verbose` on in library code: it writes progress to stdout for every fit. Set it off.
- Comparing scores across runs with different seeds and reading the gap as a change: seed noise can be larger. Fix the seed.

## Review
- [ ] Categorical columns are listed in cat_features.
- [ ] Seeds are fixed in tests and scripts.
- [ ] Models are saved and loaded with the same version.
- [ ] A held-out set measures the result.
