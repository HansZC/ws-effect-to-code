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
  - semantic lints (warning): opponent-zone destinations, UntilEndOfOpponentsTurn
    adjacency, ConditionalTrigger placement, unknown GainSpecialEffect flags,
    double-trigger + TimesPerTurn misuse, InMemory vs 记忆 condition,
    MoveToOpenPositionWithOpponent argument misuse, and Fusion with a
    marker-sourced replacement (use the §12.73 Exchange flow)

This is a heuristic checker, not a full parser. Exit code 1 means errors.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import deque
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

KNOWN_SPECIAL_EFFECTS = {
    "CannotSideAttack", "CannotFrontalAttack", "CannotAttack",
    "CannotAttackHigherLevel", "CannotStand", "CannotMove",
    "CannotReturnToHand", "CannotGoToMemory", "CannotBeChosen",
    "CannotUseEvents", "CannotUseBackup", "CannotUseEncore",
    "NoBackupInBattle", "NoBackupOnAttack", "NoEventsOnAttack",
    "CannotBeReversed", "CannotBeReversedByCost0", "FreeSideAttack",
    "IgnoreColorRequirement", "ReceiveNoDamageFromAutoEffects",
    "DoubleTrigger", "GreatPerformance", "CannotEncoreThis",
    "CanAttackBackstage", "CanAttackBackstageWhere",
    "DamageFromTheBottom",
}
SPECIAL_EFFECT_WITH_ARG = {"CanAttackBackstageWhere"}

OWN_ZONE_DESTINATIONS = {"Memory", "WaitingRoom", "Deck", "Stock", "Hand", "Clock"}

DURATION_MODIFIERS = {
    "GainPower", "LosePower", "GainSoul", "LoseSoul", "GainLevel", "LoseLevel",
    "GainEffect", "GainSpecialEffect", "DontStand", "IncreaseMaxHandSize",
    "ChangeCost", "ReduceAllAbilityCost",
}

INMEMORY_ZONE_PHRASES = (
    "思出区有此卡", "这张卡在思出区", "此卡在思出区",
    "思出区有这张卡", "回忆区有此卡", "回忆区有这张卡",
)

OPPONENT_TARGET_RE = re.compile(
    r"^(?:TargetBattleOpponent|TargetFacing|TargetLocation Opponent|"
    r"TargetTop Opponent|TargetBottom Opponent|TargetNthCardFromTop Opponent|"
    r"OpponentSearch)"
)
OWN_TARGET_RE = re.compile(
    r"^(?:TargetSelf|TargetOther|TargetLocation |TargetTop |TargetBottom |"
    r"TargetNthCardFromTop |SearchLocationForTargets |SearchDeck|SearchWaitingRoom)"
)


def target_origin(recent):
    """Return 'opp' or 'own' for the nearest target-setting line in recent history."""
    for line in reversed(recent):
        if OPPONENT_TARGET_RE.match(line):
            return "opp"
        if OWN_TARGET_RE.match(line):
            return "own"
    return None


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


TIMING_LABELS = ("Auto:", "Act:", "Cont:", "Effect:", "Act_Backup:", "HandAction")


def parse_macros(path: Path):
    macros = {}
    timingless = set()
    cur = None
    depth = 0
    timed = False
    for line in path.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
        m = re.match(r"\s*Define:\s*([A-Za-z0-9_]+)(?:\(([^)]*)\))?", line)
        if m:
            if cur is not None and not timed:
                timingless.add(cur)
            params = [p.strip() for p in (m.group(2) or "").split(",") if p.strip()]
            cur = m.group(1)
            macros[cur] = len(params)
            depth = 0
            timed = False
            continue
        if cur is None:
            continue
        stripped = strip_comment(line).strip()
        if depth == 0 and stripped.startswith(TIMING_LABELS):
            timed = True
        depth = max(0, depth + line.count("{") - line.count("}"))
    if cur is not None and not timed:
        timingless.add(cur)
    return macros, timingless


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
    macros, timingless = parse_macros(Path(args.common_effects)) if args.common_effects else (None, set())

    errors, warnings, infos = [], [], []
    block = None
    brace = 0
    cards = 0
    recent = deque(maxlen=12)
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
                     "brace": 0, "has_end": False, "texts": [], "inmemory": False,
                     "double": False, "times": False, "triggercheck": False,
                     "peek": False, "endpeek": False, "putrest": False,
                     "movecards": False, "movebottom": False, "exchange": False,
                     "targetclimax": False, "playclimax": False, "ifclimax": False,
                     "onspecific": False, "onclimax": False, "ontrigger": False,
                     "hastrigger": False}
            brace = 0
            cards += 1
            recent.clear()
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
            if block["double"] and block["times"] and not block["triggercheck"]:
                report("warning", idx,
                       f"{block['id']}: DoubleTrigger + TimesPerTurn without TriggerCheck; "
                       "use nested OnThisTriggerCheck + TriggerCheck for '执行2次的话'")
            if block["inmemory"] and any("记忆" in t for t in block["texts"]):
                joined = "\n".join(block["texts"])
                if not any(p in joined for p in INMEMORY_ZONE_PHRASES):
                    report("warning", idx,
                           f"{block['id']}: InMemory with '记忆' text but no '思出区有此卡' phrase; "
                           "'your memory has X' is a condition, not InMemory")
            if block["targetclimax"] and block["exchange"] and not block["playclimax"]:
                report("warning", idx,
                       f"{block['id']}: pulling a card into the climax zone via Exchange; "
                       "move the climax out with MoveCard then use PlayClimax (the only effect placement)")
            joined_text = "\n".join(block["texts"])
            if ("【CX联动】" in joined_text and "高潮区" in joined_text
                    and not (block["ifclimax"] or block["onspecific"] or block["onclimax"]
                             or block["ontrigger"] or block["hastrigger"])):
                report("warning", idx,
                       f"{block['id']}: CX联动 ability mentions 高潮区 but has no If Climax / "
                       "OnSpecificClimaxPlay / OnClimaxPlay+HasTrigger guard")
            if block["peek"] and not (block["endpeek"] or block["putrest"]
                                      or block["movecards"] or block["movebottom"]):
                report("warning", idx,
                       f"{block['id']}: Peek leaves cards in ScryArea; add EndPeek, "
                       "PutTheRestIntoTheWaitingRoom, or MoveCards/MoveCardToBottom")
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

        if line.startswith("Text "):
            block["texts"].append(line[5:].strip())
        if line.startswith("InMemory"):
            block["inmemory"] = True
        if line.startswith("TriggerCheck"):
            block["triggercheck"] = True
        if line.startswith("TimesPerTurn"):
            block["times"] = True
        if re.match(r"Peek(Top|Bottom)?\b", line):
            block["peek"] = True
        if line.startswith("EndPeek"):
            block["endpeek"] = True
        if line.startswith("PutTheRestIntoTheWaitingRoom"):
            block["putrest"] = True
        if line.startswith("MoveCards"):
            block["movecards"] = True
        if line.startswith("MoveCardToBottom"):
            block["movebottom"] = True
        if line.startswith("Exchange"):
            block["exchange"] = True
        if line.startswith("TargetLocation Climax"):
            block["targetclimax"] = True
        if line.startswith("PlayClimax"):
            block["playclimax"] = True
        if re.match(r"If\b.*\bClimax\b", line):
            block["ifclimax"] = True
        if line.startswith("OnSpecificClimaxPlay") or "Auto: OnSpecificClimaxPlay" in line:
            block["onspecific"] = True
        if "Auto: OnClimaxPlay" in line:
            block["onclimax"] = True
        if "Auto: OnTriggerCheck" in line:
            block["ontrigger"] = True
        if "HasTrigger" in line:
            block["hastrigger"] = True

        m = re.match(r"GainSpecialEffect\s+(\S+)", line)
        if m:
            eff = m.group(1)
            if eff == "DoubleTrigger":
                block["double"] = True
            if eff not in KNOWN_SPECIAL_EFFECTS:
                report("warning", idx,
                       f"unknown GainSpecialEffect flag: {eff} "
                       "(check the official/reference card table; e.g. DamageFromTheBottom)")

        if line.startswith("ConditionalTrigger") and brace > 0:
            report("warning", idx,
                   "ConditionalTrigger is a card-header field; to grant a trigger icon "
                   "to other cards use AddToOtherCardsTriggerIcon")

        if re.match(r"MoveToOpenPositionWithOpponent\s+\S", line):
            report("warning", idx,
                   "MoveToOpenPositionWithOpponent takes no arguments; remove the extra values")

        if line.startswith("UntilEndOfOpponentsTurn"):
            nxt = ""
            for j in range(idx, min(idx + 6, len(lines))):
                candidate = strip_comment(lines[j]).strip()
                if not candidate or candidate in ("{", "}"):
                    continue
                nxt = candidate
                break
            first = nxt.split()[0] if nxt else ""
            if first and first not in DURATION_MODIFIERS:
                report("warning", idx,
                       f"UntilEndOfOpponentsTurn is not immediately followed by a duration "
                       f"modification (found {first}); the 'until opponent's turn end' binding breaks")

        m = re.match(r"^(MoveCard|MoveCards|MoveCardToBottom)\s+(\S+)", line)
        if m:
            dest = m.group(2)
            if (dest in OWN_ZONE_DESTINATIONS or dest in ("BottomOfDeck", "BottomOfStock")) \
                    and target_origin(recent) == "opp":
                report("warning", idx,
                       f"{m.group(1)} {dest} moves an opponent-owned card into your zone; "
                       f"use Opponent{dest} (e.g. OpponentMemory/OpponentWaitingRoom/OpponentDeck)")

        if re.match(r"^Fusion\b", line):
            marker_set = False
            scry_detached = False
            for prev in recent:
                if re.match(r"^(?:TargetLocation Marker|TargetMarkersUnderTargets|"
                            r"SearchLocationForTargets Marker)\b", prev):
                    marker_set = True
                    scry_detached = False
                elif re.match(r"^MoveCards? ScryArea\b", prev):
                    scry_detached = True
            if marker_set and not scry_detached:
                report("warning", idx,
                       "Fusion with a marker-sourced replacement: detach the marker first "
                       "(MoveCard ScryArea) and use the Exchange flow instead "
                       "(effect-dsl.md §12.73)")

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
            pm = re.search(r"\bPlacedBy\s+(\S+)", timing_part)
            if pm and re.match(r"^(?:\d+Soul|\d+K\d+|Choice|Standby|Door|Gate|Book|Bar|Bag|Wind|Shot|Draw)Climax$",
                               pm.group(1)):
                report("warning", idx,
                       f"PlacedBy takes an engine placement tag or card name, not the macro name "
                       f"{pm.group(1)} (use the trigger icon, e.g. PlacedBy Standby)")

        if re.match(r"Choose\w*FromTargets\b", line):
            nxt = ""
            for j in range(idx, len(lines)):
                candidate = strip_comment(lines[j]).strip()
                if not candidate or candidate.split()[0] in ("Text", "TimesPerTurn", "Quick", "Slow"):
                    continue
                nxt = candidate
                break
            if nxt.startswith("}"):
                report("warning", idx,
                       "Choose...FromTargets is the last statement in its block: the choice has no "
                       "effect (player is asked to pick a card for nothing)")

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

        if brace == 0:
            m = re.match(r"\*([A-Za-z0-9_]+)", line)
            if m and m.group(1) in timingless:
                report("warning", idx,
                       f"timing-less macro *{m.group(1)} at card level never triggers; "
                       "put it inside an Auto:/Act: block (or use a timed macro such as *Healer)")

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

        recent.append(line)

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
