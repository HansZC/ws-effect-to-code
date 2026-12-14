---
name: ws-effect-to-code
description: Convert TCGToolWS / Weiss Schwarz card JSON and Chinese card text into CyberWS CardData.txt effect code. Use when working with data/card-data/*.json from U-CLIMAX/TCGToolWS, mde-se45.json, or similar card-data JSON; when adding or fixing Weiss Schwarz card effects; when mapping Chinese card text to CyberWS DSL; or when validating CardData blocks for braces, costs, timings, macros, and deprecated commands.
---

# WS Effect Coder

## Overview

Turn TCGToolWS card JSON (or raw Chinese card text) into valid CyberWS `CardData.txt` blocks. The bundled guide is the DSL specification; the mapping reference explains how TCGToolWS fields and icons map to CyberWS.

## Workflow

1. **Identify the input**
   - TCGToolWS JSON (`data/card-data/*.json`): normalize first with `scripts/prepare_tcgtoolws.py`.
   - Raw Chinese/Japanese card text: start at `references/effect-dsl.md` section 11.
   - Existing `CardData.txt`: run the validator, then fix only reported/cross-checked issues.

2. **Normalize the JSON**
   ```bash
   python3 scripts/prepare_tcgtoolws.py /path/to/mde-se45.json --out /tmp/ws_worksheet.json
   # or human-readable:
   python3 scripts/prepare_tcgtoolws.py /path/to/mde-se45.json --format md --out /tmp/ws_worksheet.md
   ```
   The worksheet gives: mapped type/color, traits, trigger guess, icons, flags, backup, suggested macros, and cleaned effect lines.

3. **Translate each card**
   - Read `references/tcgtoolws-json.md` for field/icon mapping.
   - Read `references/effect-dsl.md` sections 11–13 for the ten-step method and pattern templates.
   - Build one block: `Character:`/`Event:`/`Climax:` … `EndCard`.
   - Put the card's `Text` after its effect; use `EffectText` when the same effect is reused under multiple conditions.

4. **Validate**
   ```bash
   python3 scripts/validate_carddata.py /path/to/CardData.txt \
     --common-effects "/path/to/CommonEffects(汉化).txt"
   ```
   Fix all errors; review warnings (unknown timing, deprecated commands, macro arg count).

5. **Cross-check**
   - If an existing CyberWS `CardData.txt` exists, compare name, trigger, cost, power, soul, and effect intent.
   - TCGToolWS names can be newer/more accurate than old CardData; confirm before overwriting.

## Input: TCGToolWS JSON

Key fields:

```json
{
  "name": "...",
  "type": "角色卡 | 事件卡 | 高潮卡",
  "level": 0, "power": 500, "cost": 0,
  "trait": ["..."], "color": "黄色 | 红色 | 蓝色 | 绿色",
  "soul": 1,
  "effect": "【自】...<br>...<img src=\"/effect-icons/choice.webp\">...",
  "all_cards": [{"id": "MDE/SE45-01", "rarity": "N"}],
  "trigger_soul_count": 0
}
```

Mapping rules:

| JSON | CardData |
|---|---|
| `type` 角色卡/事件卡/高潮卡 | `Character:` / `Event:` / `Climax:` |
| `all_cards[0].id` | 卡号 |
| `all_cards[1..]` | optional `Clone`/`Image` |
| `color` 黄色/红色/蓝色/绿色 | `Y` / `R` / `B` / `G` |
| `level`/`cost`/`power`/`soul` | same; `"-"` omit |
| `trait` | `Trait1`/`Trait2`/`Trait3`; add `Trait1 Link` when `【LINK】` is present |
| `trigger_soul_count` (character) | `1` → `Trigger Soul`; `0` → omit |
| `trigger_soul_count` (climax) | do not map directly; use icon |
| `effect` `<br>` | split into clauses |
| `<img src="/effect-icons/X.webp">` | icon mapping below |
| `【LINK】` | `Trait1 Link` + `Text` |
| `【CX联动】` | `Combo <climax name>` + `If Climax ...` |
| `【反击】` | `Counter` on event |
| `助太刀N 等级M` | `Backup N` or `Act_Backup` + `ActivationRequirement` |

Climax icons:

| JSON | CardData |
|---|---|
| `choice` | `*ChoiceClimax` |
| `standby` | `*StandbyClimax` |
| `salvage` | `*DoorClimax` |
| `soul` + count 2 | `*2SoulClimax` |
| `gate`/`book`/`bar`/`bag`/`shot`/`wind` | corresponding `*...Climax` |

> Do not add `Trigger Soul` to a `standby` climax merely because `trigger_soul_count=1`; `*StandbyClimax` already defines the trigger.

## Quick syntax rules

- Block: `Character: ID` … `EndCard`.
- Effect kinds: `Cont:` / `Auto:` / `Act:` / `Effect:` / `Act_Backup:` / `HandAction`.
- `PayCost` is optional; `ForcePayCost` is forced.
- `&&` = AND; `&&&` = high-priority AND / PayCost separator; `||` = OR; `|` = list OR.
- `IfTarget` checks the first target; `IfOther` checks the triggering card; avoid deprecated `IfThatCard`.
- `TargetLocation`/`TargetTop`/`TargetBottom` → `NarrowTargets` → `ChooseCharacterFromTargets` (or `_Optional` / `ChooseCharactersFromTargets`).
- `SearchLocationForTargets` does **not** reveal or shuffle; `SearchDeck` does.
- `Reveal` returns cards; `RevealTargets` does not.
- `Peek` moves cards to ScryArea; `EndPeek` returns them; `PutTheRestIntoTheWaitingRoom` discards them.
- `Text` is display-only; the code is authoritative.
- `Requirement` before an effect; `ActivationRequirement`, `InMemory`, `Alarm`, `Quick`, `Slow`, `TimesPerTurn` after it.
- `Army` = unlimited copies of the same name, not a combat keyword.
- `PlaceOnStage [EmptySlot] [AllowCenter] [AllowBackstage] [Rested]`.
- `Act_Backup: N` — N is the stock cost; power is in `GainPower`.

## MCP server

`mcp_server.py` exposes this skill over MCP stdio (newline-delimited JSON-RPC 2.0, stdlib only):

| Tool | Purpose |
|---|---|
| `prepare_tcgtoolws` | normalize a TCGToolWS JSON into a worksheet |
| `get_card_worksheet` | inspect one card ID |
| `validate_carddata` | validate a CardData.txt file |
| `validate_carddata_snippet` | validate a text snippet |
| `lookup_syntax` | search the DSL guide |
| `list_guide_sections` | list guide headings |
| `get_guide_section` | read one guide section |
| `get_mapping` | read the TCGToolWS mapping reference |

Run directly:

```bash
python3 mcp_server.py
```

The repository includes `.mcp.json` at its root:

```json
{
  "mcpServers": {
    "ws-effect-to-code": {
      "type": "stdio",
      "command": "python3",
      "args": ["${workspaceFolder}/mcp_server.py"]
    }
  }
}
```

Restart the MCP client/session after adding it.

## Scripts

- `scripts/prepare_tcgtoolws.py` — deterministic JSON normalization; outputs JSON or Markdown worksheet. Does not translate effects.
- `scripts/validate_carddata.py` — heuristic validator; checks blocks, braces, names/colors, timings, deprecated commands, macro existence/arg count.

## References

- `references/effect-dsl.md` — full CyberWS effect DSL guide (schemas, timings, costs, conditions, targets, actions, macros, templates, examples, validation checklist).
- `references/tcgtoolws-json.md` — TCGToolWS → CyberWS field/icon mapping, pipeline, known differences.
- `assets/mde-se45_from_json_sample.txt` — six-card conversion sample.

Targeted lookup in the large DSL reference:

```bash
grep -n "^## " references/effect-dsl.md            # list sections
grep -n "&&&\|PayCost\|PlaceOnStage" references/effect-dsl.md
grep -n "Define:\|\*[A-Za-z].*(" references/effect-dsl.md
grep -n "校验\|checklist" references/effect-dsl.md
```

Key sections: 4 timings, 5 costs, 6 conditions, 7 targets, 8 actions, 10 macros, 11 workflow, 12 templates, 13 examples, 14 checklist, 19 TCGToolWS JSON.

## Definition of done

- `validate_carddata.py` reports 0 errors.
- Every effect has its `Text` directly after it.
- No deprecated `ChooseCharacter`/`ChooseCharacters`/`ChooseCard`/`IfThatCard`.
- Trigger, Combo, Link, Backup, Counter, Memory/Experience are derived from the JSON text/icons, not guessed silently.
- Complex cards (`Repeat`, `SaveTargets`, `RememberSlot`, `ScheduleEffect`, `MultipleChoiceQuestion`, `GainEffect`) are manually reviewed.
- JSON names are preserved; differences from old CardData are reported, not silently overwritten.

## Pitfalls

- `trigger_soul_count` is not a CyberWS `Trigger` field.
- `salvage` is CyberWS `Door`, not a CyberWS trigger name.
- `all_cards` may contain alternate IDs; choose the main ID unless the target card pool needs variants.
- Three promo cards (e.g. `MDE/SE45-P01`–`P03`) may be missing from the JSON.
- Effect text is natural language; a deterministic script cannot fully translate it. Use the guide and review complex cards.
