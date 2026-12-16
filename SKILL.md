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
     --common-effects assets/CommonEffects.txt
   ```
   Fix all errors; review warnings (unknown timing, deprecated commands, macro arg count).

5. **Cross-check**
   - If an existing CyberWS `CardData.txt` exists, compare name, trigger, cost, power, soul, and effect intent.
   - **Local reference data (last resort only):** the user normally asks for cards that do not exist locally yet, so do **not** try to find the same card/set under `<CyberWS install>/Weiss Schwarz_Data/StreamingAssets/Cards/**/CardData.txt` — that lookup will usually fail. Only when the bundled guide truly cannot guarantee the writing and the user strongly requires one-shot correctness may you, as a last resort, scan existing CardData for **similar effects** and how they are implemented; keep it brief and time-boxed so it doesn't turn into a long search. Prefer honestly telling the user which information is missing — they are glad to help.
   - **Arbitration rule:** effect semantics and card text come from the JSON (原始效果描述以 JSON 为准). Use the official CyberWS card table to supply working command names/mechanics that the bundled guide may not list (e.g. `Fusion`, `TriggerCheck`, `SelectableWithTriggerIcon`, `DamageFromTheBottom`). If the two conflict on **card header data** (name, power, soul, count, card ID), report every conflict explicitly and follow the target card table's values when the task requires game-identical data; never silently copy either side, and never discard a JSON-described effect just because the guide lacks a command.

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
| JSON top-level key (base ID) | 卡号（`all_cards` 里可能把 `...S`/`...R`/`...SP` 异画列在第一位，不要用异画 ID 作为卡块 ID；**例外**：顶层键本身不在 `all_cards` 中时——例如只有 `125S/126S/127S`——用实际存在的那个卡号） |
| `all_cards[1..]` | optional `Clone`/`Image`/variant metadata |
| `color` 黄色/红色/蓝色/绿色 | `Y` / `R` / `B` / `G` |
| `level`/`cost`/`power`/`soul` | same; `"-"` omit |
| `trait` | `Trait1`/`Trait2`/`Trait3`; add `Trait1 Link` when `【LINK】` is present |
| `trigger_soul_count` (character) | `1` → `Trigger Soul`; `0` → omit |
| `trigger_soul_count` (climax) | do not map directly; use icon |
| `effect` `<br>` | split into clauses |
| `<img src="/effect-icons/X.webp">` | icon mapping below |
| `【LINK】` | `Trait1 Link` + `Text` |
| `【CX联动】` | `Combo <climax name>` (multiple names: `Combo A\|B`) + `Auto: OnSpecificClimaxPlay <climax name>` (preferred); if the ability also triggers on 攻击时/结束时/战斗对手倒置时, use that timing + `If Climax <name>`; **if the ability selects/swaps a named climax from the climax zone but the text does not literally say 高潮区有, still add `If Climax A\|B` as the combo guard**; if the text only discards a named climax from hand as cost, use the actual timing + cost instead of forcing `If Climax` |
| `【反击】` | `Counter` on event (character backup uses `Backup N` / `Act_Backup`, never `Counter`) |
| `变身` / `CHANGE` | `Auto: <timing>` + `PayCost SendSelf Hand/WaitingRoom` + `SearchLocationForTargets ...` + `Change`; replacement sourced from **this card's own markers** (“从此卡的指示物或休息室选择1张…”) must not use `Fusion` — use the `MoveCard ScryArea` + `Exchange` flow (§12.73) |
| `SHIFT` | `Auto: Shift { If Compare MyLevel N OrMore { Shift } }` or `*ClockShift(LEVEL,COLOR)` (different from 变身/CHANGE) |
| `搭乘` | `Act: MarkerSelfUnderOther NameEquals <其他角色卡名> { ... }`（官方也见 `MarkerSelfUnderOther_FaceUp`；把此卡表侧放到指定己方角色下方作为标记并执行效果） |
| “此卡的战斗中，对手不能使用事件/助太刀” | `GainSpecialEffect NoEventsOnAttack` / `NoBackupOnAttack`（放在 `Cont: GiveSelf` / `GainEffect` 内）；不是己方限制用 `CannotUseEvents`/`CannotUseBackup` |
| 无永续 +1000/+1 的图标高潮 | 不要用 `*BookClimax` 等自带永续加成的宏；写 `Color X` + `Trigger <Icon>` + 显式 `Auto: OnPlay`/`Cont` |
| “你的触发标记为<X>的高潮放置到高潮区时” | `Auto: OnClimaxPlay { TargetOther; IfOther HasTrigger <Icon> { ... } }`（`TargetOther` 可取可省） |
| “你的触发标记为<X>的高潮触发时” | `Auto: OnTriggerCheck { IfOther HasTrigger <Icon> { ... } }`（或 `OnTriggerCheckClimax` + `IfOther HasTrigger <Icon>`） |
| 高潮进场效果 | 高潮卡的 `Auto: OnPlay` 表示“此卡从手牌放置到高潮区时” |
| 所有区域此卡获得触发标记 X | header `ConditionalTrigger <Icon> <condition>` e.g. `ConditionalTrigger Choice LocationContains Climax 1 HasTrigger Choice` |
| 角色/战斗对手不能再演 | `GainSpecialEffect CannotEncoreThis` (single-card; not player-level `BlockEncore`/`BlockOpponentEncore`) |
| 此卡可以攻击对手后列角色 | `GainSpecialEffect CanAttackBackstage` |
| 特殊费用助太刀 | `Backup N` + `Auto: OnUseThisCardsBackup` + `Quick`/`ActivationRequirement` (or full `Act_Backup`) |
| `助太刀N 等级M` | `Backup N` or `Act_Backup` + `ActivationRequirement` |
| `记忆` | three cases: “思出区有**此卡**” → `InMemory` suffix; “your memory has X/cards” as a condition → `LocationContains Memory`/`CardsInMemory` (no suffix); “while this card is in memory grant others” → `Cont: Memory` |
| 伤害从卡组底处理 | `Cont: GiveSelf { GainSpecialEffect DamageFromTheBottom }` |
| 对手的卡移动 | destination carries `Opponent*` (`OpponentMemory`/`OpponentWaitingRoom`/`OpponentDeck`/`BottomOfOpponentDeck`) |
| 其他卡获得触发图标 | `Cont: GiveSelf { TargetLocation Climax; IfTarget HasTrigger <Icon> { AddToOtherCardsTriggerIcon <Icon> NameEquals <card> } }` |
| 扩展触发图标可选范围 | `Cont: GiveWaitingRoom { If NameEquals <card> { SelectableWithTriggerIcon Door } }` |
| 融合 / 此卡作为指示物 | `Fusion`（放置到原位置 + 此卡作为指示物；replacement source must be a normal card — if it is a marker under this card, use §12.73）；通用自身作标记用 `SaveTargets → TargetSelf → MarkerTargetsUnderSavedTarget_FaceUp` |
| “执行2次触发判定，执行2次的话……” | nested `OnThisTriggerCheck` + `TriggerCheck`（§12.65），不是 `DoubleTrigger + TimesPerTurn` |
| `经验` | `Compare Experience N ...` or `Cont: LevelGiveAllYourCards` + `InLevel` for an experience card |
| `绊` | `With BOND` condition / `Bond <name>` action — BOND is a marker, not a trait |
| 0 费手牌使用（弃指定卡） | `HandAction Send 1 WaitingRoom NameEquals <卡名> { TargetSelf; PlaceOnStage ... }` + `ActivationRequirement` |
| 跨效果记住选择 | `RememberTargets` + later `TargetRemembered` / `RememberedByThisCard` (not `SaveTargets`) |
| “通过待机图标的效果放置到舞台时” | `Auto: OnPlay\|PlacedBy Standby` — `PlacedBy` 实参是引擎标记名 `Standby`（触发图标名），不是宏名 `StandbyClimax`；其他角色 `OnOtherPlacedBy Standby`，对手 `OnOpponentPlacedBy Standby` |
| 合体 [己方舞台1个「X」正面朝上放到此卡下作指示物] … 检索「Y」放到此卡原位置、此卡与全部指示物放到「Y」下方 … 卡组洗切 | 费用 `Act: MarkerOtherUnderThis_FaceUp 1 NameEquals X`（或裸 `MarkerOtherUnderThis 1 NameEquals X` + 块首 `TargetLocation Marker; FlipFaceUp`）；`SearchLocationForTargets Deck 0 1 NameEquals Y; If HasTarget { Fusion; ... }`；`ShuffleLocation Deck` 放在 `If` 外 |
| 从休息室选择至多N张「X」按喜欢的顺序放到卡组底 | `SearchLocationForTargets WaitingRoom 0 N NameEquals X; MoveCardToBottom Deck; Reorder`（`Reorder` 必写，可加 `If Compare TargetCount 2 OrMore` 保护） |

Climax icons:

| JSON | CardData |
|---|---|
| `choice` | `*ChoiceClimax` |
| `standby` | `*StandbyClimax` |
| `salvage` | `*DoorClimax` |
| `soul` + count 2 | `*2SoulClimax` |
| `gate` | `*GateClimax` |
| `draw` or `book` | `*BookClimax` |
| `treasure` or `bar` | `*BarClimax` |
| `stock` or `bag` | `*BagClimax` |
| `bounce` or `wind` | `*WindClimax` |
| `shot` | `*ShotClimax` |
| `recovery` | `Trigger Recovery` + file-level `CustomTriggerIcon Recovery` / `CustomTriggerEffect Recovery { ... }` — **never** `*DoorClimax` |
| `focus` | `Trigger Focus` + file-level `CustomTriggerIcon Focus` / `CustomTriggerEffect Focus { ... }` |

> Do not add `Trigger Soul` to a `standby` climax merely because `trigger_soul_count=1`; `*StandbyClimax` already defines the trigger. Custom triggers (`recovery`, `focus`) need file-level definitions before the first card; see `references/effect-dsl.md` section 3.5.
>
> Color: climax macros such as `*ChoiceClimax`, `*StandbyClimax`, `*DoorClimax`, `*GateClimax`, `*BarClimax`, `*BookClimax`, `*BagClimax`, `*WindClimax`, `*ShotClimax` set their own color in CommonEffects; official CardData usually omits `Color` for these. `*2SoulClimax` / `*1K1Climax` do not set color, so keep `Color`. When a custom trigger (`Recovery`/`Focus`) is used, write `Color` explicitly if the card has one.
>
> **Climax macro caveat:** icon macros like `*BookClimax` bundle `Cont: GiveAll { GainPower 1000; GainSoul 1 }` in addition to the trigger. If the JSON text of a climax card does **not** contain the permanent `【永】全部角色战斗力+1000，灵魂值+1` line (only a trigger reminder and/or an on-play effect), do **not** use the self-contained macro; write `Color X`, `Trigger <Icon>`, and the explicit `Auto: OnPlay`/`Cont` effects (see W141-113/114).

## Quick syntax rules

- Block: `Character: ID` … `EndCard`.
- Effect kinds: `Cont:` / `Auto:` / `Act:` / `Effect:` / `Act_Backup:` / `HandAction`.
- `PayCost` is optional; `ForcePayCost` is forced.
- `&&` = AND; `&&&` = high-priority AND / PayCost separator; `||` = OR; `|` = list OR.
- `IfTarget` checks the first target; `IfOther` checks the triggering card; `IfOwner` checks from the cont source card; `MyCard` checks ownership; avoid deprecated `IfThatCard`.
- `TargetLocation`/`TargetTop`/`TargetBottom` → `NarrowTargets` → `ChooseCharacterFromTargets` (or `_Optional` / `ChooseCharactersFromTargets`).
- `SearchLocationForTargets` does **not** reveal or shuffle; `SearchDeck` does.
- `Reveal` returns cards; `RevealTargets` does not.
- `Peek` moves cards to ScryArea; `EndPeek` returns them; `PutTheRestIntoTheWaitingRoom` discards them.
- 「看」用 `Peek`（私有）；「公开/展示」才用 `RevealUpTo`（公开全部）。
- 「选择1张」= `1 1` / 强制 `ChooseCharacterFromTargets`；「选择至多1张」= `0 1` / `_Optional`。
- `Text` is display-only; the code is authoritative.
- `Requirement` before an effect; `ActivationRequirement`, `InMemory`, `Alarm`, `InLevel`, `Quick`, `Slow`, `TimesPerTurn` after it.
- `Army` = unlimited copies of the same name, not a combat keyword.
- `PlaceOnStage [EmptySlot] [AllowCenter] [AllowBackstage] [Rested]`.
- `Act_Backup: N` — N is the stock cost; power is in `GainPower`. The `Backup N` header uses the card's own `Cost` as stock cost (`Cost 0` backups pay 0 stock).
- Moving an **opponent-owned** card: the destination must carry `Opponent*` (`OpponentMemory`, `OpponentWaitingRoom`, `OpponentDeck`, `OpponentStock`, `OpponentClock`, `BottomOfOpponentDeck`). `MoveCard Memory` on an opponent's card puts it into *your* memory.
- `MoveToOpenPositionWithOpponent` takes **no arguments**; `MoveToOpenPosition` takes `[AllowCenter] [AllowBackstage]`.
- `UntilEndOfOpponentsTurn` must be immediately followed by the modification it extends; do not insert `TargetSelf`/`TargetLocation`/`Choose...` between them.
- Location granularity: `Stage`, `CenterStage`, `MiddleCenterStage`, `LeftCenterStage`, `RightCenterStage`, `Backstage`, `LeftBackStage`, `RightBackStage`, and `Opponent*` prefixes; `Marker`, `Level`, `Memory`, `Clock`, `Stock`, `ScryArea` are valid locations too.
- Official commands beyond the bundled macro list (use them instead of deleting an effect): `DamageFromTheBottom`, `Fusion`, `TriggerCheck`, `SelectableWithTriggerIcon`, `AddToOtherCardsTriggerIcon`, `AddSelfToTargets`, `RemoveCurrentFromSavedTargets`, `BottomOfOpponentDeck`, `MoveCard BottomOfDeck/BottomOfStock`, `GainEffectUntil`, `ScheduleEffect`/`TriggerCustomEvent`, `View`.

## High-risk patterns to verify (from real conversions)

- **Battle opponent reversed:** `OnReverseOpponent` / `OnOpponentReverse` (= this card's battle opponent becomes reversed). `OnReversed` = **this card** becomes reversed. Do not mix them.
- **CX combo:** header `Combo <name>` + `Auto: OnSpecificClimaxPlay <name>` (preferred); if the same ability also depends on attack/end-of-attack/opponent-reverse timing, use `Auto: OnAttack` / `OnEndOfAttack` / `OnReverseOpponent` + `If Climax <name>`. `Auto: OnClimaxPlay` + `If Climax <name>` also exists. If the ability picks/swaps a named climax in the climax zone, add `If Climax A\|B` even when the text omits 高潮区有; `Combo` is display metadata and does not replace the guard.
- **Climax-zone swap:** never use `Exchange` to pull a card from deck/waiting room into the climax zone. Move the existing climax out with `TargetLocation Climax; MoveCard Deck/WaitingRoom`, then restore the searched card with `PushTargets/PopTargets` and place it with `PlayClimax` — the only effect-based climax placement (`§12.71`).
- **Attack-count cap:** `TargetLocation Stage; GainEffect { Cont: GiveAll { If Compare AttacksThisTurn 3 OrMore { GainSpecialEffect CannotAttack } } }` (after placing, if “cannot attack 4th time”).
- **Level-gated gained Act/Auto:** `Cont: GiveSelf { If Compare MyLevel 2 OrMore { GainEffect { Act: ... } } }`, not `ActivationRequirement Compare MyLevel ...` on the card's own Act (that changes usable window instead of granting ability).
- **Specific trigger icon check:** `Auto: OnTriggerCheck { IfOther IsClimax && HasTrigger Gate { ... } }`; `OnTriggerCheckClimax` is only “trigger check reveals any climax”.
- **“All those milled/revealed cards satisfy X”:** after `Mill N`/`RevealUpTo Deck N`, use `NarrowTargets <cond>` + `If Compare TargetCount N OrMore` (or `Exactly`).
- **Exact zone count:** `TargetLocation Memory; NarrowTargets NameEquals X; If Compare TargetCount 1 Exactly { ... }`; don't rely on `LocationContains ... &&& LocationContainsOrLess` when exact count is needed.
- **Put selected card on this card's old position:** either `SearchLocationForTargets ...; If HasTarget { Change }` (CHANGE-style) or `TargetSelf; RememberSlot; ...; PlaceOnRememberedSlot` (does not trigger Change; use when text says just “original position” and source left).
- **Recovery icon:** `Trigger Recovery` + top-of-file `CustomTriggerIcon Recovery` / `CustomTriggerEffect Recovery { ... }`; not `*DoorClimax`.
- **Marker under self:** canonical pattern `TargetSelf; SaveTargets; SearchLocationForTargets WaitingRoom 0 1 NameEquals <name>; If HasTarget { Reveal; MarkerTargetsUnderSavedTarget_FaceUp }`.
- **Memory:** `InMemory` suffix is only for Auto/Act triggered in memory (“思出区有此卡”). "While this card is in memory, grant effects" uses `Cont: Memory { If MyCard && ... { GainEffect { ... } } }`. "This card in memory itself gets..." uses `Cont: GiveSelfInMemory` / `Cont: GiveSelfEverywhere`. “Your memory has X” as a condition uses `If LocationContains Memory N ...` / `Compare CardsInMemory` **without** `InMemory`.
- **Experience card:** `Cont: LevelGiveAllYourCards { ... }` + `InLevel` suffix.
- **Bond:** `With BOND` / `Bond <name>`; never `HasTrait 絆`.
- **Remember across effects:** `RememberTargets` → `TargetRemembered` / `RememberedByThisCard`, not `SaveTargets`.
- **HandAction:** `HandAction Send 1 WaitingRoom NameEquals <card> { TargetSelf; PlaceOnStage ... }` + `ActivationRequirement`, not `GainEffect`.
- **Double trigger with follow-up:** plain “执行 2 次触发判定” = `GainSpecialEffect DoubleTrigger`. “执行 2 次的话，……” must use the nested `TriggerCheck` pattern: `GainEffect { Auto: OnThisTriggerCheck { GainEffect { Auto: OnThisTriggerCheck { ... } TimesPerTurn 1 Quick } TriggerCheck } TimesPerTurn 1 Quick }`. Do **not** use `DoubleTrigger + OnThisTriggerCheck + TimesPerTurn` — `TimesPerTurn` is per turn, so the follow-up fires only on the turn's first attack instead of after the second check (`references/effect-dsl.md` §12.65).
- **“记忆” vs `InMemory`:** “记忆” can be a condition (“your memory has X/cards”) or the zone keyword (“this card is in memory”). Only “思出区有**此卡**” gets the `InMemory` suffix; “your memory has 「X」/has cards” while the ability triggers from the stage uses `If LocationContains Memory N ...`/`Compare CardsInMemory` **without** `InMemory` (`§9.1`).
- **Opponent-owned destinations:** any `MoveCard`/`MoveCardToBottom` moving an opponent's card needs `OpponentMemory`/`OpponentWaitingRoom`/`OpponentDeck`/`OpponentStock`/`OpponentClock`/`BottomOfOpponentDeck`; plain `Memory`/`WaitingRoom`/`Deck` sends it to your zone.
- **Grant trigger icon to other cards:** `Cont: GiveSelf { TargetLocation Climax; IfTarget HasTrigger Choice { AddToOtherCardsTriggerIcon Choice NameEquals <card> } }`; the card-header `ConditionalTrigger` only gives the icon to this card itself (`§12.66`).
- **Extend a trigger icon's selectable range:** `Cont: GiveWaitingRoom { If NameEquals <card> { SelectableWithTriggerIcon Door } }` for “your [salvage] effect can choose 「X」” (`§12.67`).
- **Damage from the bottom of the deck:** `Cont: GiveSelf { GainSpecialEffect DamageFromTheBottom }`; the official flag is `DamageFromTheBottom`, not a self-invented name, and not Text-only (`§12.68`).
- **Fusion / old card becomes a marker:** “place the chosen card at this card's position, then this card face-up under it as a marker” uses `Fusion` when the replacement card is a normal card (hand/deck/waiting room); for a generic self-as-marker use `SaveTargets → TargetSelf → MarkerTargetsUnderSavedTarget_FaceUp` (`§12.69`). **If the replacement card is currently a marker under this card** (“从此卡的指示物或休息室选择1张…” 变身), do **not** use `Fusion`: first `MoveCard ScryArea` to detach the marker, then `SaveTargets → AddSelfToTargets → Exchange → TargetSelf → MarkerTargetsUnderSavedTarget_FaceUp → LoadTargets → Rest` (`§12.73`, official SPY/S106-079).
- **Preserve every qualifier:** “其他《A》或《B》的角色被正面攻击时”/“《A》或《B》的角色攻击时” must add `IfTarget`/`IfOther HasTrait A\|B`; “高潮区的「X」” costs need `If Climax X` (or `Combo` + guard); “选择1张” is mandatory (`1 1`). Simplifying into `TargetOther`/`OnOtherAttacks`/`SendClimax` must not drop these filters (`§12.64`).
- **Temporary ability for the turn placed:** official tables often write `Auto: OnPlay { GainEffect { Auto: OnAttack { ... } } }` (or `If PlayedThisTurn` inside `Auto: OnAttack`) rather than adding a separate `Cont`.
- **In-hand restriction / DeckLimit:** `DeckLimit N` appears in card header when text says “同名卡最多 N 张”; `Requirement StageContains 1 ...` encodes positive “you must have X to play this” from “没有 X 的话不能从手牌使用”.
- **Cost words:** “休息室 2 张角色卡返回卡组” fee = `PayCost SendFromWaitingRoom 2 Deck IsCharacter` (not `ShuffleFromWaitingRoom`); “直到对手回合结束” = `UntilEndOfOpponentsTurn` before the action; “这个回合中” gained abilities via `GainEffect` last until end of turn.
- **HasTrait Any:** in macro parameters `Any` means no trait restriction (`HasTrait Any` is generated by macros such as `*Act1RestSelfSalvageBrainstorm(Any)`); write `Any` per macro signature.
- **ConditionalTrigger / Alarm:** conditional icon gain is a header field (`ConditionalTrigger Choice LocationContains Climax 1 HasTrigger Choice` + optional `Text`); Alarm is a suffix line after an Auto block, not a prefix.
- **CannotEncoreThis vs BlockEncore:** per-card “that character cannot Encore” uses `GainSpecialEffect CannotEncoreThis`; `BlockEncore`/`BlockOpponentEncore` block the player for the turn.
- **Backup N:** auto-generates standard backup from card header; add `Auto: OnUseThisCardsBackup`/`Quick`/`ActivationRequirement` for extra effects/limits; special card costs may not be fully expressible — follow reference card table and report.
- **PlaceOnStage args:** `True` first arg = only empty slot; `False` = any legal position. “任意位置” = `PlaceOnStage False True True False`; “没有角色的位置” = `True True True False`.
- **Zone exchange:** two cards exchange = establish both targets via `SaveTargets`/`AddCurrentToSavedTargets`/`LoadTargets` then `Exchange`; level↔waiting room shortcut = `*ExchangeCardInLevelWithWaitingRoom(LEVELREQ,WRREQ)`.
- **Damage cancel same amount:** `Auto: OnDamageCancel { *OptionalBurn(LastDamageGiven) }` (+ `TimesPerTurn 1` if limited) only when the text says “你可以”; mandatory damage is `SetXValue LastDamageGiven` + `Burn X`.
- **Self-recursive ability grant** (“选择自己其他1个角色，那个回合中，给予这个能力”): no command copies the current effect, so nest `GainEffect` **6 levels** as the official W125-030 table does (a full 5-slot stage needs 4 hops = at least 5 levels); each passing level = `TargetLocation Stage; NarrowTargets Other; ChooseCharacterFromTargets; GainEffect {…}`, `TimesPerTurn 1` inside each. The deepest (6th) level keeps only the effect and no `Choose...`; a `Choose...FromTargets` with nothing after it is a no-op pick (validator warns).
- **`If Climax <name>` followed by more conditions:** `&&&` is the majority official form, but `&&` also parses (official tables use both); neither is an error — don't "fix" one into the other, just stay consistent within a file.
- **Marker placement:** both the explicit `TargetSelf + SaveTargets + MarkerTargetsUnderSavedTarget_FaceUp` pattern and direct `Marker_FaceUp`/`Marker_FaceDown` (put current target under this card) are used in official tables; match the official table when available.
- **Data conflict:** if official code contradicts its own listed Text (known in real sets), follow the Text/JSON effect semantic, add a report note, and don't silently copy the apparent bug.
- **Official table OCR/typos & extra cards:** for card names/traits, if the official reference table has obvious OCR corruption vs JSON/card text (e.g. アリー vs マリー, ブラウダ vs プラウダ, 黑森峰 vs 黒森峰), keep JSON's correct name/trait and report the conflict; use the official table for effect-code mechanics. Official tables may also contain T/P promo/parallel cards absent from JSON.
- **Cost syntax:** OR costs use `CostOptions 选项1|选项2` on the line before `PayCost A OR B`; `Discard X Any` allows X; `SendClimax WaitingRoom` has no name filter (guard with `If Climax X`/`Combo`, don't append `NameEquals`); `Act: MarkerSelfUnderOther NameEquals <card>` is the 搭乘/marker-as-cost pattern.
- **Icon-filtered brainstorm:** use `Brainstorm N; TargetBrainstormed; NarrowTargets HasTrigger <Icon>; SetXValue TargetCount; If Compare X 1 OrMore { Repeat X { ... } }`; `PerClimax` only iterates any climax.
- **Sequential Peek picks:** after moving one card out of ScryArea, re-acquire remaining cards with `TargetLocation ScryArea` before choosing the next card.
- **Macro Text:** macros that already contain `Text` (check CommonEffects) usually replace a standalone `Text` line; do not blindly add JSON `Text` after them or preview text will duplicate. Keep `Text` when the macro is code-only or the reference card table requires exact JSON text.
- **Condition scope by sentence:** a leading condition («your turn», «this card is in the center») governs every comma clause up to the period. E.g. 046 `【永】你的回合中，不能侧面攻击，有指示物的话＋5000` means both clauses are inside `If MyTurn`. See `references/effect-dsl.md` §6.6.
- **Macro semantics, not macro name:** read the `Define:` body and its embedded `Text` before using a macro. `*RunInFrontOfCharacter` is “move to an empty slot that faces an opponent” (081), not “if facing an opponent, move to any empty slot” (063); using it also replaces the card's printed text.
- **Damage immunity must keep its battle window:** `ReceiveNoDamageFromAutoEffects` granted as a `Cont` needs `If InBattle && Not Phase Encore` inside the granted effect (`references/effect-dsl.md` §12.37).
- **“Look” vs “reveal”:** use `Peek` + `RevealTargets` for private look; `RevealUpTo` only when the text says 公开/展示 (`§12.7`).
- **“Put those cards on the bottom in any order”:** `Mill N → SaveTargets → TargetTop WaitingRoom N → IfTarget InSavedTargets { MoveCardToBottom Deck; Reorder } → AddSavedToCurrentTargets`; plain `MoveCardToBottom` loses the order choice (`§12.63`).
- **Guard optional targets and small target sets:** `If HasTarget` after `Peek`/`RevealUpTo` before choosing; check `TargetCount ≥ 2` before `Reorder`; check exactly 2 targets before `Exchange`; don't add `Quick` unless the text implies it (`§12.64`).
- **Refresh / MillUpTo / MoveCard:** `Refresh` returns all waiting-room cards to deck and shuffles; `MillUpTo Deck N` creates targets from milled cards; `MoveCard Opponent*` uses the opponent's zone as destination for opponent-owned targets.
- **AllYourCharacters:** official tables still use `AllYourCharacters HasTrait X` for “全部是 X” (note engine returns false when you have 0 characters); if non-vacuous semantics are required, use `Not StageContains 1 Not HasTrait X` and report.
- **`PlacedBy` argument naming:** the argument is the engine's placement tag or a card name, never a macro name. A standby trigger places with `PlacedBy Standby`; `PlacedBy StandbyClimax` silently never matches because `*StandbyClimax` is only the climax macro. A wrong argument means the ability never triggers when a standby trigger places the card.
- **合体 marker face state:** bare `MarkerOtherUnderThis` does not guarantee a face-up marker. When the text says “正面朝上放到此卡下”, write `MarkerOtherUnderThis_FaceUp 1 NameEquals X` or add `TargetLocation Marker; FlipFaceUp` at the top of the block. Otherwise the cost marker stays face-down and `Fusion` carries that state to the new card, violating “正面朝上放到那个…下方”.
- **Bottom-of-deck ordering:** whenever the text says “按喜欢的顺序放置到卡组底” — including cards selected from the waiting room, not just freshly milled ones — `MoveCardToBottom <区域>` must be followed by `Reorder`. Some reference tables (AGS/W108-042, CS/S114-013) omit it; that is a known gap, don't copy it.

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
| `get_guide_section` | read one guide section by number (`6` for a `##` section incl. its subsections, `12.72` for a `###` template) |
| `get_mapping` | read the TCGToolWS mapping reference |

Run directly:

```bash
python3 mcp_server.py
```

Project registration (already added as `ws-effect-to-code`, stdio, command `python3`, arg `.../mcp_server.py`). Restart the session or open a new one to load it.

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
- `scripts/validate_carddata.py` — heuristic validator; checks blocks, braces, names/colors, timings, deprecated commands, macro existence/arg count, plus semantic lints for opponent-zone destinations, `UntilEndOfOpponentsTurn` adjacency, `ConditionalTrigger` placement, unknown `GainSpecialEffect` flags, `DoubleTrigger + TimesPerTurn` misuse, `InMemory` vs “记忆” condition, `MoveToOpenPositionWithOpponent` arguments, and a dangling `Choose...FromTargets` (a choice with no action after it). With `--common-effects` it also flags timing-less macros (`*OptionalHeal`, `*Scry`, …) written at card level — those never trigger (official PRS/S138-061 has this bug).
- `assets/CommonEffects.txt` — bundled engine macro library (239 `Define:` blocks, UTF-8 BOM, Chinese `Text`). Use it directly with `--common-effects assets/CommonEffects.txt`; consult it (or the index) before using any `*Macro`.

## References

- `references/effect-dsl.md` — full CyberWS effect DSL guide (schemas, timings, costs, conditions, targets, actions, macros, templates, examples, validation checklist).
- `references/tcgtoolws-json.md` — TCGToolWS → CyberWS field/icon mapping, pipeline, known differences.
- `references/common-effects-index.md` — auto-generated index of all 239 `Define:` macros in `assets/CommonEffects.txt` (name, parameters, embedded `Text`, whether the macro carries a timing).
- `assets/mde-se45_from_json_sample.txt` — six-card conversion sample.
- `assets/CommonEffects.txt` — bundled macro library (engine copy), used by the validator.

Targeted lookup in the large DSL reference:

```bash
grep -n "^## " references/effect-dsl.md            # list sections
grep -n "&&&\|PayCost\|PlaceOnStage" references/effect-dsl.md
grep -n "Define:\|\*[A-Za-z].*(" references/effect-dsl.md
grep -n "校验\|checklist" references/effect-dsl.md
```

Key sections: 4 timings, 5 costs, 6 conditions, 7 targets, 8 actions, 10 macros, 11 workflow, 12 templates, 13 examples, 14 checklist, 19 TCGToolWS JSON.

## Definition of done

- `validate_carddata.py` reports 0 errors; review the semantic warnings (opponent zones, `UntilEndOfOpponentsTurn` adjacency, `InMemory`, double trigger, `ConditionalTrigger`) instead of ignoring them.
- Every effect has its `Text` directly after it, unless a macro already embeds its own `Text` (then do not duplicate; follow the reference card table).
- No deprecated `ChooseCharacter`/`ChooseCharacters`/`ChooseCard`/`IfThatCard` in hand-written code (legacy official macros may contain them).
- Card block IDs use the JSON top-level key/base ID, never an `all_cards[0]` variant ID such as `...S`/`...R`. If the top-level key itself is absent from `all_cards` (only S/SP variants exist, e.g. 125S/126S/127S), use the code that actually exists.
- Every ability's condition scope is checked against the sentence period; a leading condition covers all comma clauses (no flattened-out buffs).
- Every used macro's body and embedded Text are checked against the card text, not just the macro name.
- “Look at top N” uses `Peek`; `RevealUpTo` only when the text says 公开/展示.
- Optional targets (`Peek`/`RevealUpTo`/search) have `If HasTarget`; `Reorder` has ≥2 targets; `Exchange` has exactly 2.
- Icon climax macros (`*BookClimax` etc.) are used only when the JSON has the permanent `+1000/+1` buff line; otherwise explicit `Color` + `Trigger <Icon>` + `Auto: OnPlay`/`Cont` is used.
- “记忆” is classified per §9.1: `InMemory` only for “思出区有此卡”; memory-as-condition abilities have no `InMemory`.
- Cards that move opponent-owned cards use `Opponent*` destinations; `MoveCard Memory`/`WaitingRoom`/`Deck` never targets an opponent's card.
- `UntilEndOfOpponentsTurn` is directly adjacent to the modification it extends (no `TargetSelf`/target commands in between).
- Double-trigger follow-ups use the `TriggerCheck` nesting of §12.65, not `DoubleTrigger + TimesPerTurn`.
- No effect is left as Text-only merely because the bundled guide lacks a command; the official/reference card table is checked first (`DamageFromTheBottom`, `Fusion`, `TriggerCheck`, `SelectableWithTriggerIcon`, `AddToOtherCardsTriggerIcon`, `AddSelfToTargets`, `BottomOfOpponentDeck`).
- Every qualifier in the card text survives simplification: trait/name filters for `TargetOther`/`IfOther`, `If Climax X` for named-climax costs, mandatory “选择1张” as `1 1`.
- A climax swap into/out of the climax zone uses `MoveCard` out + `PlayClimax`, never `Exchange`.
- CX联动 abilities that select/swap a named climax carry an `If Climax A|B` guard even when the text omits “高潮区有”.
- Every `Peek` resolves its remaining ScryArea cards (`EndPeek`/`PutTheRestIntoTheWaitingRoom`/`MoveCards`/`MoveCardToBottom`).
- When the reference table conflicts with JSON on effect semantics, JSON wins; header-data conflicts are reported explicitly.
- Trigger, Combo, Link, Backup, Counter, Memory/Experience/BOND/HandAction are derived from the JSON text/icons, not guessed silently.
- Custom triggers (`Recovery`, `Focus`) have file-level `CustomTriggerIcon` / `CustomTriggerEffect` definitions and cards use `Trigger <Name>`.
- Complex cards (`Repeat`, `SaveTargets`, `RememberTargets`, `RememberSlot`, `ScheduleEffect`, `MultipleChoiceQuestion`, `GainEffect`, `HandAction`, `Cont: Memory`, `Cont: LevelGiveAllYourCards`) are manually reviewed.
- JSON names are preserved unless the arbitration rule says the official card table overrides; differences from old CardData are reported, not silently overwritten.
- Recursive “给予这个能力” grants use 6 nested `GainEffect` levels with no dangling `ChooseCharacterFromTargets` at the deepest level (§12.72); mandatory same-damage uses `SetXValue LastDamageGiven` + `Burn X`, not `*OptionalBurn`.
- A `Choose...FromTargets` never ends its block with nothing after it; a condition ending in a card name (`If Climax <name>`) may be joined by `&&&` or `&&` (keep one style per file).
- Standby-trigger placement uses `PlacedBy Standby` (never `PlacedBy StandbyClimax`); other/opponent variants use `OnOtherPlacedBy Standby` / `OnOpponentPlacedBy Standby`.
- “正面朝上放到此卡下作指示物” costs use `MarkerOtherUnderThis_FaceUp`, or bare `MarkerOtherUnderThis` followed by `TargetLocation Marker; FlipFaceUp`.
- 变身/CHANGE whose replacement comes from this card's own markers uses the §12.73 `MoveCard ScryArea` + `Exchange` flow, **not** `Fusion`; the source choice is guarded by `IfTarget HasMarker`, optional triggering uses `Question`, and the placed card is re-targeted (`LoadTargets`) before `Rest`.
- Every “按喜欢的顺序放置到卡组底” ends with `Reorder` after `MoveCardToBottom` (waiting-room selections included), guarded by `If Compare TargetCount 2 OrMore` when fewer than 2 targets are possible.

## Pitfalls

- `trigger_soul_count` is not a CyberWS `Trigger` field.
- `salvage` is CyberWS `Door`, but `recovery` is **not** Door — it is a custom trigger (`Trigger Recovery` + `CustomTriggerIcon/Effect`).
- `HasTrait 絆` is wrong for BOND; use `With BOND` or `Bond <name>`.
- `SaveTargets` does not persist across effects; use `RememberTargets` for "selected by this card's effect" cross-effect memory.
- `OnReversed` and `OnOpponentReverse`/`OnReverseOpponent` are opposite perspectives.
- `变身` is CHANGE (`Change`), not `Auto: Shift`; `SHIFT` is the clock-swap keyword.
- **变身 sourced from this card's own markers is not `Fusion`:** move the chosen marker to `ScryArea` first (`MoveCard ScryArea`) to strip its marker status, then `SaveTargets → AddSelfToTargets → Exchange → TargetSelf → MarkerTargetsUnderSavedTarget_FaceUp → LoadTargets → Rest` (`§12.73`).
- **Guard source availability before offering a choice:** for “从指示物或休息室选择”, first `TargetSelf; IfTarget HasMarker`; with no markers go straight to the waiting-room branch — don't present a dead “markers” option.
- **Optional replacement asks with `Question`, not `Question_Obvious`:** `Question_Obvious` auto-affirms for AI and for players with optional prompts off, turning 「你可以」 into a default action; after the replacement `LoadTargets` before `Rest`, never rely on leftover current targets.
- `Counter` belongs to Event headers only; character backups use `Backup` / `Act_Backup`.
- `all_cards` may contain variant IDs (`...S`/`...R`/`...SP`) and often puts a variant first; the card block ID must be the JSON top-level key/base ID. Exception: when the top-level key is absent from `all_cards` (e.g. key `125` with only `125S`), that remaining code is the card's real code — use it.
- Promo/T cards (e.g. `MDE/SE45-P01`–`P03`, `GUP/W141-T01`–`T38`/`P01`) may be absent from the JSON; official tables may also contain cards absent from the JSON. Report them, don't fabricate.
- Official reference tables may have OCR typos in names/traits (e.g. アリー/マリー, ブラウダ/プラウダ); keep the JSON/card text spelling and report the discrepancy, while still using the official table for effect mechanics.
- A condition at the start of an ability sentence is not local to the first clause; check the whole clause range up to the period before flattening nested `If`s.
- Do not select a macro from its name alone — near-identical names can encode different conditions/targets and will overwrite the displayed Text.
- `RevealUpTo` reveals; it is not a synonym for “look”. Using it for 「看」 leaks the unchosen cards.
- `Reorder` needs at least 2 targets; `Exchange` needs exactly 2; optional searches need `If HasTarget` before the follow-up action.
- Effect text is natural language; a deterministic script cannot fully translate it. Use the guide and review complex cards.
- “记忆” is not automatically `InMemory`; check whether the text says “思出区有**此卡**” or just “思出区有某卡/有卡”.
- Moving an opponent's card with `MoveCard Memory`/`WaitingRoom`/`Deck` puts it in **your** zone; add the `Opponent*` prefix.
- `UntilEndOfOpponentsTurn` only extends the immediately following modification; inserting `TargetSelf`/`TargetLocation` silently reduces it to “end of turn”.
- An unknown command is not proof that the effect is unimplementable — check the official/reference card table before deleting an effect or inventing a flag name.
- `ConditionalTrigger` is a card-header field for this card only; granting an icon to other cards uses `AddToOtherCardsTriggerIcon`.
- `DoubleTrigger + TimesPerTurn` is per-turn, not per attack; “执行 2 次的话” needs the `TriggerCheck` nesting.
- `Backup N` stock cost comes from the card's `Cost`; a `Cost 0` card's backup costs 0 stock.
- `Exchange` must not be used to move a card into the climax zone; use `MoveCard` out + `PlayClimax`.
- CX联动 abilities that select/swap a named climax need an `If Climax A|B` guard even if the text does not say “高潮区有”; `Combo` alone does not enforce it.
- After `Peek`, resolve the remaining ScryArea cards with `EndPeek`, `PutTheRestIntoTheWaitingRoom`, or `MoveCards`/`MoveCardToBottom`; a single `MoveCard Hand` leaves the rest stranded.
- Recursion depth for “给予这个能力”: fewer than 5 `GainEffect` levels leaves the last character on a full stage without the ability; write 6 as the official table does (§12.72).
- Before labelling a line in an official table a flaw, trace what follows it (a `Choose...FromTargets` followed by `GainEffect` is meaningful); report only verified problems.
- `*OptionalBurn` on a mandatory “给对手造成相同的伤害” adds an extra yes/no prompt the card text does not have.
- `If Climax <name> && ...` vs `&&&`: both parse; `&&&` is the majority form. Don't report the other form as an error.
- A timing-less macro (`*OptionalHeal`, `*Scry`, …) placed at card level without an `Auto:`/`Act:` wrapper never triggers. Official tables contain this bug (PRS/S138-061 and 3 more); don't copy it — wrap it or use `*Healer`.
- `PlacedBy` takes the engine's placement tag or a card name; `*StandbyClimax` is a macro name, so `PlacedBy StandbyClimax` silently never matches. Use `PlacedBy Standby` for the standby trigger.
- Bare `MarkerOtherUnderThis` is not a face-up marker; only `_FaceUp` (or a following `TargetLocation Marker; FlipFaceUp`) satisfies “正面朝上”.
- Reference tables can omit `Reorder`/`FlipFaceUp` (AGS/W108-042, CS/S114-013); fix by the card text before copying, and note the parent-table bug instead of reproducing it.
- Do not guess command parameters from macro names; use this guide and `assets/CommonEffects.txt` first, then keep JSON semantics authoritative.
