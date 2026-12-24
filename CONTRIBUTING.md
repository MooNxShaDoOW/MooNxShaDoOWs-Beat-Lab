# Contributing

Thank you for helping the Beat Lab get better.

**Something is wrong, or you have an idea?** [Open an issue](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/issues/new/choose). For a beat that sounds
off, say which genre, the moment (for example 0:42) and what you hear. English and Arabic are both fine.

**Changing the code?**
1. Fork the repo and make a branch. The program is in `studio/`; the README lists what each file does.
2. Run the tests: `studio/run_tests.bat`, or `python -m unittest discover -s tests` inside `studio/` (Python with `numpy` and `scipy`; no graphics card or
   internet needed).
3. Open a pull request that says what changed and how it sounds. GitHub runs the same tests.

**A few rules the project keeps**
- Beats made before must re-play exactly as they were: a change to how beats are written or played only applies to new ones.
- Only sounds that are free to use (CC0) or made by the studio. Never a copy of a song's melody.
- The user's own choices always win and never cost points.
