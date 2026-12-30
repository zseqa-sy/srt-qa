# Contributing

Thanks for helping make captions more readable.

1. Open an issue first for anything bigger than a small fix, so we can agree
   on scope before you spend time on it.
2. Keep the runtime dependency-free (Python standard library only).
3. Add or update tests in `tests/` for behavior changes.
4. Run the tests before opening a pull request:

   ```bash
   python -m unittest discover -s tests -v
   ```

5. One logical change per pull request, with a short description of what
   changed and why. AI assistance is fine; please disclose it and make sure
   you can explain every part of your diff.

Good first issues are labeled `good first issue`.
