#!/usr/bin/env python3
"""Lightweight validator for CyberWS CardData.txt files.

Usage:
  python3 validate_carddata.py CardData.txt
  python3 validate_carddata.py CardData.txt --common-effects CommonEffects.txt

Checks:
  - card block starts/ends correctly
  - braces balanced per card
  - required Name / valid Color
  - unknown Auto timings (warning)
  - deprecated commands (warning)
  - If/Else followed by a block (warning)
  - macro existence and argument count when --common-effects is supplied

This is a heuristic checker, not a full parser. Exit code 1 means errors.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

KNOWN_TIMINGS = {
    # play / enter
    "OnPlay", "OnPlayedNormally", "PlacedBy", "PlacedByIf",
    "OnPlacedOnStageFromWaitingRoom", "OnPlacedOnStageFromMemory",
    "OnPlacedOnStageFromDeck", "OnPlacedOnStageFromClock",
    "OnPlacedOnStageFromLevel", "OnPlacedOnStageFromStock",
    "OnPlacedOnStageFromMarker",
    "OnOtherPlacedBy", "OnOtherPlacedOnStageFromHand",
    "OnOtherPlacedOnStageFromWaitingRoom", "OnOtherPlacedOnStageFromMemory",
    "OnOtherPlacedOnStageFromDeck", "OnOtherPlacedOnStageFromClock",
    "OnOtherPlacedOnStageFromLevel", "OnOtherPlacedOnStageFromStock",
    "OnOtherPlacedOnStageFromMarker", "OnOtherPlayedNormally",
    "OnOpponentPlacedOnStageFromHand", "OnOpponentPlacedOnStageFromWaitingRoom",
    "OnOpponentPlacedBy",
    "OnUseThisCardsBackup", "OnUseThisCardsAct", "OnUseThisCardsAuto",
    "OnUseAct", "OnUseBackup", "OnUseEvent", "OnUseEncore", "OnUseChange",
    "OnUseResonate", "OnUseAccelerate", "OnUseBrainstorm", "OnUseShift",
    "OnOpponentUseAct", "OnOpponentUseEvent", "OnOpponentUse",
    "OnBrainstormSuccess", "OnBrainstormFailure", "OnBrainstormPerCard",
    "OnOpponentBrainstormSuccess", "OnOpponentBrainstormFailure",
    "OnOpponentBrainstormPerCard",
    # leave / zone movement
    "OnSentFromStageToWaitingRoom", "OnOtherSentFromStageToWaitingRoom",
    "OnOpponentSentFromStageToWaitingRoom", "OnOpponentsCharacterSentFromStageToElsewhere",
    "OnLeaveStage", "OnOtherLeavesStage", "OnBecomeMarkerFromStage",
    "OnBecomeMarker", "OnSentFromStageToElsewhere",
    "OnOtherSentFromStageToElsewhere", "OnSentFromStageToClock",
    "OnOtherSentFromStageToClock", "OnSentFromMarkerToWaitingRoom",
    "OnOtherSentFromMarkerToWaitingRoom", "OnSentFromAToB",
    "OnCardSentFromAToB", "OnCardSentFromAToBByOwnEffect",
    "OnOpponentCardSentFromAToB", "OnOpponentCardSentFromAToBByOwnEffect",
    "OnCardSentFromClockToWaitingRoom", "OnOpponentCardSentFromClockToWaitingRoom",
    "OnCardSentFromHandToClock", "OnCardSentFromWaitingRoomToHand",
    "OnOpponentCardSentFromWaitingRoomToHand",
    "OnCardEntersClock", "OnCardEntersLevel", "OnCardEntersLocation",
    "OnCardMoves", "OnGainMarker", "OnGainMarkerFrom", "OnGainMarkerFromStage",
    "OnCardGainsMarker", "OnLoseMarker", "OnClimaxSentToWaitingRoom",
    "OnSpecificClimaxSentToWaitingRoom",
    # turn / phase
    "StartDrawPhase", "StartClockPhase", "StartMainPhase", "StartClimaxPhase",
    "StartAttackPhase", "StartEncoreStep", "StartEncorePhase", "StartMyEncoreStep",
    "StartMyEncorePhase", "StartOpponentDrawPhase", "StartOpponentClockPhase",
    "StartOpponentMainPhase", "StartOpponentClimaxPhase", "StartOpponentAttackPhase",
    "StartOpponentEncoreStep", "StartOpponentCounterStep", "StartMyCounterStep",
    "StartBattleStep", "EndOfTurn", "EndOfMyTurn", "EndOfOpponentsTurn",
    "OnRefresh", "OnOpponentRefresh", "OnLevelUp", "OnOpponentLevelUp",
    "OnDrawCard", "OnOpponentDrawCard", "OnClimaxPlay", "OnOpponentClimaxPlay",
    "OnSpecificClimaxPlay",
    # attack
    "OnAttack", "OnOtherAttacks", "OnOtherCharacterAttacks", "OnEndOfAttack",
    "OnEndOfOtherCharactersAttack", "OnFrontalAttack", "OnSideAttack", "OnDirectAttack",
    "OnFrontalAttacked", "OnSideAttacked", "OnAttacked", "OnOtherFrontalAttacked",
    "OnOtherAttacked", "OnFacingAttacks", "OnMiddleCharacterAttacks",
    "OnOpponentAttacks", "OnOpponentDirectAttacks", "OnOpponentSideAttacks",
    "OnEndOfOpponentsAttack", "OnEndOfBattleOpponentsAttack",
    # reverse / rest / stand
    "OnReversed", "OnReversedInBattle", "OnReverseOpponent", "OnOpponentReverse",
    "OnReverseOpponent_Conditional", "OnOtherReversed", "OnOtherReversedCardRested",
    "OnOtherOpponentReversed", "OnOpponentReversedCardRested",
    "OnAnyOpponentReversed", "OnOpponentRest", "OnRested",
    "OnRestedFromReversed", "OnRestedFromStanding", "OnStand",
    "OnOtherRest", "OnOtherStand", "OnRestedToPayActCost", "OnRestedToPayAutoCost",
    # damage / trigger / heal
    "OnDamageCancel", "OnDamageCanceled", "OnDamageNotCanceled", "OnReceiveDamage",
    "OnCancel", "OnOpponentReceiveDamage", "OnOpponentCancel",
    "OnDamageDealtByCharacterFacingThisCanceled",
    "OnDamageDealtByCharacterFacingThisNotCanceled",
    "OnHealToWaitingRoom", "OnOpponentHealToWaitingRoom",
    "OnTriggerCheck", "OnTriggerCheckClimax", "OnThisTriggerCheck",
    "OnOpponentTriggerCheck",
    # other
    "OnCustomEvent", "OnOpponentEffectResolves",
    "Encore", "Shift",
}

DEPRECATED = {
    "ChooseCharacter": "use ChooseCharacterFromTargets",
    "ChooseCharacters": "use ChooseCharactersFromTargets",
    "ChooseCard": "use ChooseCardsFromTargets",
    "ChooseCharacterOptional": "use ChooseCharacterFromTargets_Optional",
    "IfThatCard": "prefer IfTarget or IfOther",
}

TRIGGER_ICONS = {
    "Soul", "DoubleSoul", "Book", "Gate", "Door", "Bar", "Bag", "Wind",
    "Shot", "Standby", "Choice",
}


def strip_comment(line: str) -> str:
    # Only treat // as comment when not inside quotes; simple heuristic.
    out = []
    in_quote = False
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == '"':
            in_quote = not in_quote
        if not in_quote and ch == "/" and i + 1 < len(line) and line[i + 1] == "/":
            break
        out.append(ch)
        i += 1
    return "".join(out)


def parse_macros(path: Path):
    macros = {}
    for line in path.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
        m = re.match(r"\s*Define:\s*([A-Za-z0-9_]+)(?:\(([^)]*)\))?", line)
        if m:
            params = [p.strip() for p in (m.group(2) or "").split(",") if p.strip()]
            macros[m.group(1)] = len(params)
    return macros


def split_macro_args(raw: str):
    args, cur, depth = [], [], 0
    i = 0
    while i < len(raw):
        ch = raw[i]
        if ch == "\\" and i + 1 < len(raw):
            cur.append(raw[i:i + 2])
            i += 2
            continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
        if ch == "," and depth == 0:
            args.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        i += 1
    if "".join(cur).strip():
        args.append("".join(cur).strip())
    return args


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--common-effects")
    ap.add_argument("--strict-timings", action="store_true", help="treat unknown timings as errors")
    args = ap.parse_args()

    path = Path(args.file)
    lines = path.read_text(encoding="utf-8-sig", errors="ignore").splitlines()
    macros = parse_macros(Path(args.common_effects)) if args.common_effects else None

    errors, warnings, infos = [], [], []
    block = None
    brace = 0
    cards = 0
    custom_icons = set()
    custom_depth = 0
    custom_active = False

    for raw in lines:
        s = strip_comment(raw).strip()
        m = re.match(r"^CustomTriggerIcon\s+(\S+)", s)
        if m:
            custom_icons.add(m.group(1))

    def report(kind, line_no, msg):
        key = f"{path}:{line_no}: {msg}"
        {"error": errors, "warning": warnings, "info": infos}[kind].append(key)

    for idx, raw in enumerate(lines, 1):
        line = strip_comment(raw).strip()
        if not line:
            continue

        if block is None:
            if custom_active:
                custom_depth += line.count("{") - line.count("}")
                if custom_depth <= 0:
                    custom_active = False
                    custom_depth = 0
                continue
            if re.match(r"^CustomTriggerIcon\b", line) or re.match(r"^CustomTriggerSoul\b", line):
                continue
            if re.match(r"^CustomTriggerEffect\b", line):
                custom_active = True
                custom_depth = line.count("{") - line.count("}")
                if custom_depth <= 0 and "{" in line:
                    custom_active = False
                    custom_depth = 0
                continue

        m = re.match(r"^(Character|Event|Climax):\s*(\S+)\s*$", line)
        if m:
            if block is not None:
                report("error", idx, f"new card starts before EndCard ({block['id']})")
                if brace != 0:
                    report("error", idx, f"unbalanced braces in {block['id']}: {brace}")
            block = {"id": m.group(2), "type": m.group(1), "name": None, "color": None,
                     "brace": 0, "has_end": False}
            brace = 0
            cards += 1
            continue

        if block is None:
            if line not in ("", "}") and not custom_active:
                report("warning", idx, "content outside a card block")
            continue

        if line == "EndCard":
            block["has_end"] = True
            if brace != 0:
                report("error", idx, f"unbalanced braces in {block['id']}: {brace}")
            if not block["name"]:
                report("error", idx, f"{block['id']} has no Name")
            if block["color"] and block["color"] not in {"R", "Y", "B", "G"}:
                report("error", idx, f"{block['id']} has invalid Color {block['color']}")
            if block["name"] and ("_" in block["name"] or "|" in block["name"]):
                report("warning", idx, f"{block['id']} name contains _ or |: {block['name']}")
            block = None
            brace = 0
            continue

        for ch in line:
            if ch == "{":
                brace += 1
            elif ch == "}":
                brace -= 1
        if brace < 0:
            report("error", idx, f"closing brace without opener in {block['id']}")
            brace = 0

        if line.startswith("Name "):
            block["name"] = line[5:].strip()
        elif line.startswith("Color "):
            block["color"] = line[6:].strip()

        m = re.match(r"Auto:\s*(.+)$", line)
        if m:
            timing_part = m.group(1).strip()
            if re.match(r"^(?:Encore|EnCore)(?:\s|$)", timing_part):
                continue
            for timing in timing_part.split("|"):
                timing = timing.split()[0]
                if timing and timing not in KNOWN_TIMINGS:
                    kind = "error" if args.strict_timings else "warning"
                    report(kind, idx, f"unknown Auto timing: {timing}")

        m = re.match(r"Trigger\s+(\S+)", line)
        if m and m.group(1) not in TRIGGER_ICONS and m.group(1) not in custom_icons:
            report("warning", idx, f"unknown Trigger icon: {m.group(1)}")

        for word, suggestion in DEPRECATED.items():
            if re.search(rf"\b{re.escape(word)}\b", line):
                report("warning", idx, f"deprecated {word}: {suggestion}")

        if re.match(r"If\b", line):
            if not line.rstrip().endswith("{"):
                nxt = ""
                for j in range(idx, min(idx + 3, len(lines))):
                    candidate = strip_comment(lines[j]).strip()
                    if candidate:
                        nxt = candidate
                        break
                if nxt != "{":
                    report("warning", idx, f"If without following {{: {line[:80]}")
        if re.match(r"^Else\b", line):
            if not line.rstrip().endswith("{"):
                nxt = ""
                for j in range(idx, min(idx + 3, len(lines))):
                    candidate = strip_comment(lines[j]).strip()
                    if candidate:
                        nxt = candidate
                        break
                if nxt != "{":
                    report("warning", idx, "Else without following {")

        if macros is not None:
            for m in re.finditer(r"\*([A-Za-z0-9_]+)(?:\(([^)]*)\))?", line):
                name = m.group(1)
                if name not in macros:
                    report("warning", idx, f"unknown macro: *{name}")
                    continue
                expected = macros[name]
                got = len(split_macro_args(m.group(2) or "")) if m.group(2) is not None else 0
                if expected != got:
                    report("warning", idx, f"macro *{name} expects {expected} args, got {got}")

    if block is not None:
        report("error", len(lines), f"missing EndCard for {block['id']}")
    if brace != 0:
        report("error", len(lines), f"unbalanced braces at EOF: {brace}")

    for e in errors:
        print(e)
    for w in warnings:
        print(w)
    print(f"checked {cards} cards: {len(errors)} errors, {len(warnings)} warnings")
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
