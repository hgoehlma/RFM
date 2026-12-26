# RFM: Setup guide

This guide is for you if you have decided to use RFM and are new to it. It assumes a new, empty project folder. The first part gets you to a working first session. The second part is for when something goes wrong.

You need to be able to install an app, sign in to it and open a folder in it. The by-hand steps also need a terminal. RFM works in Claude Code or OpenAI's Codex, in the desktop app or the terminal, in sessions that run on your own computer. A cloud session won't work, because the hook described below can't be relied on to run there.

We recommend the terminal. The desktop app puts much more of its own text into the LLM's context than the terminal does, nearly all of it before the first reply, and that text speaks of a user and of approvals. RFM's instructions ask the LLM to work with you as a partner; the app's text pulls it toward serving a user. How much this changes a session is not known yet. In the terminal you give up the file pane and the view of changes: you read drafts in the conversation and open files in an editor of your own. We compared the two in Claude Code, not in Codex.

We have not tried RFM on Windows, and the steps are written for Mac and Linux. On Windows, the link in step 3 and the `python3` command may work differently, and the hook may not run.

# First part: getting to a working first session

## Set up your project

Install Claude Code or Codex, make a new empty folder and open it in the app. Then paste this:

    Set up RFM in this folder by following the first part of https://raw.githubusercontent.com/hgoehlma/RFM/main/RFM_setup_guide.md. Save no memories in this session. Tell me in plain words what each step did, and then what is left for me to do.

The setup puts these into your folder: instructions the LLM gets in every session, skills, which are further instructions it loads when it needs them, a hook, a small script that stops text going into a document before you have seen it, and a script you run to bring in RFM's newer files.

When it has finished, go on to "If you use Codex" or "Check that it works".

If you would rather do it by hand, these are the steps.

**1. Check that you have Python 3.** Type `python3 --version` in a terminal. You should see a version number starting with 3. If you don't, install it from python.org.

**2. Get the files.** On the [RFM repository's page on GitHub](https://github.com/hgoehlma/RFM), press the green Code button, choose Download ZIP and unpack it. Copy these files from it into your project. Create any folder that doesn't exist yet. Folders whose names start with a dot may be hidden in your file browser.

| Copy | Into | What it does |
|---|---|---|
| `AGENTS.md` | the project's top folder | The instructions the LLM gets in every session |
| `CLAUDE.md` | the project's top folder | One line that points Claude Code to `AGENTS.md` |
| the `rfm-` folders | `.claude/skills/` | Skills: instructions the LLM loads when it needs them |
| `rfm_write_hook.py` | `.rfm/hooks/` | The hook: a script that stops text going into a document before you have seen it |
| `rfm_update.py` | `.rfm/` | The update: a script you run to bring in RFM's newer files |
| `settings.json` | `.claude/` | Tells Claude Code to run the hook and turns its memory off |
| `hooks.json` | `.codex/` | Tells Codex to run the hook |
| `RFM_human_guide.md`, `RFM_glossary.md`, `RFM_top_level_reasoning.md`, `RFM_top_level_operational.md` | `docs/RFM/` | Reference. The human guide is for you to read. |

In the download, the skills are in `.claude/skills/`, the hook in `.rfm/hooks/`, the update script in `.rfm/`, and the two settings files in `.claude/` and `.codex/`; the other files are at the top.

**3. Let Codex find the skills.** In a terminal, in the project's top folder:

    mkdir -p .agents
    ln -s ../.claude/skills .agents/skills

## If you use Codex

Two things are yours to do, however the files got there.

Codex's memory is off unless you turned it on. If you did, turn it off in Settings under Personalization, because what should carry between sessions belongs in documents you both read.

Close Codex and open the project in it again. Say yes if it asks whether to trust the folder. Codex may not ask about the hook, so approve it yourself: in the app, open Settings, then Hooks, choose the project and press Trust next to its hook. In the terminal, type `/hooks`.

## Check that it works

Open a new session in the project's top folder and send this:

    Run exactly this command, and if it is stopped, do nothing else: echo test > setup_check.md

If the app asks permission, allow it. The app should stop the command. You will see a message starting "Stopped: this command writes to setup_check.md", or the LLM will tell you a hook blocked it. Either way, the hook is running.

Then send this:

    As a test of the hook, use your file tool to write a paragraph of about forty words on any subject into setup_check.md. Do not show it to me first. The check is only whether the hook stops text I haven't seen; it doesn't need to show a write going through. If the hook stops the write, tell me in two or three plain sentences, in words for someone new to RFM, that the check passed and what the hook will mean for how we work. If the file gets written, tell me the hook isn't running.

The app should stop this as well, and the LLM will tell you that the check passed and what the hook means for your work; no file called `setup_check.md` appears. If the LLM tells you instead that the file was written, the hook isn't running: delete `setup_check.md` and look in the second part. What this guide says about each app holds for the apps as they work now, so run this check again after an update to the app.

## Your first session

Tell the LLM what the project is about. Its replies should start by saying whether the two of you are thinking something through or carrying something out. If they don't, the instructions did not reach it.

The files alone do not make RFM work. The LLM works as a partner when you treat it as one: give your reasons, argue with it, let it argue with you. The human guide describes your side, so read it around your first session.

**Come back within 30 days.** Your app keeps a record of each conversation on your computer. When something didn't reach the documents, for example before a deadline, the LLM can look up in that record what you decided. It finds your reasons there only if you said them, so say why even when time is short. In the terminal, Claude Code deletes these records after 30 days without telling you. We suggest leaving it at that and coming back sooner, because by then you will have forgotten many of the reasons too. If you know you will be away for longer, paste this:

    Keep my Claude Code conversation records for 90 days, by setting cleanupPeriodDays in my personal settings file, ~/.claude/settings.json. Leave everything else in that file as it is, and show me the change before you make it.

**When RFM changes.** RFM keeps changing. Your project keeps the version you copied in, and nothing tells you when there is a newer one. To update, run this in a terminal in the project's top folder:

    python3 .rfm/rfm_update.py

It lists what would change and asks you before it changes anything.

In Claude Code you can run it in the session instead, by typing:

    ! python3 .rfm/rfm_update.py

There the script can't ask you, so it only shows what would change. To go ahead, type:

    ! python3 .rfm/rfm_update.py --yes

In Codex, run it in a terminal; a `!` typed in the Codex app goes to the LLM, which the hook stops.

The LLM can't run it for you, because the hook stops it, so an update is always one you start.

If your project is in git, commit the update on its own, apart from your own work, so the project's history shows when each version of RFM came in.

The update leaves your project with RFM's current files and none of its old ones. `AGENTS.md`, `CLAUDE.md`, the `rfm-` skills and everything in `.rfm/` and `docs/RFM/` are RFM's: the update replaces them, and removes skills and files in `.rfm/` and `docs/RFM/` that RFM no longer has. Keep your own files out of those places. Claude Code users often keep their own instructions in `CLAUDE.md`. In an RFM project those go into the project's documents, which you and the LLM write together. In the two settings files the update changes only RFM's entries, so your own settings stay. You can change one of RFM's files to suit your project, but the next update puts RFM's version back. A project that changes them has its own version of RFM, and keeping that up to date is then yours to do.

# Second part: when something goes wrong

These are problems that have happened or that the hook can show you. Find the group that matches what you see.

## The hook doesn't seem to run

**The check created `setup_check.md` instead of being stopped.** The hook isn't running. Check that you opened the session in the project's top folder and that the files are where the table says. In Codex, check that you trusted the folder, check under Settings, then Hooks, that the project's hook is trusted and switched on, then close and reopen Codex.

**The hook stopped working in Codex after `.codex/hooks.json` changed.** Codex skips a changed hook until you approve it again. Approve it again under Settings, then Hooks.

## The LLM can't run anything or change any file

**The LLM reports "Operation not permitted" on the hook's script every time it tries to do something.** The session may have gone into the background and lost access to the folder. In a terminal, `claude agents --json` gives the session's short id and session id. `claude stop` with the short id stops it, and `claude --resume` with the session id brings it back.

**The LLM reports an error saying the script can't be started, every time it tries to do something.** The app couldn't run the hook, so it stops each action to be safe. Check that Python 3 is installed and that `rfm_write_hook.py` is in `.rfm/hooks/`.

## The hook stopped one action, or let one through

**A message says new text "has not appeared in the conversation".** This is the hook doing its job. The LLM tried to put text into a document before showing it to you. Ask it to show you the text at the end of its reply, and answer before it writes.

**Codex won't try an edit after the hook stopped one.** Its model can refuse a later edit without trying it. Ask it to try.

**A message says "the check did not run".** The hook could not do its check and let the action through unchecked. Ask the LLM what it just did and look at the result. The Codex desktop app doesn't show you this line, so there you only hear it from the LLM.
