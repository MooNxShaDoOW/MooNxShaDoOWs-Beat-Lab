# Contributing

Thank you for helping the Beat Lab get better.

**Something is wrong, or you have an idea?** [Open an issue](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/issues/new/choose). For a beat that sounds
off, say which genre, the moment (for example 0:42) and what you hear. English and Arabic are both fine.

**Changing the code?**
1. Fork the repo, clone it (the ZIP download has no tests) and make a branch. The program is in `studio/`; the README lists what each file does.
2. Run the tests: `studio/run_tests.bat`, or `python run_tests.py` inside `studio/` (Python with `numpy` and `scipy`; no graphics card or
   internet needed). A name runs only that file: `python run_tests.py test_drummer`.
3. Open a pull request that says what changed and how it sounds. GitHub runs the same tests.

**A few rules the project keeps**
- Beats made before must re-play exactly as they were: a change to how beats are written or played only applies to new ones. In the code that is
  `variety >= N` (or `tuning.now() >= N`): a new way of writing gets the next number from `studio/tuning.json`, and the ways before it stay as they are.
  `tests/test_old_beats.py` watches over it with the fingerprints of more than 1,100 beats: a red line there means somebody's old beat would change.
- Only sounds that are free to use (CC0) or made by the studio. Never a copy of a song's melody.
- A new AI model or instrument pack needs its fingerprint in `studio/locks/files.json`, else Setup refuses it.
- What a genre needs comes from several sources that agree, or from measured songs - not from one track.
- The user's own choices always win and never cost points.
