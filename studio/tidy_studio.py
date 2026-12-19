"""Keeps the MooNxShaDoOW's Beat Lab folder free of junk (MooNxShaDoOW 17 Dec: "we don't want it full of junk" - the whole time).

One list (JUNK below) says what the program no longer uses. Two steps, both safe:
  1. MOVE   - junk found in the folder is moved into _to_delete\\<date> (same drive = instant). Nothing is lost:
              move it back and it works again. The studio's code, your beats, reports, samples, settings, the critic's
              and separator's models are never in the list.
  2. EMPTY  - only after you type DELETE: everything in _to_delete is deleted for good.
Used by tidy_studio.bat and by the app (Health -> Folder). Add a line to JUNK when something gets retired."""
import os
import stat
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(ROOT, "_to_delete")

# (path relative to the studio folder, why it's junk) - files or folders; missing ones are skipped
JUNK = [
    # the old AI engine - retired 17 Dec ("ace out"): the composer makes everything
    ("ACE-Step-1.5", "the retired AI engine (ACE-Step 1.5): its models and its own Python"),
    ("install_acestep15.bat", "installer of the retired AI engine"),
    ("start_acestep_server.bat", "starter of the retired AI engine"),
    ("add_best_quality.bat", "extra model for the retired AI engine"),
    ("logs/acestep15_server.log", "log of the retired AI engine"),
    ("delete_old_engine.py", "remover of an even older engine (already gone)"),
    ("delete_old_engine.bat", "remover of an even older engine (already gone)"),
    # the CLAP model the critic must NOT use: the reference library is measured with laion/larger_clap_general
    ("models/clap/models--laion--clap-htsat-unfused", "second critic model - mixing it with the main one broke the beat-only references"),
    ("models/clap/.locks/models--laion--clap-htsat-unfused", "download lock of that second critic model"),
    # Bionic (the chat app) - retired 17 Dec: MooNxShaDoOW's Beat Lab is its own program now (its rules: app/RULES.md)
    ("bionic_attach.py", "Bionic chat helper (attachments)"),
    ("bionic_memory.json", "Bionic chat memory"),
    ("SYSTEM_PROMPT.txt", "Bionic chat system prompt"),
    ("AGENTS.md", "Bionic chat rules"),
    ("AGENTS_reference.md", "Bionic chat rules (long)"),
    ("MEMORY.md", "Bionic chat memory notes"),
    ("sync_bionic.bat", "Bionic sync tool"),
    ("set_bionic_timeout.py", "Bionic setting tool"),
    ("set_bionic_timeout.bat", "Bionic setting tool"),
    ("INSTALL_GUIDE.docx", "install guide for the Bionic setup"),
    ("INSTALL_GUIDE.pdf", "install guide for the Bionic setup"),
    # one-off tests and old clean-up tools (replaced by this one)
    ("aes_test.py", "one-off test of the second ear"),
    ("sep_test.py", "one-off test of the separator"),
    ("cleanup_project.py", "old clean-up tool (replaced by tidy_studio)"),
    ("cleanup_project.bat", "old clean-up tool (replaced by tidy_studio)"),
    # caches that rebuild themselves
    # (19 Dec: __pycache__ no longer listed - Python makes it again on every start, so Health warned on every new install)
    ("app/window_profile", "old browser-window profile (the app has its own window now)"),
    ("samples/studio_built/synth_organ", "SoundCraft organ never used by the composer (the tonewheel organ plays)"),
    ("samples/studio_built/synth_sub_bass", "SoundCraft sub bass never used (each genre has its own 808 / bass)"),
]

# MooNxShaDoOW 18 Dec: "if we have low quality instruments and there is a better option we go for it and delete old".
# Old studio-made sounds that a better version replaced - listed ONLY once the replacement exists on this PC
# (until then the old one is still what plays). (old folder, the folder that replaced it, what it was)
REPLACED = [
    ("samples/studio_built/epiano_classic", "samples/studio_built/rhodes", "old FM electric piano (replaced by the modelled Rhodes)"),
    ("samples/studio_built/epiano_soft", "samples/studio_built/rhodes_soft", "old soft FM electric piano (replaced by the soft Rhodes)"),
    ("samples/studio_built/epiano_bell", "samples/studio_built/rhodes_bell", "old bell FM electric piano (replaced by the bell Rhodes)"),
    ("samples/studio_built/wurli", "samples/studio_built/wurli_reed", "old fake Wurlitzer (replaced by the modelled reed Wurlitzer)"),
    ("samples/studio_built/organ_gospel", "samples/studio_built/organ_tonewheel", "old sine organ (replaced by the tonewheel organ + Leslie)"),
    ("samples/studio_built/organ_soft", "samples/studio_built/organ_tonewheel_soft", "old soft sine organ (replaced)"),
    ("samples/studio_built/organ_full", "samples/studio_built/organ_tonewheel", "old full sine organ (never used, replaced)"),
    ("samples/studio_built/choir_aah", "samples/studio_built/choir2_aah", "old choir 'aah' (replaced by the 10-singer choir)"),
    ("samples/studio_built/choir_ooh", "samples/studio_built/choir2_ooh", "old choir 'ooh' (replaced by the 10-singer choir)"),
    ("samples/studio_built/synth_pad", "samples/studio_built/synth2_pad", "old SoundCraft pad (replaced by the rebuilt pad)"),
    ("samples/studio_built/synth_pluck", "samples/studio_built/synth2_pluck", "old SoundCraft pluck (replaced)"),
    ("samples/studio_built/synth_bell", "samples/studio_built/synth2_bell", "old SoundCraft bell (replaced by the FM bell)"),
    ("samples/studio_built/synth_lead", "samples/studio_built/synth2_lead", "old SoundCraft synth lead (replaced)"),
    ("samples/studio_built/synth_dark_keys", "samples/studio_built/synth2_dark_keys", "old SoundCraft dark keys (replaced)"),
    ("samples/studio_built/synth_brass_stab", "samples/studio_built/synth2_brass", "old SoundCraft brass stab (replaced)"),
]
for _old, _new, _why in REPLACED:
    _n = os.path.join(ROOT, *_new.split("/"))
    if os.path.isdir(_n) and os.listdir(_n):
        JUNK.append((_old, _why))


def size_of(p: str) -> int:
    if os.path.isfile(p):
        try:
            return os.path.getsize(p)
        except OSError:
            return 0
    total = 0
    for dp, _dn, fns in os.walk(p):
        for f in fns:
            try:
                total += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return total


def gb(n: int) -> str:
    return f"{n / 1e9:.2f} GB" if n >= 1e8 else f"{n / 1e6:.1f} MB"


def found() -> list:
    """[(relative path, reason, bytes)] for the junk actually in the folder."""
    out = []
    for rel, why in JUNK:
        p = os.path.join(ROOT, *rel.split("/"))
        if os.path.exists(p):
            out.append((rel, why, size_of(p)))
    return out


def folder_report(top: int = 12) -> dict:
    """Total size, the biggest items at the top level, junk found, and what's waiting in _to_delete."""
    items = []
    for n in os.listdir(ROOT):
        p = os.path.join(ROOT, n)
        items.append((n, size_of(p), os.path.isdir(p)))
    items.sort(key=lambda x: -x[1])
    junk = found()
    return {"root": ROOT, "total": sum(s for _, s, _ in items), "biggest": items[:top],
            "junk": junk, "junk_total": sum(s for *_, s in junk),
            "bin": size_of(BIN) if os.path.isdir(BIN) else 0}


def move_junk() -> dict:
    """Moves every junk item into _to_delete\\<date> (keeping its sub-path). Returns what moved / what couldn't."""
    dest_root = os.path.join(BIN, time.strftime("%Y-%m-%d_%H%M"))
    moved, failed, freed = [], [], 0
    for rel, why, sz in found():
        src = os.path.join(ROOT, *rel.split("/"))
        dst = os.path.join(dest_root, *rel.split("/"))
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            # a RENAME only (same drive - instant). Never copy: when Windows refuses the rename because something still
            # runs from the folder, a copy would duplicate gigabytes and still leave the original behind.
            os.rename(src, dst)
            moved.append(rel)
            freed += sz
        except OSError as e:   # in use (a program still running from it), no permission, ...
            failed.append(f"{rel}: in use - close what runs from it (or restart the PC) and try again ({e.strerror or e})")
    return {"moved": moved, "failed": failed, "bytes": freed, "to": dest_root}


def empty_bin(confirm: str) -> dict:
    """Deletes everything in _to_delete for good - only when confirm is DELETE."""
    if str(confirm or "").strip().upper() != "DELETE":
        return {"ok": False, "why": "type DELETE to confirm"}
    if not os.path.isdir(BIN):
        return {"ok": True, "bytes": 0}
    sz = size_of(BIN)

    def _unlock(func, path, _exc):   # read-only files (git keeps its files read-only) - clear the flag and retry once
        try:
            os.chmod(path, stat.S_IWRITE)
            func(path)
        except OSError:
            pass
    shutil.rmtree(BIN, onerror=_unlock)
    left = size_of(BIN) if os.path.isdir(BIN) else 0
    return {"ok": left == 0, "bytes": sz - left, "left": left}


def main() -> int:
    print("MooNxShaDoOW's Beat Lab - tidy up\n")
    r = folder_report()
    print(f"Folder: {r['root']}  -  {gb(r['total'])} in total\nBiggest:")
    for n, s, d in r["biggest"]:
        print(f"  {gb(s):>10}  {n}{os.sep if d else ''}")
    if r["junk"]:
        print(f"\nJunk the program no longer uses ({gb(r['junk_total'])}):")
        for rel, why, s in r["junk"]:
            print(f"  {gb(s):>10}  {rel}  - {why}")
        if input("\nMove these into _to_delete? (nothing is lost - type Y and press Enter): ").strip().upper() in ("Y", "YES", "DELETE"):
            m = move_junk()
            print(f"Moved {len(m['moved'])} item(s), {gb(m['bytes'])}, into {m['to']}")
            for f in m["failed"]:
                print("  not moved (still in use? close MooNxShaDoOW's Beat Lab and try again):", f)
    else:
        print("\nNo junk found - the folder is clean.")
    b = size_of(BIN) if os.path.isdir(BIN) else 0
    if b:
        print(f"\n_to_delete holds {gb(b)}.")
        ans = input("Type DELETE and press Enter to delete it for good (anything else = keep it there): ")
        e = empty_bin(ans)
        if e.get("why"):
            print("Kept - nothing deleted.")
        elif e.get("ok"):
            print(f"Deleted for good: {gb(e.get('bytes', 0))}.")
        else:
            print(f"Deleted {gb(e.get('bytes', 0))}; {gb(e.get('left', 0))} could not be deleted (in use?) - "
                  "restart the PC and run this again.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
