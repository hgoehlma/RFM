# RFM: Map

Where each RFM file sits, what it is, and whether it goes into a practitioner's project. A document's version is in its header. `README.md` is the entry point for someone deciding whether RFM is worth reading.

## Hierarchy

Read upward from a file to find the documents it comes from.

```text
Top level
├─ RFM_top_level_reasoning.md
├─ RFM_top_level_operational.md
├─ RFM_glossary.md
│
└─ Carriers module
   ├─ RFM_carriers_reasoning.md
   ├─ RFM_carriers_operational.md
   ├─ rfm_write_hook.py
   ├─ rfm_update.py
   ├─ RFM_human_guide.md
   │
   ├─ Always-on module
   │  ├─ RFM_always_on_reasoning.md
   │  ├─ AGENTS.md
   │  └─ CLAUDE.md
   │
   ├─ Session loop module
   │  ├─ RFM_session_loop_reasoning.md
   │  ├─ rfm-open
   │  └─ rfm-close
   │
   ├─ Sweeps module
   │  ├─ RFM_sweeps_reasoning.md
   │  ├─ RFM_sweeps_operational.md
   │  ├─ rfm-structural-sweep
   │  ├─ rfm-language-sweep
   │  └─ rfm-cross-document-sweep
   │
   ├─ Research check module
   │  ├─ RFM_research_check_reasoning.md
   │  ├─ RFM_research_check_operational.md
   │  └─ rfm-research-check
   │
   ├─ Drafting skill module
   │  ├─ RFM_drafting_skill_reasoning.md
   │  ├─ RFM_drafting_skill_operational.md
   │  └─ rfm-drafting
   │
   ├─ Unslop skill module
   │  ├─ RFM_unslop_skill_reasoning.md
   │  ├─ RFM_unslop_skill_operational.md
   │  └─ rfm-unslop
   │
   ├─ Curation skill module
   │  ├─ RFM_curation_skill_reasoning.md
   │  └─ rfm-curation
   │
   ├─ Derivation skill module
   │  ├─ RFM_derivation_skill_reasoning.md
   │  └─ rfm-derive
   │
   ├─ File-write skill module
   │  ├─ RFM_file_write_skill_reasoning.md
   │  └─ rfm-file-write
   │
   ├─ Fresh-read skill module
   │  ├─ RFM_fresh_read_skill_reasoning.md
   │  └─ rfm-fresh-read
   │
   └─ Rename skill module
      ├─ RFM_rename_skill_reasoning.md
      └─ rfm-rename
```

## Other files

- `RFM_map.md`: this map. Changes are made here.
- `README.md`: first contact for someone new to RFM. The human writes it.
- `RFM_setup_guide.md`: how a newcomer's first session is set up and where each file sits. Changes are made here.
- `RFM_behaviors.md`: the inventory of the behaviors RFM wants and what carries each. The carriers operational document works from it. Changes are made here.
- `RFM_carrier_types.md`: the toolbox of ways to bring a behavior about, gone back to when a model or an app changes. Changes are made here.
- `settings.json`: Claude Code's settings. RFM's entries, which turn the app's memory off and register the hook, follow the carriers operational document. Any other entry is changed here.
- `hooks.json`: Codex's hook settings. RFM's entry, which registers the hook, follows the carriers operational document. Any other entry is changed here.
- `RFM_handover.md`: the handover note. The human and the LLM write it at the close and read it at the open.
- `RFM_working_agreements.md`: how the human and the LLM work together in this partnership and setting, apart from the work itself, such as how the two share a kind of task, or a peculiarity of where the project is stored. They change at the close, in the look back.
- `examples/`: projects that used RFM, written in an earlier form of it. They are kept as they were.

## What goes into a project

These go into a practitioner's project. Everything else stays in RFM's public repository.

| File | What it is |
|---|---|
| `AGENTS.md` | The always-on instructions, sent in every session. Codex reads this file directly. |
| `CLAUDE.md` | Holds only `@AGENTS.md`, so Claude Code loads the same text. |
| The `rfm-` skills | The skills the LLM or the human loads at their moments. One real copy in `.claude/skills/`, linked from `.agents/skills/`. |
| `rfm_write_hook.py` | In `.rfm/hooks/`, where Claude Code and Codex both run it. Stops text going into a document before it has been shown. |
| `rfm_update.py` | In `.rfm/`. The human runs it to bring in RFM's current files. |
| `settings.json` | In `.claude/`. RFM's entries are merged with the project's own. |
| `hooks.json` | In `.codex/`. It finds the hook script by searching upward, so it works when Codex is opened on a subfolder. After a change, Codex skips the hook until it is approved again. |
| `RFM_human_guide.md` | The human's side of the practice. |
| `RFM_glossary.md` | Terms a reader could take the wrong way. |
| `RFM_top_level_reasoning.md` | Why RFM is the way it is. |
| `RFM_top_level_operational.md` | How documents are written: sections, formats, filenames and headers. |
