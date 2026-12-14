#!/usr/bin/env python3
"""Normalize a TCGToolWS card-data JSON into a CyberWS conversion worksheet.

Usage:
  python3 prepare_tcgtoolws.py mde-se45.json --out worksheet.json
  python3 prepare_tcgtoolws.py mde-se45.json --format md --out worksheet.md

This script does deterministic normalization only. It does NOT translate
natural-language effects into CardData code; it prepares the data for an LLM
using references/effect-dsl.md and references/tcgtoolws-json.md.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

TYPE_MAP = {"角色卡": "Character", "事件卡": "Event", "高潮卡": "Climax"}
COLOR_MAP = {
    "黄色": "Y", "黄": "Y",
    "红色": "R", "红": "R",
    "蓝色": "B", "蓝": "B",
    "绿色": "G", "绿": "G",
}
ICON_TRIGGER = {
    "choice": "Choice",
    "standby": "Standby",
    "salvage": "Door",
    "door": "Door",
    "gate": "Gate",
    "book": "Book",
    "draw": "Book",
    "bar": "Bar",
    "treasure": "Bar",
    "bag": "Bag",
    "stock": "Bag",
    "shot": "Shot",
    "wind": "Wind",
    "bounce": "Wind",
    "focus": "Focus",
    "recovery": "Recovery",
}
ICON_MACRO = {
    "choice": "*ChoiceClimax",
    "standby": "*StandbyClimax",
    "salvage": "*DoorClimax",
    "door": "*DoorClimax",
    "gate": "*GateClimax",
    "book": "*BookClimax",
    "draw": "*BookClimax",
    "bar": "*BarClimax",
    "treasure": "*BarClimax",
    "bag": "*BagClimax",
    "stock": "*BagClimax",
    "shot": "*ShotClimax",
    "wind": "*WindClimax",
    "bounce": "*WindClimax",
}
CUSTOM_TRIGGER_ICONS = {"recovery", "focus"}
UNKNOWN_ICON_NOTE = "unknown/new climax icon {icon}: check official CardData before mapping"


def clean_effect(value: str) -> str:
    value = re.sub(r"<br\s*/?>", "\n", value or "", flags=re.I)
    value = re.sub(
        r'<img[^>]*src="[^"]*/effect-icons/([^"]+)\.webp"[^>]*>',
        lambda m: f"[icon:{m.group(1)}]",
        value,
        flags=re.I,
    )
    value = re.sub(r"<[^>]+>", "", value)
    return html.unescape(value).replace("\u00a0", " ")


def as_list(value):
    if value in (None, "-", ""):
        return []
    if isinstance(value, list):
        return [str(v) for v in value if str(v) not in ("-", "")]
    return [str(value)]


def as_int(value):
    if value in (None, "-", ""):
        return None
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    try:
        return int(str(value).strip())
    except ValueError:
        return value


def extract_icons(effect: str):
    return re.findall(r"\[icon:([A-Za-z0-9_\-]+)\]", effect)


def extract_combo_names(effect: str):
    # Only parse lines whose own ability marker is 【CX联动】 near the start
    # (not text inside quotes such as "the 【CX联动】 of <card>"), then take the
    # quoted name directly linked to 高潮区. Never fall back to arbitrary quotes.
    names = []
    for line in effect.splitlines():
        s = line.strip()
        pos = s.find("【CX联动】")
        if pos < 0 or pos > 12:
            continue
        if any(ch in s[:pos] for ch in "「」『』《》"):
            continue
        tail = s[pos + len("【CX联动】"):]
        found = None
        for pat in (
            r"高潮区有\s*[「『]([^」』]+)[」』]",
            r"你的?\s*[「『]([^」』]+)[」』][^「」『』]{0,25}?(?:被)?(?:放置到|放置入|放入|移到)[^「」]{0,4}?高潮区",
            r"[「『]([^」』]+)[」』][^「」『』]{0,25}?(?:被)?(?:放置到|放置入|放入|移到)[^「」]{0,4}?高潮区",
            r"高潮区(?:的|里|内)?\s*(?:1张|一张)?\s*[「『]([^」』]+)[」』]",
        ):
            m = re.search(pat, tail)
            if m:
                found = m.group(1)
                break
        if found:
            names.append(found)
    return list(dict.fromkeys(names))


def extract_quoted_traits(effect: str):
    return [t for t in re.findall(r"《([^》]+)》", effect)]


def extract_backup(effect: str):
    m = re.search(r"助太刀\s*(\d+)\s*等级\s*(\d+)", effect)
    if not m:
        return None
    return {"power": int(m.group(1)), "level": int(m.group(2))}


def trigger_guess(type_en: str, icons, soul_count):
    if type_en == "Character":
        return "Soul" if (soul_count or 0) >= 1 else None
    if type_en == "Climax":
        for icon in (
            "choice", "standby", "salvage", "door", "gate", "book", "draw",
            "bar", "treasure", "bag", "stock", "shot", "wind", "bounce",
            "focus", "recovery",
        ):
            if icon in icons:
                return ICON_TRIGGER[icon]
        if (soul_count or 0) >= 2:
            return "DoubleSoul"
        if (soul_count or 0) == 1:
            return "Soul"
    return None


def suggest_macros(type_en: str, effect: str, icons, soul_count):
    out = []

    # Climax: only suggest self-contained icon macros when the permanent
    # +1000/+1 buff is present (or the macro itself has no such buff, e.g. standby).
    if type_en == "Climax":
        has_global_buff = bool(
            re.search(r"战斗力[+＋]1000", effect)
            and re.search(r"灵魂值[+＋]1", effect)
        )
        buff_icons = {
            "choice", "salvage", "door", "gate", "book", "draw",
            "bar", "treasure", "bag", "stock", "shot", "wind", "bounce",
        }
        for icon in icons:
            if icon in ICON_MACRO and (has_global_buff or icon not in buff_icons):
                out.append(ICON_MACRO[icon])
        if (
            not out
            and not any(icon in CUSTOM_TRIGGER_ICONS for icon in icons)
            and (soul_count or 0) >= 2
        ):
            out.append("*2SoulClimax")
        return list(dict.fromkeys(out))

    if "对手全部的角色" in effect and "再演" in effect:
        out.append("*GiveAllOpponentsEncore2")

    if (
        ("手牌中1张高潮卡放置到休息室" in effect or "手牌中的1张高潮卡放置到休息室" in effect)
        and ("休息室选择1张高潮卡返回手牌" in effect or "休息室选择1张高潮卡加入手牌" in effect)
    ):
        out.append("*ClimaxExchange")

    lines = effect.splitlines()
    for line in lines:
        # DropSearch: cost + OnPlay search must belong to the same clause/line.
        if (
            "自己的卡组找至多1张" in line
            and "加入手牌" in line
            and "角色卡" in line
            and "从手牌放置到舞台时" in line
            and re.search(r"手牌中?1张(?:卡)?放置到休息室|1张手牌放置到休息室", line)
        ):
            traits = extract_quoted_traits(line)
            if traits:
                out.append("*DropSearch(" + "|".join(dict.fromkeys(traits)) + ")")

    # Heal/stock-heal: require SELF clock wording; "opponent clock top to WR"
    # is not a heal and must not suggest *OptionalHeal.
    if (
        re.search(r"自己(?:的)?时计区顶(?:至多)?1张卡?(?:放置到|送入)休息室", effect)
        and "可以" in effect
        and not re.search(r"手牌1张(?:卡)?放置到休息室", effect)
    ):
        out.append("*OptionalHeal")
    for line in lines:
        # StockHealer must be the same ability line (discard hand cost + clock->stock).
        if (
            re.search(r"时计区顶(?:至多)?1张卡?(?:放置到|送入)库存区", line)
            and re.search(r"手牌[中里]?1张|1张手牌", line)
            and "休息室" in line
        ):
            out.append("*StockHealer")
    for line in lines:
        # Scry: only 2-way top/WR or top/bottom. 3-way "top/bottom/WR" needs explicit code.
        if re.search(r"看自己卡组(?:顶|上方)1张", line):
            has_bottom = ("卡组底" in line or "卡组下方" in line or "卡组下" in line)
            has_wr = "休息室" in line
            if has_bottom and not has_wr:
                out.append("*ScryToBottom")
            elif has_wr and not has_bottom:
                out.append("*Scry")
    if re.search(r"休息室(?:的|里)?高潮卡(?:在|有)?2张以下", effect) and "等级-1" in effect:
        out.append("*EarlyPlay2OrLessClimax")
    # OptionalDraw only if the draw is not inside a paid cost wrapper.
    for line in lines:
        if (
            "抽1张卡" in line
            and "可以" in line
            and "支付" not in line
            and "你选择自己的1张手牌" not in line
            and not re.search(r"抽了的话|这样做的话", line)
        ):
            out.append("*OptionalDraw")
    for line in lines:
        # Don't suggest Encore macro when Encore is a gained/quoted ability.
        if "『" in line or "获得以下能力" in line or "给予以下能力" in line:
            continue
        if re.search(r"再演\s*[\[［(（][^\]]{0,60}手牌", line):
            out.append("*HandEncore")
        if re.search(r"再演\s*[\[［(（][^\]]{0,60}卡组顶", line):
            out.append("*ClockEncore")

    return list(dict.fromkeys(out))


def convert_card(card_id: str, raw: dict):
    card_type = raw.get("type", "")
    type_en = TYPE_MAP.get(card_type, "Character")
    effect = clean_effect(raw.get("effect", ""))
    icons = list(dict.fromkeys(extract_icons(effect)))
    soul_count = as_int(raw.get("trigger_soul_count")) or 0
    traits = as_list(raw.get("trait"))
    all_cards = raw.get("all_cards") or []
    all_ids = [c.get("id") for c in all_cards if c.get("id")] or [card_id]
    # JSON top-level key is the canonical/base card ID. all_cards may list a
    # variant (S/R/SP) first, so do not blindly use all_ids[0] as the block ID.
    # Exception: when the key itself is absent from all_cards (only S/SP exist),
    # that remaining code is the card's real code.
    notes = []
    if card_id and card_id not in all_ids:
        canonical_id = all_ids[0]
        notes.append(
            f"JSON key '{card_id}' is absent from all_cards; the only real card code is "
            f"'{all_ids[0]}'; use it as the card block id"
        )
    else:
        canonical_id = card_id or all_ids[0]
        if all_ids[0] != canonical_id:
            notes.append(
                f"base card id is JSON key '{canonical_id}'; all_cards lists variant ids "
                f"{all_ids[:4]}; use base id for the card block unless variants are requested"
            )
    combo_names = extract_combo_names(effect)
    backup = extract_backup(effect)

    if raw.get("color") not in COLOR_MAP:
        notes.append(f"unknown color: {raw.get('color')!r}")
    if type_en == "Climax" and not icons and soul_count == 0:
        notes.append("climax has no icon and soul count 0: confirm trigger manually")
    if type_en == "Climax" and "standby" in icons and soul_count == 1:
        notes.append("standby climax with soul_count=1: do not add Trigger Soul; *StandbyClimax already defines it")
    if type_en == "Climax":
        has_buff = bool(re.search(r"战斗力[+＋]1000", effect) and re.search(r"灵魂值[+＋]1", effect))
        self_buff_icons = {
            "choice", "salvage", "door", "gate", "book", "draw",
            "bar", "treasure", "bag", "stock", "shot", "wind", "bounce",
        }
        for icon in icons:
            if icon in self_buff_icons and not has_buff:
                notes.append(
                    f"climax icon '{icon}' but JSON text has no permanent +1000/+1: "
                    f"do NOT use self-contained climax macro; write Color + Trigger "
                    f"{ICON_TRIGGER.get(icon, icon)} + explicit effects"
                )
    for icon in icons:
        if icon not in ICON_TRIGGER and icon not in ("soul",):
            notes.append(UNKNOWN_ICON_NOTE.format(icon=icon))
    for icon in icons:
        if icon in CUSTOM_TRIGGER_ICONS:
            name = ICON_TRIGGER[icon]
            notes.append(
                f"custom trigger icon '{name}': define CustomTriggerIcon {name} and "
                f"CustomTriggerEffect {name} {{ ... }} at the top of CardData, and use "
                f"Trigger {name}; do NOT map {icon} to *DoorClimax"
            )
        elif type_en != "Climax" and icon != "soul":
            notes.append(
                f"effect text references icon '{icon}' on a non-climax card: "
                f"this is NOT the card's own trigger; use HasTrigger/ConditionalTrigger condition if applicable"
            )

    suggested_traits = list(traits)
    if ("【LINK】" in effect or "【Link】" in effect) and "Link" not in suggested_traits:
        suggested_traits.append("Link")

    return {
        "id": canonical_id,
        "all_ids": all_ids,
        "type": type_en,
        "type_raw": card_type,
        "name": raw.get("name", ""),
        "color": COLOR_MAP.get(raw.get("color"), "?"),
        "color_raw": raw.get("color"),
        "level": as_int(raw.get("level")),
        "cost": as_int(raw.get("cost")),
        "power": as_int(raw.get("power")),
        "soul": as_int(raw.get("soul")),
        "traits": traits,
        "suggested_traits": suggested_traits,
        "trigger_soul_count": soul_count,
        "trigger_guess": trigger_guess(type_en, icons, soul_count),
        "icons": icons,
        "flags": {
            # Counter is an Event header only; character 【起】【反击】助太刀 uses Backup/Act_Backup.
            "counter": type_en == "Event" and "【反击】" in effect,
            "backup_text": "助太刀" in effect,
            "link": "【LINK】" in effect or "【Link】" in effect,
            "memory": "记忆" in effect or "MEMORY" in effect,
            "experience": "经验" in effect or "EXPERIENCE" in effect,
            "bond": "绊" in effect or "BOND" in effect,
            "combo": combo_names,
            "custom_triggers": [ICON_TRIGGER[i] for i in icons if i in CUSTOM_TRIGGER_ICONS],
        },
        "backup": backup,
        "suggested_macros": suggest_macros(type_en, effect, icons, soul_count),
        "effect_lines": [ln.strip() for ln in effect.splitlines() if ln.strip()],
        "notes": notes,
    }


def render_markdown(doc: dict):
    lines = [
        "# TCGToolWS conversion worksheet",
        "",
        f"Source: `{doc['source']}`",
        f"Cards: {len(doc['cards'])}",
        "",
    ]
    for c in doc["cards"]:
        lines += [
            f"## {c['id']} — {c['name']}",
            "",
            f"- type: `{c['type']}`",
            f"- color: `{c['color']}` ({c['color_raw']})",
            f"- level/cost/power/soul: `{c['level']}` / `{c['cost']}` / `{c['power']}` / `{c['soul']}`",
            f"- traits: `{', '.join(c['traits']) or '-'}`",
            f"- suggested_traits: `{', '.join(c['suggested_traits']) or '-'}`",
            f"- trigger_soul_count: `{c['trigger_soul_count']}` -> guess `{c['trigger_guess']}`",
            f"- icons: `{', '.join(c['icons']) or '-'}`",
            f"- flags: `{json.dumps(c['flags'], ensure_ascii=False)}`",
            f"- backup: `{json.dumps(c['backup'], ensure_ascii=False)}`",
            f"- suggested macros: `{', '.join(c['suggested_macros']) or '-'}`",
        ]
        if c["notes"]:
            lines.append("- notes:")
            lines += [f"  - {n}" for n in c["notes"]]
        lines += ["", "Effect lines:", "```text"]
        lines += c["effect_lines"]
        lines += ["```", ""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Normalize TCGToolWS card JSON for CyberWS conversion")
    ap.add_argument("input", help="TCGToolWS CardData JSON path")
    ap.add_argument("--out", help="Output path; default stdout")
    ap.add_argument("--format", choices=["json", "md"], default="json")
    args = ap.parse_args()

    path = Path(args.input)
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit("Input JSON must be an object keyed by card ID")

    cards = [convert_card(cid, raw) for cid, raw in data.items()]
    doc = {"source": str(path), "cards": cards}

    if args.format == "json":
        text = json.dumps(doc, ensure_ascii=False, indent=2)
    else:
        text = render_markdown(doc)

    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
        print(f"wrote {args.out}: {len(cards)} cards", file=sys.stderr)
    else:
        print(text)


if __name__ == "__main__":
    main()
