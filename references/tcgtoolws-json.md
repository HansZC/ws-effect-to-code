# TCGToolWS JSON → CyberWS CardData 映射

## 1. 数据来源

仓库：`https://github.com/U-CLIMAX/TCGToolWS`
目录：`data/card-data/*.json`
示例：`data/card-data/mde-se45.json`

示例卡数：60（50 角色 + 3 事件 + 7 高潮）。现有 CyberWS `MDE/SE45` 为 63 张，多出 P01/P02/P03 三张 promo。

**本地参考卡表（仅作最后手段）**：用户通常要写的是本地尚不存在的新卡，**不要**按卡号/卡名去找同卡/同系列（一般查不到）。只有指南确实无法保证写法且用户强烈要求一次正确时，才可把本机 CyberWS 安装目录的 `Weiss Schwarz_Data/StreamingAssets/Cards/**/CardData.txt` 当作**类似效果**的实现参照；不优先考虑、控制时间。更推荐直接向用户说明缺少的信息。

## 2. JSON 结构

每张卡：

```json
{
  "name": "卡名",
  "product_name": "商品名",
  "type": "角色卡 | 事件卡 | 高潮卡",
  "level": 0,
  "power": 500,
  "cost": 0,
  "trait": ["音楽", "ワルキューレ"],
  "color": "黄色 | 红色 | 蓝色 | 绿色",
  "soul": 1,
  "effect": "【自】...<br>【起】...<img src=\"/effect-icons/choice.webp\">...",
  "all_cards": [
    {"id": "MDE/SE45-01", "rarity": "N"},
    {"id": "MDE/SE45-01DCR", "rarity": "DCR"}
  ],
  "trigger_soul_count": 0
}
```

字段说明：

| 字段 | 说明 |
|---|---|
| `name` | 卡名；以 JSON 为准，注意与旧 CardData 的差异 |
| `product_name` | 商品名；CardData 不使用 |
| `type` | 角色卡/事件卡/高潮卡 |
| `level` | 等级；`"-"` 表示不适用 |
| `power` | 力量；`"-"` 表示不适用 |
| `cost` | 费用；`"-"` 表示不适用 |
| `trait` | 特征数组；`"-"` 表示无 |
| `color` | 黄色/红色/蓝色/绿色 |
| `soul` | 魂；`"-"` 表示不适用 |
| `effect` | HTML 效果文本 |
| `all_cards` | 同卡不同稀有度/异画的 ID 列表 |
| `trigger_soul_count` | 魂触发图标数量；不等于 CyberWS 的 `Trigger` |

## 3. 字段映射

| JSON | CardData |
|---|---|
| `type` 角色卡 | `Character:` |
| `type` 事件卡 | `Event:` |
| `type` 高潮卡 | `Climax:` |
| JSON 顶层键 / 基础卡号 | 卡号（`all_cards` 可能把 `...S`/`...R`/`...SP` 异画排在第一位）；**例外**：顶层键不在 `all_cards` 中时，用实际存在的代码（如 `125S`） |
| `all_cards[1..]` | 可选：`Clone` 或 `Image` 生成异画/异画元数据 |
| `name` | `Name` |
| `color` 黄色 | `Color Y` |
| `color` 红色 | `Color R` |
| `color` 蓝色 | `Color B` |
| `color` 绿色 | `Color G` |
| `level` / `cost` / `power` / `soul` | 同名字段；`"-"` 省略 |
| `trait[0..]` | `Trait1` / `Trait2` / `Trait3`；`【LINK】` 时补 `Trait1 Link` |
| `trigger_soul_count`（角色）= 1 | `Trigger Soul` |
| `trigger_soul_count`（角色）= 0 | 省略 `Trigger` |
| `trigger_soul_count`（高潮） | 不直接映射；按图标决定高潮宏 |
| `effect` | `Text` + 效果块；需要语义翻译 |
| `【LINK】` | `Trait1 Link` + `Text` |
| `【CX联动】` | `Combo 高潮名` + `Auto: OnSpecificClimaxPlay 高潮名`（首选；若还依赖攻击/结束时等时机则用该时机 + `If Climax 高潮名`）。**若能力从高潮区选择/互换指定高潮，即使卡文没写“高潮区有”，也要加 `If Climax A\|B`；`Combo` 不能替代该条件** |
| `【反击】` | 事件卡头 `Counter`（角色不用 Counter；助太刀用 `Backup` / `Act_Backup`） |
| `变身` / `CHANGE` | `Auto: <时机>` + `PayCost SendSelf Hand/WaitingRoom` + `SearchLocationForTargets ...` + `Change`；替换源是**此卡的指示物**时不要用 `Fusion`，改用 `MoveCard ScryArea` + `Exchange` 流程（`references/effect-dsl.md` §12.73） |
| `SHIFT` | `Auto: Shift { If Compare MyLevel N OrMore { Shift } }` 或 `*ClockShift(LEVEL,COLOR)` |
| “所有区域的此卡获得触发标记 X” | 卡头 `ConditionalTrigger <Icon> <条件>` |
| “那个角色不能使用再演” | `GainSpecialEffect CannotEncoreThis`（单卡；非 `BlockEncore`） |
| “此卡可以攻击对手后列角色” | `GainSpecialEffect CanAttackBackstage`（条件版 `CanAttackBackstageWhere`） |
| `助太刀N 等级M`（特殊费用） | `Backup N` + `Auto: OnUseThisCardsBackup` + `Quick`/`ActivationRequirement`；或 `Act_Backup` |
| `搭乘 [此卡正面朝上作为其他你的「X」的标记]` | `Act: MarkerSelfUnderOther NameEquals <X> { ... }`（或 `_FaceUp` 变体；可带费用） |
| “此卡的战斗中，对手不能使用事件/助太刀” | `GainSpecialEffect NoEventsOnAttack` / `NoBackupOnAttack` |
| `SHIFT` | `Auto: Shift { If Compare MyLevel N OrMore { Shift } }` 或 `*ClockShift(LEVEL,COLOR)`（与 `变身/CHANGE` 不同） |
| 无永续 +1000/+1 的图标高潮 | 不用高潮宏；写 `Color X` + `Trigger <Icon>` + 显式 `Auto: OnPlay`/`Cont` |
| “触发标记为<X>的高潮放置到高潮区时/触发时” | `OnClimaxPlay { IfOther HasTrigger <Icon> ... }` / `OnTriggerCheck { IfOther HasTrigger <Icon> ... }` |
| “集中每有 1 张触发标记为 X 的高潮” | `Brainstorm N; TargetBrainstormed; NarrowTargets HasTrigger <Icon>; SetXValue TargetCount; Repeat X { ... }` |
| `CostOptions` / OR 费用 | `CostOptions 选项1\|选项2` + `PayCost A OR B` |
| 休息室全部返回卡组洗切 | `Refresh` |
| 卡文“同名卡最多 N 张” / “任意张数” | `DeckLimit N` / `Army` |
| 卡文“没有 X 不能从手牌使用” | `Requirement StageContains 1 NameContains X` |
| `助太刀N 等级M` | `Backup N` 或 `Act_Backup` + `ActivationRequirement Compare MyLevel M OrMore` |
| `记忆` / `MEMORY` | **先分清**：①只在回忆区触发（卡文“思出区有**此卡**”）→ `InMemory` 后缀；②“你的思出区有某卡/有卡”作为条件（能力在舞台/触发步骤发动）→ `If LocationContains Memory ...` / `Compare CardsInMemory`，**不加** `InMemory`；③持续给其他卡能力用 `Cont: Memory` + `MyCard`/`IfOwner` |
| “伤害从卡组底处理” | `Cont: GiveSelf { GainSpecialEffect DamageFromTheBottom }`（不是自拟 `DamageFromDeckBottom`，也不要只留 Text） |
| 移动**对手**的卡到记忆/休息室/卡组/库存 | 目的地必须带 `Opponent*`：`OpponentMemory` / `OpponentWaitingRoom` / `OpponentDeck` / `OpponentStock` / `OpponentClock`；漏写会进入你的区域 |
| “执行2次触发判定。执行2次的话，……” | `GainEffect { Auto: OnThisTriggerCheck { GainEffect { Auto: OnThisTriggerCheck { ... } TimesPerTurn 1 Quick } TriggerCheck } TimesPerTurn 1 Quick }`；不要用 `DoubleTrigger + TimesPerTurn` 近似 |
| “你其他全部区域的「X」获得触发标记 Y” | `Cont: GiveSelf { TargetLocation Climax; IfTarget HasTrigger Y { AddToOtherCardsTriggerIcon Y NameEquals X } }`（卡头 `ConditionalTrigger` 只给此卡自己） |
| “你 [salvage] 的效果可以选择自己休息室的「X」” | `Cont: GiveWaitingRoom { If NameEquals X { SelectableWithTriggerIcon Door } }` |
| “放置到此卡的位置。之后，此卡作为指示物” | `... If HasTarget { Fusion }`（替换源为普通卡时）；自己成为标记的通用写法：`SaveTargets → TargetSelf → MarkerTargetsUnderSavedTarget_FaceUp`；替换源是此卡自身指示物时用 §12.73 的 ScryArea + Exchange 流程 |
| 高潮区 ↔ 卡组/休息室互换 | `SearchLocationForTargets → PushTargets → If LocationContains Climax 1 Not SameNameAsTarget → TargetLocation Climax → MoveCard Deck/WaitingRoom → PopTargets → PlayClimax`；不要用 `Exchange` 把卡换进高潮区 |
| `Peek` 后的剩余卡 | `EndPeek` / `PutTheRestIntoTheWaitingRoom` / `MoveCards` / `MoveCardToBottom`；只 `MoveCard Hand` 会让其余卡留在 ScryArea |
| `助太刀N 等级M` | `Backup N` 的库存费用取卡头 `Cost`（`Cost 0` 不付库存）；特殊费用/效果用 `Act_Backup: N` + `ActivationRequirement Compare MyLevel M OrMore` |
| `经验` / `EXPERIENCE` | 等级区有这张卡并给效果用 `Cont: LevelGiveAllYourCards` + `InLevel`；普通“经验 N”用 `Compare Experience N OrMore` |
| `绊` / `BOND` | `With BOND` 条件 / `Bond <卡名>` 动作 / `*BondDiscard(CARDNAME)`；不是 `HasTrait 絆` |
| 0 费使用（弃指定卡） | `HandAction Send 1 WaitingRoom NameEquals <卡名> { TargetSelf; PlaceOnStage False True True False }` + `ActivationRequirement` |
| 跨效果记住选择 | `RememberTargets` + `TargetRemembered` / `RememberedByThisCard` |
| 标记放到自身下方 | `TargetSelf; SaveTargets; SearchLocationForTargets ...; If HasTarget { Reveal; MarkerTargetsUnderSavedTarget_FaceUp }` |
| “通过待机图标的效果放置到舞台时” | `Auto: OnPlay\|PlacedBy Standby`（`PlacedBy` 实参是引擎标记/图标名 `Standby`，绝不是宏名 `StandbyClimax`）；其他/对手视角 `OnOtherPlacedBy Standby` / `OnOpponentPlacedBy Standby` |
| `合体 [己方舞台1个「X」正面朝上放到此卡下作指示物]` + 检索「Y」放此卡原位置、此卡与指示物放「Y」下方、+1500、洗切 | 费用 `Act: MarkerOtherUnderThis_FaceUp 1 NameEquals X`（或裸 `MarkerOtherUnderThis 1 NameEquals X` + 块首 `TargetLocation Marker; FlipFaceUp`）；`SearchLocationForTargets Deck 0 1 NameEquals Y; If HasTarget { Fusion; UntilEndOfOpponentsTurn; GainPower 1500 }` + `ShuffleLocation Deck`（写在 `If` 外） |
| 从休息室选择至多N张「X」按喜欢的顺序放到卡组底 | `SearchLocationForTargets WaitingRoom 0 N NameEquals X; MoveCardToBottom Deck; Reorder`（`Reorder` 不可省；参考块 AGS/W108-042、CS/S114-013 的省略属已知遗漏） |
| `思出` | 自己的卡：`MoveCard Memory`；对手的卡：`MoveCard OpponentMemory` |

> **卡号选择**：顶层键通常就是卡号；但若 `all_cards` 中没有这个顶层键、只剩 `...S/...SP`（例如顶层 `PRS/S138-125` 的 `all_cards` 只有 `PRS/S138-125S`），说明该卡实际只有这个稀有度代码，卡块 ID 要写 `125S`。顶层键与 `all_cards` 冲突时，以 `all_cards` 里实际存在的代码为准；若目标卡池/官方卡表要求另一卡号，再按 SKILL.md 的仲裁规则处理并报告。
>
> **未列命令的处理**：官方参考卡表可能使用指南未收录的命令（如 `DamageFromTheBottom`、`Fusion`、`TriggerCheck`、`SelectableWithTriggerIcon`、`AddToOtherCardsTriggerIcon`、`AddSelfToTargets`、`RemoveCurrentFromSavedTargets`、`BottomOfOpponentDeck`）。遇到时以官方参考卡表为准并补进 `references/effect-dsl.md`；**不要**臆造命令名、也不要因为“指南里没有”就把效果删成只剩 Text。卡文语义以 JSON 为准，命令写法以可运行的官方/参考卡表为准。

## 4. 高潮图标映射

JSON 的 `<img src="/effect-icons/X.webp">`：

| 图标 | CyberWS 写法 | 说明 |
|---|---|---|
| `choice` | `*ChoiceClimax` | 选择潮 |
| `standby` | `*StandbyClimax` | 待机潮 |
| `salvage` | `*DoorClimax` | 门潮（休息室角色回手） |
| `soul` + `trigger_soul_count=2` | `*2SoulClimax` | 双魂潮 |
| `gate` | `*GateClimax` | 门潮（回收高潮） |
| `draw` / `book` | `*BookClimax` | 书潮（抽 1） |
| `treasure` / `bar` | `*BarClimax` | 宝潮（回手 + 库存） |
| `stock` / `bag` | `*BagClimax` | 袋潮（库存） |
| `bounce` / `wind` | `*WindClimax` | 风潮（弹回） |
| `shot` | `*ShotClimax` | 射击潮 |
| `recovery` | `Trigger Recovery` + 文件顶部 `CustomTriggerIcon Recovery` + `CustomTriggerEffect Recovery { ... }` | 治潮：回血或费用 0 角色回手；**不是 `*DoorClimax`** |
| `focus` | `Trigger Focus` + 文件顶部 `CustomTriggerIcon Focus` + `CustomTriggerEffect Focus { ... }` | 集潮 |
| `discovery` / `chance` | 查官方参考卡表；无实现则报告 | 新图标，不要猜 |

注意：

- `standby` 高潮即使 `trigger_soul_count=1`，也不要额外写 `Trigger Soul`；`*StandbyClimax` 已定义触发。
- 自带颜色的高潮宏（`*ChoiceClimax`/`*StandbyClimax`/`*DoorClimax`/`*GateClimax`/`*BarClimax`/`*BookClimax`/`*BagClimax`/`*WindClimax`/`*ShotClimax`）在官方卡表中通常省略 `Color`；`*2SoulClimax`、`*1K1Climax`、自定义触发高潮需要保留 `Color`。
- 图标高潮宏还自带 `Cont: GiveAll { 战斗力+1000; 灵魂值+1 }`；如果 JSON 的该高潮只写图标触发说明/`Auto: OnPlay` 效果而没有 `【永】...战斗力+1000，灵魂值+1`，不要用宏，改写 `Color X` + `Trigger <Icon>` + 显式效果（例：W141-113/114 `Trigger Book`）。
- `salvage` 不是 CyberWS 的触发名，它对应 `Door`。
- `recovery` 和 `salvage` 不同：Recovery 不能映射到 `*DoorClimax`；必须在文件顶部定义自定义触发。
- 没有图标、`trigger_soul_count=2` 通常是 `*2SoulClimax`。
- 有图标时，以图标为准，不要只看 `trigger_soul_count`。
- 高潮卡的 `effect` 描述里包含图标说明文字，不要因为出现“可以抽 1 张卡”就误加 `*OptionalDraw` 等非高潮宏。

## 5. 效果文本预处理

1. `<br>` → 换行。
2. `<img src="/effect-icons/X.webp">` → `[icon:X]`。
3. 去除其他 HTML 标签，保留 `【自】`、`【起】`、`【永】`、`【反击】`、`【LINK】`、`【CX联动】`。
4. `【横置】/【竖置】/【倒置】` → `Rest/Stand/Reverse`。
5. 按 `references/effect-dsl.md` 第 11 节的十步法切分。

## 6. 转换流程

```text
读取 JSON
  -> 归一化字段
  -> 清洗 effect
  -> 识别图标/触发
  -> 推断 Combo/Link/Backup/Counter/Memory/Experience
  -> 按模板/宏翻译效果
  -> 生成 CardData 块
  -> validate_carddata.py 校验
  -> 语义自查（校验脚本已覆盖下列警告，仍须人工确认）：
       · “记忆”是条件还是“思出区有此卡”
       · 移动对手卡的目的地是否带 Opponent*
       · UntilEndOfOpponentsTurn 是否紧邻被修改的动作
       · 双触发追加效果是否用 TriggerCheck 嵌套
       · ConditionalTrigger 是否只用于本卡（给其他卡用 AddToOtherCardsTriggerIcon）
       · 指南未列的命令是否查了官方参考卡表（不要删效果/臆造命令）
  -> 与现有 CardData 对照（JSON 定效果语义，参考表补命令写法）
```

## 7. 已知差异（mde-se45）

- JSON 60 张，现有 CyberWS 63 张；P01/P02/P03 不在 JSON。
- 9 处卡名差异：
  - 29/30/34/37/38/44/47：JSON「ワルキューレ」vs 现有「パイロット」
  - 33：JSON 双人名 vs 现有单人名
  - 59：JSON `Diva in Abyss` vs 现有 `不確定性☆COSMIC MOVEMENT`
- 8 处特征差异：
  - 07/18：JSON「音楽/パイロット」vs 现有「音楽/ワルキューレ」
  - 22/23/24/57/58/60：JSON `trait` 为空，但效果有 `【LINK】`，需要补 `Trait1 Link`
- 复杂卡需要人工复核：17、18、56。
- `all_cards` 的异画 ID 是否生成，取决于目标卡库。

## 8. 转换示例

### 8.1 普通自动 + 宏（MDE/SE45-01）

JSON 效果：

```text
【自】你的高潮阶段开始时，你可以看自己卡组顶1张卡。（看的卡放回原处）
【起】集中 [(1) 此卡横置] 你将自己卡组顶4张卡放置到休息室...
```

CardData：

```text
Auto: StartClimaxPhase
{
    Peek Deck 1
    EndPeek
}
Text 【自】你的高潮阶段开始时，你可以看自己卡组顶1张卡。（看的卡放回原处）
*Act1RestSelfCheck3Add1Brainstorm
Text 【起】集中 BRAINSTORM [(1) 这张卡横置] ...
```

### 8.2 纯宏卡（MDE/SE45-07）

JSON 效果：

```text
【永】对手全部的角色，给予『【自】再演 [(2)]』的能力。
【自】[(1) 1张手牌放置到休息室] 此卡从手牌放置到舞台时，你可以支付费用。支付了的话，你从自己的卡组找至多1张《音楽》或《パイロット》的角色卡...
```

CardData：

```text
*GiveAllOpponentsEncore2
*DropSearch(音楽|パイロット)
```

### 8.3 高潮图标（MDE/SE45-57）

JSON 效果：

```text
【永】【LINK】 超時空ヴィーナス
【自】此卡从手牌放置到高潮区时，执行 [icon:standby] 的效果。
（[icon:standby]:此卡被触发时，你可以从自己的休息室选择1张等级在自己等级+1以下的角色卡，横置放置到舞台任意位置）
```

CardData：

```text
Climax: MDE/SE45-57
Name ジリティック♡BEGINNER
*StandbyClimax
Text 【永】【Link】 超時空ヴィーナス
Trait1 Link
EndCard
```

### 8.4 双魂潮（MDE/SE45-59）

JSON 效果：

```text
【永】你全部的角色，灵魂值+2。
```

CardData：

```text
Climax: MDE/SE45-59
Name Diva in Abyss
Color R
*2SoulClimax
EndCard
```

注意：现有 CyberWS 此 ID 的卡名与 JSON 不同，需要确认。

## 9. 不能自动完成的部分

- 自然语言效果 → DSL 的语义翻译（需要 LLM 或人工）。
- 复杂目标链/重复/延迟/多选一/标记/记忆/经验/BOND/HandAction。
- 卡名/效果与旧 CardData 的冲突裁决：**同 ID 有官方 CyberWS 卡表时以官方表为准并报告冲突**；官方表也可能有占位符/笔误，需交叉验证。
- “记忆”事件若 JSON 文本没有写“此卡思出”但带 `InMemory`，不要凭空补 `MoveCard Memory`；先看官方参考卡表/规则是否由其他机制送入回忆区，并在报告中标注缺口。
- `Army`、`DeckLimit`、`SharedDeckLimit` 等 JSON 没有的字段。
- 异画 ID 是否生成。

## 10. 高危机机制对照（JSON 文本 → 参考卡表写法）

| JSON 文本特征 | 正确结构 | 不要写成 |
|---|---|---|
| 高潮图标 `recovery` / 治 | 顶部 `CustomTriggerIcon Recovery` + `CustomTriggerEffect Recovery { ... }`；卡头 `Trigger Recovery` | `*DoorClimax` |
| “战斗对手倒置时” | `Auto: OnReverseOpponent` 或 `OnOpponentReverse` | `OnReversed`（自身倒置） |
| “高潮区有「X」/ CX联动” | `Combo X` + `Auto: OnSpecificClimaxPlay X` | 仅 `OnClimaxPlay` + `If Climax X`（仅在复合时机时用） |
| “回忆区有这张卡，你所有的「X」获得能力” | `Cont: Memory { If MyCard && NameEquals X { GainEffect { ... } } }` | `InMemory` + `Cont: GiveSelf` |
| “思出区有此卡时，...Auto/Act 触发” | 效果块后加 `InMemory`（或 `Quick InMemory`） | 用 `Cont: Memory` 代替 Auto 后缀 |
| “等级区有这张卡，...获得能力” | `Cont: LevelGiveAllYourCards { ... }` + `InLevel` | `Experience <卡名>` |
| “经验 N 以上” | `If Compare Experience N OrMore` | `Compare MyLevel` |
| “持有绊的角色/卡” | `NarrowTargets With BOND`；绊卡本身用 `Bond <卡名>` / `*BondDiscard` | `HasTrait 絆` |
| “通过这张卡的效果选择的角色”（跨效果） | `RememberTargets` → `TargetRemembered` / `RememberedByThisCard` | `SaveTargets` / `LoadTargets` |
| “弃指定卡 0 费使用” | `HandAction Send 1 WaitingRoom NameEquals <卡名> { TargetSelf; PlaceOnStage ... }` + `ActivationRequirement` | `Cont: InHand { GainEffect ... }` |
| “从休息室选卡放到此卡下方作标记” | `TargetSelf; SaveTargets; SearchLocationForTargets ...; If HasTarget { Reveal; MarkerTargetsUnderSavedTarget_FaceUp }` | 直接 `SearchLocationForTargets ... Marker_FaceUp` |
| “执行 2 次触发判定；执行 2 次的话...” | `GainSpecialEffect DoubleTrigger` + `GainEffect { Auto: OnThisTriggerCheck { ... } TimesPerTurn 1 Quick }` | `*OnAttackPay1ToDoubleTrigger`（那是支付 1 库存） |
| 角色在前列/后列/中央 | `CenterStage`/`MiddleCenterStage`/`LeftCenterStage`/`RightCenterStage`/`Backstage`/`LeftBackStage`/`RightBackStage`；对手加 `Opponent` 前缀 | `FrontRow`/`BackRow` |
| “你的触发标记为<X>的高潮放置到高潮区时/触发时” | `OnClimaxPlay { IfOther HasTrigger <Icon> ... }` / `OnTriggerCheck { IfOther HasTrigger <Icon> ... }` | 忽略图标条件只判任意高潮 |
| “集中每有 1 张触发标记为 X 的高潮” | `Brainstorm N; TargetBrainstormed; NarrowTargets HasTrigger <Icon>; SetXValue TargetCount; Repeat X { ... }` | `PerClimax`（只按任意高潮数，不过滤图标） |
| “此卡的战斗中，对手不能使用事件/助太刀” | `NoEventsOnAttack` / `NoBackupOnAttack` | `CannotUseEvents`/`CannotUseBackup`（那是己方限制） |
| “搭乘 [此卡正面朝上作为其他你的「X」的标记]” | `Act: MarkerSelfUnderOther NameEquals <X> { ... }`（或带费用） | 无 |
| 休息室全部返回卡组洗切 | `Refresh` | 手写 WaitingRoom→Deck 循环（可用但优先 Refresh） |
| 看自己卡组顶至多 3 张，选择 1 张加入手牌、1 张放库存、其余休息室 | `Peek Deck 3; ChooseCardsFromTargets 0 1 Any; MoveCard Hand; TargetLocation ScryArea; ChooseCardsFromTargets 0 1 Any; MoveCard Stock; PutTheRestIntoTheWaitingRoom` | 第二次选择忘记 `TargetLocation ScryArea` |
| “不能进行第 4 次以上攻击” | `TargetLocation Stage; GainEffect { Cont: GiveAll { If Compare AttacksThisTurn 3 OrMore { GainSpecialEffect CannotAttack } } }` | 空着不写 |
| “等级 N 以上获得以下能力” | `Cont: GiveSelf { If Compare MyLevel N OrMore { GainEffect { Act: ... } } }` | 只给原 Act 加 `ActivationRequirement` |
| “触发标记是 [gate] 的高潮时” | `Auto: OnTriggerCheck { IfOther IsClimax && HasTrigger Gate { ... } }` | `OnTriggerCheckClimax`（那是任意高潮） |
| “正好 1 张/2 张” | `TargetLocation Memory; NarrowTargets NameEquals X; If Compare TargetCount N Exactly` | 用 `LocationContains` 凑精确计数 |
| “所有翻出的卡都是 X” | `Mill N; NarrowTargets X; If Compare TargetCount N OrMore` | 只看 `HasTarget` |
| “技能只在本回合登场期间有效” | `Auto: OnPlay { GainEffect { Auto: OnAttack { ... } } }` 或 `Auto: OnAttack { If PlayedThisTurn { ... } }` | 直接写成永久 Auto |
