---
name: hmmlearn
title: hmmlearn (Python)
area: python
tags: [python, hmm, hidden-markov, sequences, ml]
detect: [dep:hmmlearn]
related: [numpy, scipy, pytest]
---
hmmlearn: hidden Markov models in Python, fitted with the Baum-Welch algorithm and decoded with Viterbi through the scikit-learn style API.

## Verify
- `python -m pytest -q`: the model tests pass on a fixed seed.
- `pip show hmmlearn`: the installed version, to match the project's pin.
- `python -c "from hmmlearn import hmm; print(hmm.GaussianHMM)"`: confirms the class imports in the test environment.

## Test first
Fit a two-state model on a sequence with a known switch and check that the decoded states change at the switch.
```python
def test_viterbi_finds_the_switch():
    import numpy as np
    from hmmlearn import hmm
    rng = np.random.default_rng(0)
    X = np.concatenate([rng.normal(0, 0.1, (50, 1)), rng.normal(5, 0.1, (50, 1))])
    model = hmm.GaussianHMM(n_components=2, covariance_type="diag", n_iter=50, random_state=0)
    model.fit(X, lengths=[len(X)])
    states = model.predict(X)
    assert len(set(states[:50])) == 1 and len(set(states[50:])) == 1
```

## Do
- Pass `lengths` to `fit` when the input holds several separate sequences, so transitions do not cross them.
- Fix `random_state` so fitting repeats; EM finds a different local optimum from each start.
- Try several random starts and keep the one with the best log-likelihood.
- Choose `covariance_type` deliberately (diag for most real data) and check the fit with `score`.
- Scale or standardise features first; a feature with a large range dominates the emission model.
- Save the fitted parameters with the library's own serialization or pickle inside a trusted store only.

## Avoid
- Fitting one long concatenated array of separate sequences without `lengths`: the transitions between them are wrong. Pass the lengths.
- Trusting one random start: EM can converge to a poor state. Compare several starts.
- Choosing the number of states by eye without a score: more states always fit the training data better. Use held-out likelihood.
- Feeding unscaled data: the covariance estimate collapses on near-constant features. Scale first.
- Unpickling a model file from an untrusted source: pickle runs code on load. Load only files you wrote.
- Reading the decoded states as the true labels: they are the most likely path under the model, not the truth. Evaluate against labelled data.

## Review
- [ ] Multiple sequences are passed with lengths.
- [ ] The random state is fixed and several starts were compared.
- [ ] Features are scaled.
- [ ] Model files come from trusted sources only.
