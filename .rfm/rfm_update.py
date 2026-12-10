#!/usr/bin/env python3
"""Bring RFM's current files into this project.

Run from the project's top folder:

    python3 .rfm/rfm_update.py

or, in Claude Code, `! python3 .rfm/rfm_update.py`.

The script fetches RFM's current files from the main branch of the canonical
repository, lists what would change, asks once whether to go ahead, and on yes
leaves the project with RFM's current files and none of its old ones. If the
repository cannot be reached, it says so and changes nothing.
"""

import io
import json
import os
import sys
import urllib.error
import urllib.request
import zipfile

# MARK: the files name the repository (github.com/hgoehlma/RFM, main branch)
# but not how to fetch from it. The archive of the main branch is fetched in
# one request, because the set of rfm- skill folders can only be learned by
# listing the repository, and single raw files cannot be listed.
ARCHIVE_URL = "https://github.com/hgoehlma/RFM/archive/refs/heads/main.zip"
TIMEOUT_SECONDS = 30

# Where each file sits in the repository, and where setup puts it in the
# project (the setup guide's table). The rfm- skill folders are added from
# whatever the repository's .claude/skills/ holds.
# MARK: this list is fixed in the script. A file RFM adds to setup later is
# fetched only once this script has itself been updated, that is, on the run
# after the one that brings the newer script.
FIXED_FILES = {
    "AGENTS.md": "AGENTS.md",
    "CLAUDE.md": "CLAUDE.md",
    ".rfm/hooks/rfm_write_hook.py": ".rfm/hooks/rfm_write_hook.py",
    ".rfm/rfm_update.py": ".rfm/rfm_update.py",
    "RFM_human_guide.md": "docs/RFM/RFM_human_guide.md",
    "RFM_glossary.md": "docs/RFM/RFM_glossary.md",
    "RFM_top_level_reasoning.md": "docs/RFM/RFM_top_level_reasoning.md",
    "RFM_top_level_operational.md": "docs/RFM/RFM_top_level_operational.md",
}

SKILLS_DIR = ".claude/skills"
SKILL_PREFIX = "rfm-"

# Merged rather than copied.
SETTINGS_FILES = [".claude/settings.json", ".codex/hooks.json"]

# A hook entry is RFM's when its command contains this.
RFM_HOOK_MARKER = ".rfm/hooks/"

# Places only RFM fills: a file here that the repository no longer has is
# removed. The rfm- skill folders are found at run time.
# MARK: only .claude/skills/ is searched for rfm- folders. Setup makes
# .agents/skills a link to .claude/skills, so searching both would handle each
# skill twice; a project where .agents/skills is a real folder of its own is
# not covered.
RFM_ONLY_DIRS = [".rfm", "docs/RFM"]


def project_root():
    # MARK: the operational document says the human runs the script from the
    # project's top folder. The script takes the top folder from its own
    # location (the folder above .rfm/), which is the same folder when run as
    # described, and keeps a run from elsewhere from copying and removing
    # files in the wrong folder.
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fetch_archive():
    """Return the repository's files as {path in repository: bytes}, or None."""
    request = urllib.request.Request(
        ARCHIVE_URL, headers={"User-Agent": "rfm-update"}
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            data = response.read()
    except (urllib.error.URLError, OSError, ValueError) as error:
        print("Could not reach RFM's repository ({}).".format(error))
        return None
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        print("Could not read what came back from RFM's repository.")
        return None
    files = {}
    for info in archive.infolist():
        if info.is_dir():
            continue
        # The archive puts everything under one top folder, such as RFM-main/.
        parts = info.filename.split("/", 1)
        if len(parts) < 2 or not parts[1]:
            continue
        files[parts[1]] = archive.read(info)
    # MARK: not in the files. An archive without AGENTS.md is taken as a
    # failed fetch, so that a wrong download cannot remove RFM's files.
    if "AGENTS.md" not in files:
        print("What came back from RFM's repository does not look like RFM.")
        return None
    return files


def wanted_files(repo):
    """Return {path in project: bytes} for every file setup puts in, settings excluded."""
    wanted = {}
    for repo_path, project_path in FIXED_FILES.items():
        if repo_path in repo:
            wanted[project_path] = repo[repo_path]
        elif not in_rfm_only_place(project_path):
            # MARK: not in the files. A file outside RFM's own places that the
            # repository no longer has is left alone and named, because the
            # removal covers only the places RFM alone fills.
            print("Note: RFM's repository no longer has {}; your copy is left as it is.".format(project_path))
    skills_prefix = SKILLS_DIR + "/" + SKILL_PREFIX
    for repo_path, content in repo.items():
        if repo_path.startswith(skills_prefix):
            wanted[repo_path] = content
    return wanted


def in_rfm_only_place(project_path):
    for folder in RFM_ONLY_DIRS:
        if project_path == folder or project_path.startswith(folder + "/"):
            return True
    skills_prefix = SKILLS_DIR + "/" + SKILL_PREFIX
    return project_path.startswith(skills_prefix)


def existing_rfm_only_files(root):
    """Every file the project holds in a place only RFM fills, as project paths."""
    found = []
    folders = list(RFM_ONLY_DIRS)
    skills_dir = os.path.join(root, SKILLS_DIR)
    if os.path.isdir(skills_dir):
        for name in sorted(os.listdir(skills_dir)):
            if name.startswith(SKILL_PREFIX) and os.path.isdir(os.path.join(skills_dir, name)):
                folders.append(SKILLS_DIR + "/" + name)
    for folder in folders:
        top = os.path.join(root, folder)
        if not os.path.isdir(top):
            continue
        for dirpath, dirnames, filenames in os.walk(top):
            for filename in filenames:
                full = os.path.join(dirpath, filename)
                found.append(os.path.relpath(full, root).replace(os.sep, "/"))
    return found


def read_bytes(path):
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except FileNotFoundError:
        return None


# ---- settings ----

def is_rfm_hook(entry):
    return isinstance(entry, dict) and RFM_HOOK_MARKER in str(entry.get("command", ""))


def strip_rfm_hooks(hooks):
    """Remove every hook entry whose command contains .rfm/hooks/.

    MARK: the files say which entries to remove, not how each app lays out its
    hooks. This assumes the layout {event: [group, ...]}, where a group holds a
    list of entries under "hooks", or is itself an entry with a "command". A
    group left with no entries, and an event left with no groups, are removed.
    """
    result = {}
    for event, groups in hooks.items():
        if not isinstance(groups, list):
            result[event] = groups
            continue
        kept_groups = []
        for group in groups:
            if is_rfm_hook(group):
                continue
            if isinstance(group, dict) and isinstance(group.get("hooks"), list):
                entries = [e for e in group["hooks"] if not is_rfm_hook(e)]
                if not entries:
                    continue
                group = dict(group)
                group["hooks"] = entries
            kept_groups.append(group)
        if kept_groups:
            result[event] = kept_groups
    return result


def set_values(target, source):
    """Set every value in source on target, going into nested objects.

    MARK: "set RFM's settings to their current values" is read as: every key
    in RFM's file other than "hooks" is set to RFM's value, and where both
    values are objects, only the keys RFM's file holds are set, so the
    project's other keys inside them stay. A setting RFM has dropped stays in
    the project, because nothing tells it apart from one of the project's own.
    """
    for key, value in source.items():
        if isinstance(value, dict) and isinstance(target.get(key), dict):
            set_values(target[key], value)
        else:
            target[key] = json.loads(json.dumps(value))


def merge_settings(current, rfm):
    merged = json.loads(json.dumps(current))
    hooks = merged.get("hooks")
    if isinstance(hooks, dict):
        hooks = strip_rfm_hooks(hooks)
    elif hooks is None:
        hooks = {}
    else:
        # MARK: not in the files. A "hooks" value that is not an object is
        # left as it is and RFM's entries are not added to it.
        hooks = None
    rfm_hooks = rfm.get("hooks")
    if hooks is not None and isinstance(rfm_hooks, dict):
        for event, groups in rfm_hooks.items():
            if isinstance(groups, list):
                hooks.setdefault(event, [])
                if isinstance(hooks[event], list):
                    hooks[event] = hooks[event] + json.loads(json.dumps(groups))
            else:
                hooks[event] = json.loads(json.dumps(groups))
    if hooks is not None:
        if hooks:
            merged["hooks"] = hooks
        else:
            merged.pop("hooks", None)
    set_values(merged, {k: v for k, v in rfm.items() if k != "hooks"})
    return merged


def canonical(settings):
    """The settings with each event's hook groups in a fixed order, so that a
    merge that only moves RFM's entries does not count as a change."""
    copy = json.loads(json.dumps(settings))
    hooks = copy.get("hooks")
    if isinstance(hooks, dict):
        for event, groups in hooks.items():
            if isinstance(groups, list):
                hooks[event] = sorted(groups, key=lambda g: json.dumps(g, sort_keys=True))
    return json.dumps(copy, sort_keys=True)


def plan_settings(root, repo):
    """Return a list of (project path, new text, is new file); None if a file cannot be read."""
    changes = []
    for path in SETTINGS_FILES:
        if path not in repo:
            print("Note: RFM's repository has no {}; it is left as it is.".format(path))
            continue
        try:
            rfm = json.loads(repo[path].decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            print("RFM's {} could not be read.".format(path))
            return None
        full = os.path.join(root, path)
        raw = read_bytes(full)
        if raw is None:
            current = {}
            is_new = True
        else:
            is_new = False
            try:
                current = json.loads(raw.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                # MARK: not in the files. A settings file that is not valid
                # JSON cannot be merged without losing the project's own
                # settings, so the update stops and changes nothing.
                print("Your {} is not valid JSON, so it cannot be merged.".format(path))
                return None
            if not isinstance(current, dict):
                print("Your {} does not hold a JSON object, so it cannot be merged.".format(path))
                return None
        merged = merge_settings(current, rfm)
        if is_new or canonical(merged) != canonical(current):
            text = json.dumps(merged, indent=2, ensure_ascii=False) + "\n"
            changes.append((path, text, is_new))
    return changes


# ---- main ----

def main():
    root = project_root()
    print("Project folder: {}".format(root))
    print("Fetching RFM's current files...")
    repo = fetch_archive()
    if repo is None:
        print("Nothing was changed.")
        return 1

    wanted = wanted_files(repo)
    changed, new = [], []
    for path in sorted(wanted):
        current = read_bytes(os.path.join(root, path))
        if current is None:
            new.append(path)
        elif current != wanted[path]:
            changed.append(path)

    removed = sorted(p for p in existing_rfm_only_files(root) if p not in wanted)

    settings = plan_settings(root, repo)
    if settings is None:
        print("Nothing was changed.")
        return 1

    if not (changed or new or removed or settings):
        print("Your project already has RFM's current files. Nothing to do.")
        return 0

    if changed:
        print("\nFiles that differ from RFM's current version and will be replaced:")
        for path in changed:
            print("  " + path)
    if new:
        print("\nFiles that are new and will be added:")
        for path in new:
            print("  " + path)
    if removed:
        print("\nFiles RFM no longer has, which will be removed:")
        for path in removed:
            print("  " + path)
    if settings:
        print("\nSettings files whose RFM entries will change (your own settings stay):")
        for path, _, is_new in settings:
            print("  " + path + (" (new)" if is_new else ""))

    print()
    if "--yes" not in sys.argv[1:]:
        if not sys.stdin.isatty():
            print("The script can't ask you here, so nothing was changed. To go ahead, run it "
                  "again with --yes. In Claude Code, type:\n\n"
                  "    ! python3 .rfm/rfm_update.py --yes\n")
            return 0
        try:
            answer = input("Go ahead? [y/N] ").strip().lower()
        except EOFError:
            answer = ""
        if answer not in ("y", "yes"):
            print("Nothing was changed.")
            return 0

    for path in changed + new:
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as handle:
            handle.write(wanted[path])

    for path, text, _ in settings:
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as handle:
            handle.write(text)

    for path in removed:
        full = os.path.join(root, path)
        try:
            os.remove(full)
        except FileNotFoundError:
            pass
    remove_empty_folders(root)

    print("Done. Your project now has RFM's current files.")
    if any(path == ".codex/hooks.json" for path, _, _ in settings):
        print("\nIn Codex, the hook runs again only once you approve it: open Settings, "
              "then Hooks, choose the project and press Trust next to its hook. "
              "In the terminal, type /hooks.")
    return 0


def remove_empty_folders(root):
    """Remove folders left empty in the places only RFM fills, rfm- skill folders included."""
    tops = [os.path.join(root, d) for d in RFM_ONLY_DIRS]
    skills_dir = os.path.join(root, SKILLS_DIR)
    if os.path.isdir(skills_dir):
        for name in os.listdir(skills_dir):
            if name.startswith(SKILL_PREFIX):
                tops.append(os.path.join(skills_dir, name))
    for top in tops:
        if not os.path.isdir(top) or os.path.islink(top):
            continue
        for dirpath, dirnames, filenames in os.walk(top, topdown=False):
            if not os.listdir(dirpath):
                # An rfm- skill folder the repository no longer has goes
                # entirely; .rfm/ and docs/RFM/ themselves stay.
                if dirpath in (os.path.join(root, d) for d in RFM_ONLY_DIRS):
                    continue
                os.rmdir(dirpath)


if __name__ == "__main__":
    sys.exit(main())
