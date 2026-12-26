# Humanizer pass: AI-writing tells

Run this on the prose you wrote, before the close. Cut each tell and keep the fact. If nothing is left after the cut, delete the sentence.

1. **Filler.** Phrases that add no meaning: "It is important to note that", "In order to", "Due to the fact that".
   - Before: In order to run the check, it is important to note that you need Python.
   - After: To run the check, you need Python.

2. **Stacked hedges.** Say what is known; name the one thing that is not.
   - Before: This may potentially speed up builds in some cases.
   - After: This speeds up cached builds. Uncached builds are unchanged.

3. **Triplets for rhythm.** Three adjectives or nouns in a row, most of them unproven. Keep the claims you can check.
   - Before: The tool is fast, reliable, and secure.
   - After: The tool runs in under a second.

4. **Em-dash asides.** Use a period or a comma. Keep a dash only for a range or a label.
   - Before: The cache, which lives in the home folder (and is shared), keeps every build.
   - After: The cache lives in the home folder and is shared by every build.

5. **"Delve" words.** delve, tapestry, landscape, crucial, pivotal, robust, seamless, leverage, foster, underscore, showcase. Use the plain verb or drop the word.
   - Before: We delve into how the pipeline leverages a robust cache.
   - After: The pipeline reuses a cache of built files.

6. **Copula avoidance.** "serves as", "stands as", "acts as", "boasts", "features" where "is" or "has" fits.
   - Before: The gate serves as a safeguard for every close.
   - After: The gate guards every close.

7. **Not-X-but-Y framing.** Naming what a thing is not, to set up the point.
   - Before: It is not just a linter; it is a second pair of eyes.
   - After: It is a linter that also reviews the diff.

8. **Stock openers and closers.** "Great question!", "Let's dive in", "In summary", "I hope this helps", "In today's fast-paced world". Start at the fact and stop at the last useful line.
   - Before: Great question! In summary, I hope this helps you get started.
   - After: Run `make check` to get started.

9. **A bold label on every bullet.** A label, a colon and a sentence repeated on each item.
   - Before: - **Speed:** It is fast. - **Safety:** It is safe.
   - After: - It runs in under a second. - It never writes outside the repo.

10. **Sweeping intensifiers.** "highly", "truly", "always", "every single" where a count or a case is known.
    - Before: This is a highly effective fix that always works.
    - After: This fix passes all 12 cases in test_wired.
