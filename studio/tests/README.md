# Tests

Double-click `run_tests.bat` in the studio folder, or run `python run_tests.py` there (`python run_tests.py test_form` for one file).
They run side by side and take a few minutes. They need only Python, numpy and scipy: no GPU, no internet, no samples. The AI models, torch and the rest are
replaced by stand-ins (`_setup.py`), and everything the studio writes during a test goes to a temporary
folder. GitHub runs them on every push (`.github/workflows/tests.yml`).

| File | What it checks |
|---|---|
| `test_structure.py` | all parts of `studio_mcp` load, exactly two tools, no undefined names, `.bat` rules (CRLF, no PowerShell) |
| `test_length.py` | a beat lands near the length asked for; over five minutes it has no hooks and keeps moving |
| `test_downloads_are_checked.py` | Setup fetches only what is played, and opens nothing before its fingerprint was checked |
| `test_no_old_engine.py` | without the composer the studio says so (Setup -> Repair) and starts nothing; no function in `studio_parts` is left without a user |
| `test_ui_works.py` | every button has its route, every Mixer choice is one the composer obeys |
| `test_gfunk_*.py`, `test_real_*.py` | each genre keeps to its own rules |
| `test_form.py` | song forms at every tempo: intro, max 3 equal hooks, Hook 1 at 0:30-1:02, sane bridges and outros |
| `test_composer.py` | every genre: no empty part, no banned instrument, the composer's own checks, varied forms |
| `test_research.py` | a link that can't be downloaded stops the beat with a clear message; the Researcher's part in the .txt and Word reports |
| `test_routing.py` | the router in English (typos too), 14 other languages, every instrument, and the studio's self-test |
