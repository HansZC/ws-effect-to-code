# CyberWS 卡牌效果代码化指南（面向纯文本 AI）

> 目标：让只能读文字的 AI 能根据卡牌中文/日文效果文本，写出 CyberWS 的 `CardData.txt` 效果代码。
>
> 本指南基于：
> - `Cards/Macross/SE45/CardData.txt`（52 张角色、3 张事件、8 张高潮）
> - `Cards/TouHou Project/S130/CardData.txt`（135 张角色、6 张事件、20 张高潮）
> - `CommonEffects(汉化).txt`（宏库，随附副本：`assets/CommonEffects.txt`）
> - 官方 Documentation 表格（Google Sheets，CyberWS 作者维护）
> - `DebugTools.txt`
>
> 适用版本：CyberWS 0.5 / 0.6.x 语法。旧卡可能使用已弃用写法，见第 15 节。
>
> 如果输入是 TCGToolWS 的卡牌 JSON（含中文 `effect` 文本与 `<img>` 触发图标），先看第 19 节的字段/图标映射方案。

---

## 0. 给 AI 的 10 条硬规则

1. **一张卡是一个块**：以 `Character:` / `Event:` / `Climax:` 开头，以 `EndCard` 结尾。
2. **`Text` 只是显示文本**，引擎不靠它执行；真正生效的是它上面的代码块。`Text` 可以重复，代码才是权威。
3. **效果块只有几种**：`Cont:`（永续）、`Auto:`（自动）、`Act:`（起动）、`Effect:`（事件/延迟效果）、`Act_Backup:`（助太刀）、`HandAction`（替代打出）。
4. **每条效果 = 时机 + 费用 + 条件 + 目标 + 动作**。先确定这五件事，再写代码。
5. **`PayCost` 是“你可以支付”**；不支付就跳过 `{}`。`ForcePayCost` 是强制支付。事件卡的 `Effect:` 本身不是可选，但里面的 `PayCost` 可以是可选。
6. **条件用 `If` / `IfTarget` / `IfOther` / `If HasTarget`**；目标用 `Target...` 选出来，再用 `NarrowTargets` 过滤，再用 `Choose...` 让玩家选择。
7. **能用宏就用宏**：`*MacroName(参数)`。宏定义在随附的 `assets/CommonEffects.txt`（索引：`references/common-effects-index.md`），参数用逗号分隔；卡名里有逗号要写成 `\,`。
8. **逻辑符号**：`&&` = AND（紧绑定），`&&&` = 高优先级 AND / 费用分段，`||` = OR，`|` = 特征/卡名列表里的 OR。
9. **每个效果后面紧跟它的 `Text`**；`Requirement` 放在效果前；`ActivationRequirement`、`InMemory`、`Alarm`、`Quick`、`Slow`、`TimesPerTurn` 放在效果后。
10. **写完必须过校验**：块闭合、`EndCard`、费用 `&&&`、目标存在、X 已赋值、宏参数数量正确。

---

## 1. 文件格式

### 1.1 编码与词法

- 文件为 UTF-8（可带 BOM，读取时用 `utf-8-sig`）。
- `//` 开头是注释，可出现在任意行尾或独立行。
- `{}` 表示一个代码块；可以嵌套。
- 缩进和空格**不参与语义**，但建议用 Tab 保持可读。
- 空行忽略。
- 卡牌之间不需要分隔符；`EndCard` 就是结束标记。
- 同一个文件可以包含任意数量的卡牌块。
- 卡牌数据放在 `Cards/<作品>/<系列>/CardData.txt`；同一系列的所有卡通常写在同一个文件。

### 1.2 卡牌块骨架

> 以下骨架列的是“可能出现的字段”，不是每张卡都必须全部写；按卡面保留需要的字段。注释只用于说明，不要照抄进文件。

**角色卡：**

```text
Character: MDE/SE45-01
Name “りんごが大好きニューフェイス”フレイア
Image MDE_SE45_01
Color Y
Level 0
Cost 0
Power 500
Soul 1
Trigger Soul
Trait1 音楽
Trait2 ワルキューレ
Combo AXIA〜ダイスキでダイキライ〜
Army
DeckLimit 4
SharedDeckLimit 另一张卡名
[效果块...]
Text ...
EndCard
```

**事件卡：**

```text
Event: MDE/SE45-21
Name いつかこの声が果るその日まで
Color Y
Level 2
Cost 0
Requirement StageContains 1 HasTrait 音楽|パイロット
Counter
Effect:
{
    ...
}
Text ...
EndCard
```

**高潮卡：**

```text
Climax: MDE/SE45-22
Name AXIA〜ダイスキでダイキライ〜
Color Y
*ChoiceClimax
Text 【永】【Link】 超時空ヴィーナス
Trait1 Link
EndCard
```

**最小角色卡（只保留必填字段）：**

```text
Character: TEST/001
Name Test
Color Y
Level 0
Cost 0
Power 1000
Trait1 Test
Text 测试卡
EndCard
```

---

## 2. 卡头字段参考

| 字段 | 语法 | 说明 |
|---|---|---|
| 卡类型 | `Character: [ID]` / `Event: [ID]` / `Climax: [ID]` | 开始一张卡；ID 用作品/系列/编号 |
| `Name` | `Name 卡名` | 卡名不能含下划线或竖线；中文/日文原名照抄 |
| `Image` | `Image 文件名` | 可选；默认卡号 `/`、`-` 换 `_` |
| `Color` | `Color R/Y/B/G` | 必须用单字母 |
| `Level` | `Level 0` | 角色/事件用；高潮通常省略 |
| `Cost` | `Cost 0` | 角色/事件用；高潮通常省略 |
| `Soul` | `Soul 1` | 角色基础魂；样本中省略按 1；可写 0/2 |
| `Power` | `Power 5000` | 角色力量 |
| `Combo` | `Combo 高潮卡名` | CX 联动；可多行写多个 |
| `Army` | `Army` | 同名卡在卡组中不限张数 |
| `DeckLimit` | `DeckLimit 4` | 同名卡最多 N 张 |
| `SharedDeckLimit` | `SharedDeckLimit 卡名` | 与另一张卡共享 4 张上限 |
| `Trait1/2/3` | `Trait1 音楽` | 特征 |
| `Trigger` | `Trigger Soul` 等 | 触发图标；角色常用 `Soul` |
| `Backup` | `Backup 2000` | 简单助太刀：自动生成与卡头同费用/同等级限制的助太刀效果；特殊自费/额外效果用 `Auto: OnUseThisCardsBackup` + `ActivationRequirement` 补足，或改完整 `Act_Backup` |
| `Counter` | `Counter` | 事件卡可在反击步骤使用 |
| `Requirement` | `Requirement 条件` | 打出条件；放在效果块前 |
| `ActivationRequirement` | `ActivationRequirement 条件` | 起动/助太刀的发动条件；放在效果块后 |
| `ActivationRequirement_Other` | `ActivationRequirement_Other 条件` | 自动能力额外条件，取决于触发它的卡 |
| `ActivationRequirement_By` | `ActivationRequirement_By 条件` | 自动能力额外条件，取决于当时结算效果的卡 |
| `ActivationRequirement_ByEffectWith` | `ActivationRequirement_ByEffectWith 文本` | 自动能力额外条件，取决于效果文本 |
| `InMemory` | `InMemory` | 上面的自动/起动效果只能在回忆区触发 |
| `Alarm` | `Alarm` | 上面的自动/起动效果只能在时钟顶触发；永续用 `Cont: Alarm` |
| `InWaitingRoom` | `InWaitingRoom` | 上面的自动效果在休息室触发 |
| `InLevel` | `InLevel` | 上面的自动/起动效果在等级区触发 |
| `InHand` | `InHand` | 上面的起动能力从手牌使用 |
| `Tag` | `Tag WantOpponentReverse` | 给 AI 的辅助标签（如 `WantOpponentReverse`）；不影响规则，但官方参考卡表有则应保留 |
| `Clone` | `Clone 卡号` | 复制另一张卡（除图像和 ID）；替代异画 |
| `ConditionalTrigger` | `ConditionalTrigger Choice LocationContains Climax 1 HasTrigger Choice` | 满足条件时这张卡（含所有区域）获得触发图标；图标带魂触发时用 `LoneStandby`/`LoneGate` 等 |
| `CustomTriggerIcon` | `CustomTriggerIcon 名称` | 自定义触发图标（Blau/mod） |
| `CustomTriggerEffect` | `CustomTriggerEffect { ... }` | 自定义触发图标的效果 |
| `CustomTriggerSoul` | `CustomTriggerSoul` | 自定义触发图标附带魂触发 |
| `HandAction` | `HandAction Send 1 WaitingRoom NameEquals <卡名>` | 替代打出方式；后面直接跟 `{ TargetSelf; PlaceOnStage ... }`；用 `ActivationRequirement` 检查等级/颜色；弃牌费用不能弃到自身 |
| `Quick` | `Quick` | 上面的自动效果立即结算，不询问顺序 |
| `Slow` | `Slow` | 上面的自动效果最后结算，不询问顺序 |
| `Instant` | `Instant` | 上面的效果最先结算，无视回合玩家优先权 |
| `TimesPerTurn` | `TimesPerTurn 1` | 上面的起动/自动效果每回合最多 N 次 |
| `UsesPerTurn` | `UsesPerTurn 1` | 新的“每回合可选择使用次数”，配合 `MarkUsed`/`AskToUse`/`PayCost` |
| `UntilEndOfOpponentsTurn` | `UntilEndOfOpponentsTurn` | 让下一条“持续到回合结束”的修改持续到对手回合结束 |
| `EndCard` | `EndCard` | 结束一张卡并做错误检查 |

### 2.1 `Text` 与 `EffectText` 的位置规则

- `Text` 放在某个效果块后面 → 这段文字属于该效果。
- `Text` 放在任何效果块之前 → 这段文字属于整张卡（卡面文本）。
- `EffectText` 与 `Text` 类似，但**不会显示在卡牌预览**；用于“同一个效果被多个条件复用”的情况。
- 一个效果可以有多行 `Text`，引擎会拼接显示；不要把关键代码写进 `Text`。
- `Text` 可以包含 HTML 标签（如 `<b>ASSIST</b>`），引擎会按 HTML 显示；照抄即可。

### 2.2 区域名（Location）粒度

不要只写 `Stage` / `Backstage` 粗粒度；引擎支持以下精细位置：

| 类别 | 可用区域名 |
|---|---|
| 己方舞台 | `Stage`、`CenterStage`（前列整行）、`LeftCenterStage`、`MiddleCenterStage`、`RightCenterStage`、`Backstage`（后列整行）、`LeftBackStage`、`RightBackStage` |
| 对手舞台 | `OpponentStage`、`OpponentCenterStage`、`OpponentLeftCenterStage`、`OpponentMiddleCenterStage`、`OpponentRightCenterStage`、`OpponentBackstage`、`OpponentLeftBackStage`、`OpponentRightBackStage` |
| 其他己方区域 | `Deck`、`WaitingRoom`、`Hand`、`Clock`、`Stock`、`Level`、`Memory`、`Climax`、`Marker`、`ScryArea` |
| 对手其他区域 | `OpponentDeck`、`OpponentWaitingRoom`、`OpponentHand`、`OpponentClock`、`OpponentStock`、`OpponentLevel`、`OpponentMemory`、`OpponentClimax`、`OpponentMarker`、`OpponentScryArea` |

- `InLocation CenterStage` = 位于前列任意位置；`InLocation MiddleCenterStage` = 正好在中央前列。
- `TargetLocation CenterStage` = 目标为前列全员；`TargetLocation Marker` = 这张卡下方的标记。
- `LocationContains CenterStage 1 ...` 检查前列有 1 张以上；`LocationContainsOrLess CenterStage 0 ...` 常用于“前列没有其他角色”。

---

## 3. 效果块类型

| 写法 | 含义 | 例子 |
|---|---|---|
| `Cont: GiveSelf { ... }` | 永续，作用于自身 | `Cont: GiveSelf { GainPower 1000 }` |
| `Cont: GiveAll { ... }` | 永续，作用于自己舞台全体 | `Cont: GiveAll { GainPower 500 }` |
| `Cont: Assist { ... }` | 应援，作用于后列前方角色 | `Cont: Assist { GainPower 500 }` |
| `Cont: GiveFacing { ... }` | 永续，作用于正对面的对手角色 | `Cont: GiveFacing { LosePower 1000 }` |
| `Cont: Global { ... }` | 永续，作用于双方舞台所有符合条件的角色 | `Cont: Global { If InLocation OpponentStage { LosePower 1000 } }` |
| `Cont: InHand { ... }` | 在手牌中生效（改等级/费用/颜色等） | `Cont: InHand { LoseLevel 1 }` |
| `Cont: GiveHand { ... }` | 给手牌中的卡附加效果 | 常见于“手牌中这张卡获得助太刀” |
| `Cont: GiveSelfEverywhere { ... }` | 在任意区域都作用于自身 | 记忆/休息室中的自身效果 |
| `Auto: [时机] { ... }` | 自动能力 | `Auto: OnPlay { ... }` |
| `Act: [费用] { ... }` | 起动能力 | `Act: RestSelf { ... }` |
| `Effect: { ... }` | 事件卡效果，或 `ScheduleEffect` 里的延迟效果 | `Effect: { DrawCard }` |
| `Act_Backup: [费用] { ... }` | 手动定义助太刀 | `Act_Backup: 1 { TargetMyCharacterInBattle GainPower 2000 }` |
| `Encore [费用]` + 空 `{}` | 再演能力 | `Auto: Encore Discard 1 IsCharacter { }` |
| `HandAction [费用] { ... }` | 替代打出方式 | 从手牌放置自身/打出事件 |
| `*MacroName(...)` | 插入宏 | `*PowerOnMyTurn(1000)` |

### 3.1 自动能力的时机

`Auto:` 后面必须跟一个合法时机名（见第 4 节）。可以写多个时机，用 `|` 连接，例如：

```text
Auto: OnPlay|OnAttack
```

注意：`|` 两边不能有空格，因为第一个空格开始就是参数。

### 3.2 起动能力的费用

`Act:` 后面直接写费用字符串，例如：

```text
Act: RestSelf
Act: 1 RestSelf
Act: 1 Rest 2 Any
Act: Discard 1 Any SendSelf WaitingRoom
Act: SendSelf WaitingRoom
```

费用语法见第 5 节。

### 3.3 事件卡

事件卡的 `Effect:` 在打出时结算。`Counter` 只加在事件卡头，表示反击步骤可用。事件卡也可以有 `Cont: InHand`（改颜色/费用）或 `Cont: GiveSelfEverywhere`（在回忆区时生效）。

### 3.4 高潮卡

高潮卡通常直接用宏：

```text
*2SoulClimax
*ChoiceClimax
*DoorClimax
*GateClimax
*StandbyClimax
*WindClimax
*BarClimax
*BookClimax
*BagClimax
*ShotClimax
*1K1Climax
*DrawClimax
```

宏会自带 `Trigger`、`Cont`、`Tag`，有的还自带 `Color`。如果不用宏，就显式写：

```text
Climax: THP/S130-058
Name 疾風「風神少女」
Color G
Trigger DoubleSoul
Auto: OnPlay
{
    AIChoice RemoveFromWaitingRoom
    SearchWaitingRoomForTarget Compare ThatCardsLevel 1 OrLess && IsCharacter
    MoveCard Stock
    TargetLocation Stage
    GainSoul 1
}
Text 【自】这张卡从手牌放置到高潮区时，你从自己的休息室选择至多1张等级1以下的角色卡放置到费用区，自己的全部角色，那个回合中，灵魂值+1。
EndCard
```

### 3.5 自定义触发（CustomTriggerIcon / CustomTriggerEffect）

部分新图标（如 `Recovery` 治、`Focus` 集）不是内置触发名，必须**在文件最顶部、第一张卡之前**定义；卡牌用 `Trigger <图标名>`。文件级定义在所有卡牌之外。

```text
CustomTriggerIcon Recovery
CustomTriggerEffect Recovery
{
    Question 是否回复血量或选择费用0的角色卡返回手牌？
    If Yes
    {
        MultipleChoiceQuestion 以下2个效果中你选择1个执行。\n1.你将时计区底至多1张卡，放置到休息室。\n2.你从休息室选择至多1张费用0的角色卡，返回手牌。|1|2
        If Answer 0
        {
            Question 是否回血?
            If Yes
            {
                TargetBottom Clock 1
                MoveCard WaitingRoom
            }
        }
        If Answer 1
        {
            SearchWaitingRoom IsCharacter && Compare ThatCardsCost 0 OrLess
        }
    }
}

Climax: PRS/S138-056
Name BE YOUR TRUE MIND.
Color G
Trigger Recovery
Text 「治」这张卡被触发时，你将自己时计区底至多1张卡，放置到休息室或者，选择自己休息室至多1张费用为0的角色卡，返回手牌。
Cont: GiveAll
{
    GainPower 1000
    GainSoul 1
}
Text 【永】你的全部角色战斗力+1000，灵魂值+1。
EndCard
```

- `Focus` 同理：`CustomTriggerIcon Focus` + `CustomTriggerEffect Focus { ... }` + 卡头 `Trigger Focus`。
- 其他卡可以用 `HasTrigger Recovery` / `HasTrigger Focus` 检查这些图标。
- 可加 `CustomTriggerSoul` 给自定义图标附带魂触发；默认没有。
- **不要**把 `recovery` 高潮写成 `*DoorClimax`：Recovery（回血/费用 0 角色回手）与 Door（休息室角色回手）语义不同。

### 3.6 关键词：CHANGE / 变身 / SHIFT / 助太刀

- **CHANGE / 变身（中文/日文文本写“变身”“CHANGE”）**：通常是自动能力，在对应时机（常见 `StartClimaxPhase`）支付费用把此卡返回手牌/送休息室，再从手牌选 1 张符合条件的卡放到此卡原来的位置：

```text
Auto: StartClimaxPhase
{
    PayCost SendSelf Hand
    {
        SearchLocationForTargets Hand 0 1 HasTrait Quintuplets
        Change
    }
}
```

- **变身替换源是“此卡下方的指示物”或休息室时**（卡文：“你可以从此卡的指示物或自己的休息室中选择1张「X」……”）：**不要直接 `Fusion`**——替换源本身是标记时，`Fusion` 的“把替换卡放到此卡位置”前提不成立，摆放/归属容易出错。改用 Exchange 流程（§12.73）：先把选中的指示物 `MoveCard ScryArea` 解除标记从属，再 `SaveTargets → AddSelfToTargets → Exchange → TargetSelf → MarkerTargetsUnderSavedTarget_FaceUp → LoadTargets → Rest`。可选分支先 `TargetSelf; IfTarget HasMarker` 判断有无指示物，再决定是否提供“指示物/休息室”二选一。
- **SHIFT（换时计区卡）** 是另一个关键词，用 `Auto: Shift { If Compare MyLevel N OrMore { Shift } }`，或直接 `*ClockShift(LEVEL,COLOR)`。不要把它和“变身/CHANGE”混用。
- **搭乘 / 骑乘（标记作为费用）**：卡文“搭乘 [此卡正面朝上作为其他你的「X」的标记]”常用 `Act: MarkerSelfUnderOther NameEquals <X> { ... }` 实现；作为费用时也可写 `PayCost MarkerSelfUnderOther NameEquals <X>` / `Act: 1 MarkerSelfUnderOther NameEquals <X>`。官方文档也列出 `MarkerSelfUnderOther_FaceUp [条件]` / `MarkerSelfUnderOther_FaceDown [条件]`；优先沿用同卡表写法，`NameEquals` 前是否加 `Other` 按卡文/参考卡表。
- **助太刀**：角色卡头 `Backup N` 会按卡头费用/等级自动生成标准助太刀。若卡文有额外效果/费用，官方参考卡表通常仍写 `Backup N`，再写 `Auto: OnUseThisCardsBackup`（内部可含 `PayCost ...`、`If ...` 等）、`Quick`、`ActivationRequirement`；无法完全表达时保留参考写法并在注释/报告中说明。角色卡不要加 `Counter`。

---

## 4. 常用时机（Auto 标签）

> 这是两份卡表出现过的时机，加上最常见的一批。官方表还有更多；遇到新卡先查官方表。

### 4.1 登场 / 放置

| 时机 | 含义 |
|---|---|
| `OnPlay` | 这张卡从手牌放置到舞台时 |
| `OnPlayedNormally` | 这张卡被正常打出（不是被效果放置）时 |
| `PlacedBy [卡名/效果文本]` | 被指定卡/指定效果放置到舞台时 |
| `PlacedBy Standby` | 被待机（standby）触发效果放置到舞台时；实参是触发图标名，不是宏名（`PlacedBy StandbyClimax` 不存在） |
| `OnPlay` / `PlacedBy 卡名` | 上面两者之一 |
| `OnPlacedOnStageFromWaitingRoom` | 从休息室放置到舞台时 |
| `OnPlacedOnStageFromMemory` | 从回忆区放置到舞台时 |
| `OnPlacedOnStageFromDeck` | 从卡组放置到舞台时 |
| `OnOtherPlacedOnStageFromHand` | 其他角色从手牌放置到舞台时 |
| `OnOtherPlacedBy [卡名]` | 其他角色被指定卡放置时 |
| `OnOtherPlacedBy Standby` / `OnOpponentPlacedBy Standby` | 其他/对手角色被待机触发效果放置到舞台时 |

> 多个时机用竖线连接，竖线两边不能有空格：`Auto: OnPlay|OnAttack`、`Auto: OnPlay|PlacedBy 卡名`。

### 4.2 离场

| 时机 | 含义 |
|---|---|
| `OnSentFromStageToWaitingRoom` | 这张卡从舞台进休息室时 |
| `OnOtherSentFromStageToWaitingRoom` | 其他己方角色从舞台进休息室时 |
| `OnLeaveStage` | 这张卡离开舞台时 |
| `OnOtherLeavesStage` | 其他己方角色离开舞台时 |
| `OnSentFromStageToElsewhere [Location]` | 这张卡从舞台进指定区域（非休息室）时 |
| `OnBecomeMarkerFromStage` | 这张卡从舞台成为标记时 |
| `OnGainMarker` | 这张卡获得标记时 |

### 4.3 回合 / 阶段

| 时机 | 含义 |
|---|---|
| `StartDrawPhase` | 你的抽牌阶段开始时 |
| `StartClockPhase` | 你的时钟阶段开始时 |
| `StartMainPhase` | 你的主要阶段开始时 |
| `StartClimaxPhase` | 你的高潮阶段开始时 |
| `StartAttackPhase` | 你的攻击阶段开始时 |
| `StartEncoreStep` | 任一玩家再演步骤开始时 |
| `StartEncorePhase` | 同上；样本中使用的别名 |
| `StartMyEncoreStep` | 你的再演步骤开始时 |
| `StartMyEncorePhase` | 同上；样本中使用的别名 |
| `StartOpponentDrawPhase` | 对手抽牌阶段开始时 |
| `StartOpponentClimaxPhase` | 对手高潮阶段开始时 |
| `StartOpponentAttackPhase` | 对手攻击阶段开始时 |
| `StartOpponentEncoreStep` | 对手再演步骤开始时 |
| `EndOfTurn` | 任一玩家回合结束时 |
| `EndOfMyTurn` | 你的回合结束时 |
| `EndOfOpponentsTurn` | 对手回合结束时 |
| `OnRefresh` / `OnOpponentRefresh` | 你/对手刷新后 |
| `OnLevelUp` / `OnOpponentLevelUp` | 你/对手升级时 |
| `OnDrawCard` / `OnOpponentDrawCard` | 你/对手抽牌时 |
| `OnClimaxPlay` | 你打出高潮时 |
| `OnOpponentClimaxPlay` | 对手打出高潮时 |
| `OnSpecificClimaxPlay [卡名]` | 你打出指定高潮时；CX 联动首选写法（卡头同时写 `Combo [卡名]`） |
| `FirstTurnOfGame`（条件） | 游戏第一回合、你是先攻 |

### 4.4 攻击

| 时机 | 含义 |
|---|---|
| `OnAttack` | 这张卡攻击时 |
| `OnOtherAttacks` | 你的其他角色攻击时 |
| `OnOtherCharacterAttacks` | 同上；样本中使用的别名 |
| `OnEndOfAttack` | 这张卡攻击结束时 |
| `OnEndOfOtherCharactersAttack` | 你的其他角色攻击结束时 |
| `OnFrontalAttack` | 这张卡正面攻击时 |
| `OnSideAttack` | 这张卡侧面攻击时 |
| `OnDirectAttack` | 这张卡直接攻击时 |
| `OnFrontalAttacked` | 这张卡被正面攻击时 |
| `OnSideAttacked` | 这张卡被侧面攻击时 |
| `OnAttacked` | 这张卡被正面或侧面攻击时 |
| `OnOtherFrontalAttacked` | 你的其他角色被正面攻击时 |
| `OnOtherAttacked` | 你的其他角色被攻击时 |
| `OnFacingAttacks` | 正对面的角色攻击时 |
| `OnOpponentAttacks` | 对手角色攻击时 |
| `OnEndOfOpponentsAttack` | 对手角色攻击结束时 |
| `OnEndOfBattleOpponentsAttack` | 这张卡的战斗对手攻击结束时 |
| `OnOpponentDirectAttacks` | 对手直接攻击时 |
| `OnOpponentSideAttacks` | 对手侧面攻击时 |

### 4.5 倒置 / 横置 / 竖置

| 时机 | 含义 |
|---|---|
| `OnReversed` | **这张卡**倒置时（不是战斗对手） |
| `OnReversedInBattle` | 这张卡在战斗中倒置时 |
| `OnReverseOpponent` | **这张卡的战斗对手**倒置时（官方常用） |
| `OnOpponentReverse` | 同上；与 `OnReverseOpponent` 同义的常用写法，二者不要与 `OnReversed` 混淆 |
| `OnReverseOpponent_Conditional [条件]` | 指定条件的战斗对手倒置时 |
| `OnOtherReversed` | 你的其他角色倒置时 |
| `OnOtherOpponentReversed` | 你的其他角色的战斗对手倒置时 |
| `OnAnyOpponentReversed` | 对手任意角色倒置时 |
| `OnOpponentRest` | 对手竖置角色横置时 |
| `OnRested` | 这张卡横置时 |
| `OnStand` | 这张卡竖置时 |
| `OnOtherRest` / `OnOtherStand` | 你的其他角色横置/竖置时 |
| `OnRestedToPayActCost` | 这张卡被横置支付起动费用时 |
| `OnRestedToPayAutoCost` | 这张卡被横置支付自动费用时 |

### 4.6 伤害 / 触发

| 时机 | 含义 |
|---|---|
| `OnDamageCancel` / `OnDamageCanceled` | 这张卡造成的伤害被取消时 |
| `OnDamageNotCanceled` | 这张卡造成的伤害未被取消时 |
| `OnReceiveDamage` | 你受到未被取消的伤害时 |
| `OnCancel` | 你受到的任意伤害被取消时 |
| `OnOpponentReceiveDamage` | 对手受到未被取消的伤害时 |
| `OnOpponentCancel` | 对手受到的伤害被取消时 |
| `OnTriggerCheck` | 你任意角色触发检查时 |
| `OnTriggerCheckClimax` | 你任意角色触发检查翻到高潮时 |
| `OnThisTriggerCheck` | 这张卡的触发检查时 |
| `OnOpponentTriggerCheck` | 对手角色触发检查时 |
| `OnDamageDealtByCharacterFacingThisCanceled` | 这张卡的战斗中，对面角色造成的伤害被取消时 |
| `OnDamageDealtByCharacterFacingThisNotCanceled` | 这张卡的战斗中，对面角色造成的伤害未被取消时 |

### 4.7 其他

| 时机 | 含义 |
|---|---|
| `OnUseThisCardsBackup` | 你使用这张卡的助太刀时 |
| `OnUseThisCardsAct` | 你使用这张卡的起动能力时 |
| `OnUseThisCardsAuto` | 你支付这张卡的自动能力费用时 |
| `OnUseAct` | 你使用起动能力时 |
| `OnUseBackup` | 你使用其他卡的助太刀时 |
| `OnUseEvent` | 你打出事件卡时 |
| `OnUseBrainstorm` | 你使用集中时 |
| `OnBrainstormSuccess` / `OnBrainstormFailure` | 集中翻到/没翻到高潮时 |
| `OnUseEncore` | 你支付再演费用时 |
| `OnUseChange` | 你使用 CHANGE 时 |
| `OnUseResonate` | 你支付共鸣费用时 |
| `OnUseAccelerate` | 你支付加速费用时 |
| `OnCardEntersClock` | 任意卡进入你的时钟时 |
| `OnCardMoves` | 任意卡因效果移动舞台位置时 |
| `OnGainMarker` | 这张卡获得标记时 |
| `OnLoseMarker` | 这张卡的标记离开时 |
| `OnCustomEvent [事件名]` | 由 `TriggerCustomEvent [事件名]` 触发的自定义事件（配合 `GainEffect` 使用） |
| `Shift` | SHIFT 关键词能力（主要阶段开始时把手牌同色卡与时计区此卡交换；内部写 `Shift` 命令） |
| `Encore [费用]` | 再演能力（必须空块） |

> 常见混淆：`OnReversed` = 自身倒置；`OnReverseOpponent` / `OnOpponentReverse` = 战斗对手倒置；`OnOtherOpponentReversed` = 其他己方角色的战斗对手倒置。写错会造成语义相反。

---

## 5. 费用语法

### 5.1 总规则

- 费用字符串写在 `Act:`、`Act_Backup:`、`PayCost`、`HandAction` 后面。
- **库存费用**写成数字，放在最前面；其余费用用空格分隔。
  - `PayCost 1 Discard 1 Any` = 支付 1 库存 + 弃 1 张任意手牌。
  - `PayCost 2 Discard 2 Any &&& Send 1 WaitingRoom Other && HasTrait 幻想郷` = 2 库存 + 弃 2 + 送 1 个其他《幻想郷》角色进休息室。
- **以条件或卡名结尾的费用后面要加 `&&&`**，除非它是最后一个费用，或条件是 `Any`。
  - 正确：`PayCost 1 Discard 1 HasTrait 幻想郷 &&& SendSelf WaitingRoom`
  - 错误：`PayCost 1 Discard 1 HasTrait 幻想郷 SendSelf WaitingRoom`（引擎会把后面当成特征的一部分）
- `OR` 表示“或者”的替代费用；在 `PayCost` 前一行用 `CostOptions 文本|文本` 定义按钮文字。
- `Discard [N] [条件]` 的 N 也可以是 `X`（如 `Discard X Any`），只要 X 在之前已设置。
- `SendClimax [Location]` 只把高潮区的 1 张高潮送走，**不能附加卡名过滤**；需要限定卡名时靠外层的 `If Climax X` / `Combo X` / 卡文条件，不要写 `SendClimax WaitingRoom NameEquals X`。
- `Any` 表示不限制。

### 5.2 费用命令表

| 费用写法 | 含义 |
|---|---|
| `[数字]` | 支付 N 库存（送到休息室） |
| `Discard [N] [条件]` | 弃 N 张满足条件的手牌 |
| `RestSelf` | 横置这张卡 |
| `Rest [N] [条件]` | 横置 N 个满足条件的己方角色 |
| `SendSelf [Location]` | 把这张卡从舞台送到指定区域 |
| `Clock` | 把卡组顶 1 张放入时钟 |
| `HandClock [条件]` | 把手牌 1 张满足条件的卡放入时钟 |
| `StockClock` | 把库存顶 1 张放入时钟 |
| `Send [N] [Location] [条件]` | 把 N 个满足条件的己方舞台角色送到指定区域 |
| `SendToBottom [N] [Location] [条件]` | 同上，送到指定区域底部 |
| `SendClimax [Location]` | 把高潮区的 1 张高潮送到指定区域 |
| `SendMarker [Location]` | 把这张卡下 1 个标记送到指定区域 |
| `SendMarkers [N] [Location]` | 把这张卡下 N 个标记送到指定区域 |
| `SendFromHand [N] [Location] [条件]` | 把手牌 N 张满足条件的卡送到指定区域 |
| `Resonate [卡名]` | 公开手牌 1 张指定卡名的卡（不弃） |
| `ExchangeStandingWithThis` | 把己方舞台 1 个竖置角色与这张卡交换 |
| `MarkerFromMemory_FaceDown [N] [条件]` | 从回忆区选 N 张满足条件的卡里侧放到这张卡下作标记 |
| `MarkerFromMemory_FaceUp [N] [条件]` | 同上，表侧 |
| `MarkerFromWaitingRoom_FaceDown [N] [条件]` | 从休息室选 N 张满足条件的卡里侧作标记 |
| `MarkerFromWaitingRoom_FaceUp [N] [条件]` | 同上，表侧 |
| `MarkerSelfUnderOther_FaceUp [条件]` | 把这张卡表侧放到满足条件的角色下作标记 |
| `MarkerSelfUnderOther_FaceDown [条件]` | 同上，里侧 |
| `MarkerOtherUnderThis_FaceDown [N] [条件]` | 选 N 个其他角色里侧放到这张卡下作标记 |
| `MarkerOtherUnderThis_FaceUp [N] [条件]` | 同上，表侧 |
| `ShuffleFromWaitingRoom [N] [条件]` | 把休息室 N 张满足条件的卡洗回卡组 |
| `HandStock` | 把手牌 1 张放入库存（不公开） |
| `SendFromWaitingRoom [N] [Location] [条件]` | 把休息室 N 张满足条件的卡送到指定区域（例：休息室 2 张角色卡洗回卡组 = `PayCost SendFromWaitingRoom 2 Deck IsCharacter`） |
| `SendFromWaitingRoomToBottom [N] [Location] [条件]` | 同上，送到指定区域底部 |
| `SendFromMemoryToWaitingRoom [N] [条件]` | 把回忆区 N 张满足条件的卡送到休息室 |
| `SendFromLocationToLocation [From] [To] [N] [ToTop] [条件]` | 通用区域移动费用 |
| `ClockToBottom` | 把卡组顶 1 张放到时钟底 |
| `FlipSelfFaceDown` | 把这张卡翻面（只能在回忆/时钟/等级/标记区） |
| `FlipCardsFaceDown [N] [Location] [条件]` | 翻面 N 张 |
| `FlipCardsFaceUp [N] [Location]` | 翻回正面 N 张 |
| `RevealFromHand [N] [条件]` | 公开手牌 N 张满足条件的卡（注意：不如 Resonate 安全） |
| `MarkerFromHand_FaceDown [N] [条件]` | 从手牌选 N 张里侧作标记 |
| `MarkerFromHand_FaceUp [N] [条件]` | 从手牌选 N 张表侧作标记 |

### 5.3 可选费用

```text
PayCost 1 Discard 1 Any
{
    DrawCard
}
```

- 玩家可以选择不支付；不支付则整个 `{}` 不执行。
- 需要在“不支付”时做别的事，可在 `PayCost` 块后加 `Else { ... }`。
- `ForcePayCost` 不询问，直接支付；用于把“费用式效果”写得更简单。

### 5.4 费用与 `&&&` 的正误

```text
// 正确：Discard 以 Any 结尾，后面可以不加 &&&
PayCost 1 Discard 1 Any
{
    ...
}

// 正确：Discard 以特征结尾，后面必须 &&&
PayCost 1 Discard 1 HasTrait 幻想郷 &&& SendSelf WaitingRoom
{
    ...
}

// 正确：Resonate 以卡名结尾，后面必须 &&&
PayCost Resonate “りんごが大好きニューフェイス”フレイア &&& SendSelf WaitingRoom
{
    ...
}
```

---

## 6. 条件语法

### 6.1 逻辑运算符与优先级

| 符号 | 含义 | 说明 |
|---|---|---|
| `&&` | AND | 绑定较紧；在“以条件参数结尾”的语句里，只 AND 该参数，不 AND 整个 If |
| `&&&` | 高优先级 AND / 费用分段 | 允许一个 `If` 里出现多个 `StageContains` 等；在 `PayCost` 里是费用分段 |
| 逻辑或（双竖线） | OR | 先按双竖线分段，再处理 `&&`；例如 `a && b` 或 `Not c && d` 解析为 `(a and b) or ((not c) and d)` |
| 高优先级逻辑或（三竖线） | 高优先级 OR | 先按三竖线分段，再处理其他 |
| `Not` | 取反 | `Not CardPosition Reverse` |
| `\|` | 列表 OR | 只用于特征/卡名列表，如 `HasTrait 音楽\|パイロット`、`NameEquals A\|B` |

> 没有括号。复杂逻辑请拆成嵌套 `If`，不要硬写长表达式。

### 6.2 常用条件

| 条件 | 含义 |
|---|---|
| `Any` | 永远真 |
| `HasTarget` | 当前目标列表非空 |
| `IfTarget [条件]` | 从目标列表第一张的角度判断；没有目标为假 |
| `IfOther [条件]` | 从触发这个自动效果的卡的角度判断 |
| `IfOwner [条件]` | 从**永续效果所属的卡**的角度判断（`Cont` 作用到别人时用） |
| `MyCard` | 这张被影响的卡属于你（多用于 `Cont: Memory` 等全局作用域过滤己方卡） |
| `IfThatCard [条件]` | 旧写法；官方已标记为易混淆，新代码用 `IfTarget` |
| `Compare [值A] [值B] [OrMore/OrLess/Exactly/GreaterThan/LessThan]` | 比较两个值；`OrLess`/`OrLower`、`OrMore`/`OrHigher` 均被引擎接受，优先沿用参考卡表写法 |
| `StageContains [N] [条件]` | 你的舞台上有 N 个以上满足条件的角色；可嵌套 `Compare ThatCardsLevel N OrMore/OrHigher`，如 `StageContains 1 Compare ThatCardsLevel 3 OrMore` |
| `StageContainsOrLess [N] [条件]` | 你的舞台上有 N 个以下满足条件的角色 |
| `AllYourCharacters [条件]` | 你舞台所有角色都满足条件；**没有角色时返回 false**。官方卡表仍常用它写“你的角色全部是 X”；如需非空语义可写 `Not StageContains 1 Not <条件>` |
| `LocationContains [区域] [N] [条件]` | 指定区域有 N 张以上满足条件的卡 |
| `LocationContainsOrLess [区域] [N] [条件]` | 指定区域有 N 张以下满足条件的卡 |
| `LocationContainsWithDifferentNames [区域] [N] [条件]` | 指定区域有 N 张以上**卡名不同**且满足条件的卡 |
| `HandContains [N] [条件]` | 手牌有 N 张以上满足条件的卡 |
| `Climax [卡名]` | 你的高潮区有指定卡名的高潮 |
| `HasTrait [特征]` | 这张卡有该特征；`\|` 表示 OR；`None` 表示无特征；宏参数常传 `Any` 表示无特征限制 |
| `NameEquals [卡名]` | 卡名完全相同 |
| `NameContains [字符串]` | 卡名包含该词（整词匹配） |
| `PrintedNameEquals` / `PrintedNameContains` | 只看印刷名，忽略获得的名字 |
| `IsClimax` / `IsCharacter` / `IsEvent` | 卡的种类 |
| `ColorIs` / `IsColor [Red/Green/Blue/Yellow]` | 卡的颜色；必须写全名 `Red`/`Green`/`Blue`/`Yellow`，不能写单字母（多条件时用 `||`） |
| `InLocation [区域]` | 这张卡在指定区域 |
| `OnStage` | 这张卡在舞台 |
| `CardPosition [Stand/Rest/Reverse]` | 这张卡的配置状态 |
| `MyTurn` / `OpponentsTurn` | 这张卡的所有者是否为回合玩家 |
| `Other` | 这张卡不是效果持有者（用于 `GiveAll` 排除自身） |
| `CanMove` | 这张卡没有被效果禁止移动 |
| `CanAttack` / `CanReverseOpponent` | 引擎计算的布尔值 |
| `HasTrigger [图标]` | 目标卡有指定触发图标；`Soul` 对任何含魂触发的高潮都为真 |
| `HasTempLabel [标签]` | 有 `TempLabel` 添加的临时标签 |
| `InSavedTargets` | 在 `SaveTargets` 保存的列表里 |
| `HasMarker` / `HasMarkerWhere [条件]` | 有标记 / 有满足条件的标记 |
| `Facing [条件]` | 正对面的角色满足条件 |
| `FacingIsEmptyOrReversed` | 正对面没有角色，或正对面角色倒置（且这张卡在前列中央） |
| `InBattle` | 这张卡在战斗中 |
| `DirectAttacking` / `SideAttacking` / `FrontalAttacking` | 当前攻击类型 |
| `Phase [Stand/Draw/Clock/Main/Climax/Attack/Encore/End]` | 当前阶段 |
| `CombatStep [Declaration/Trigger/Counter/Damage/Battle/End]` | 当前战斗步骤 |
| `Answer [N]` | 上一个多选问题的答案是第 N 个（从 0 开始） |
| `Yes` / `No` | 上一个是非问题的回答 |
| `FirstTurnOfGame` | 游戏第一回合且你是先攻 |
| `EarlyPlay` | 这张卡等级高于其所有者等级 |
| `PlayedThisTurn` | 这张卡是本回合从手牌放置到舞台的 |
| `ClockedThisTurn` | 回合玩家本回合时钟阶段放过卡 |
| `With [字符串]` | 卡的效果文本包含该字符串（区分大小写，含获得的效果） |
| `SameNameAsThis` / `SameNameAsTarget` / `SameNameAsSavedTarget` | 同名判断 |
| `SameNameAsCardInWaitingRoom` | 休息室有同名卡 |
| `SameTraitAsSavedTarget` | 与 `SaveTargets` 保存的卡至少有 1 个相同特征 |
| `RememberedByThisCard` | 在 `RememberTargets` 记住的卡列表中（跨效果） |
| `With BOND` | 卡持有「绊」标记/关键词（**不是** `HasTrait 絆`） |
| `BondTargetOfSavedTarget` | 是保存目标上写的绊对象卡名 |
| `TargetsContain [N] [条件]` / `TargetsContainOrLess [N] [条件]` | 目标中有 N 个以上/以下满足条件 |
| `AllOpponentsReversed` | 对手前列无角色或全部倒置 |
| `HasAppliedEffect [效果名]` | 是否拥有指定特殊效果（如 `IgnoreColorRequirement`） |
| `TargetsContain [N] [条件]` | 目标中有 N 个以上满足条件 |
| `TargetsContainWithDifferentNames [N] [条件]` | 目标中有 N 个以上卡名不同且满足条件 |
| `Brainstormed [条件]` | 集中翻开的卡中至少有 1 张满足条件 |
| `XIsEven` | X 是偶数 |
| `IsAI` | 效果所有者是 AI |
| `FaceUp` / `FaceDown` | 卡在相关区域是否表侧 |
| `CanBeChosen` | 这张卡可以被对手效果选择 |

### 6.3 常用比较值（Comparable）

| 值 | 含义 |
|---|---|
| `X` | 当前 X 变量 |
| `Answer` | 上一个选择/数字答案 |
| `MyLevel` / `OpponentsLevel` | 自己/对手等级区卡数 |
| `Experience` | 自己等级区卡的**等级合计**（不是张数） |
| `ThisCardsLevel` | 这张卡的等级 |
| `ThatCardsLevel` | 被判断/被影响卡的等级 |
| `TargetCardsLevel` | 目标列表第一张的等级 |
| `TotalLevel` | 所有目标的等级合计 |
| `ThisCardsPower` / `ThatCardsPower` / `TargetCardsPower` | 力量 |
| `TotalPower` | 所有目标的力量合计 |
| `ThisCardsSoul` / `ThatCardsSoul` / `TargetCardsSoul` | 魂 |
| `TotalSoul` | 所有目标的魂合计 |
| `ThatCardsCost` / `TargetCardsCost` / `TotalCost` | 费用 |
| `BattleOpponentsLevel` | 战斗对手的等级 |
| `CardsInHand` / `CardsInOpponentsHand` | 手牌数 |
| `CardsInDeck` / `CardsInOpponentsDeck` | 卡组数 |
| `CardsInClock` / `CardsInOpponentsClock` | 时钟数 |
| `CardsInWaitingRoom` / `CardsInOpponentsWaitingRoom` | 休息室数 |
| `CardsInStock` / `CardsInOpponentsStock` | 库存数 |
| `CardsInMemory` / `CardsInOpponentsMemory` | 回忆区数 |
| `ClimaxInWaitingRoom` / `ClimaxInOpponentsWaitingRoom` | 休息室高潮数 |
| `TargetCount` | 当前目标数量 |
| `BrainstormedClimax` | 集中翻到的高潮数 |
| `AttacksThisTurn` | 本回合已宣言的攻击次数 |
| `TurnNumber` | 游戏开始以来的回合数（先攻第一回合为 1） |
| `CancelsThisTurn` / `OpponentCancelsThisTurn` | 本回合伤害取消次数 |
| `EventsPlayedThisTurn` | 本回合打出的事件数 |
| `ActsUsedThisTurn` / `OpponentActsUsedThisTurn` | 本回合起动能力使用次数 |
| `ColorsOnStage` | 自己舞台角色的不同颜色数 |
| `UniqueTraitsOnStage` | 自己舞台角色的不同特征数 |
| `LastDamageGiven` / `LastDamageTaken` | 触发本次能力的伤害量 |
| `TargetsWithDifferentNames` | 目标中不同卡名数量 |
| `TargetCardsOriginalPower` / `TargetCardsOriginalLevel` | 印刷力量/等级 |
| `MarkersUnderThis` / `ThisCardsMarkers` / `TargetCardsMarkers` | 标记数量 |
| `TotalSoulTriggers` | 目标上的魂触发图标总数 |

### 6.4 X 变量

| 命令 | 含义 |
|---|---|
| `SetXValue [值/比较值]` | X = 值 |
| `AddToXValue [值/比较值]` | X += 值 |
| `SubtractFromXValue [值/比较值]` | X -= 值 |
| `MultiplyXValue [值/比较值]` | X *= 值 |
| `DivideXValue [值/比较值]` | X /= 值（整数） |
| `SetXToNumberOfCharacters [条件]` | X = 满足条件的己方角色数（通常指舞台上；需要限定区域时用 `TargetLocation [区域]` + `NarrowTargets [条件]` + `SetXValue TargetCount`） |
| `PushX` / `PopX` | 保存/恢复 X |
| `RandomX [Min] [Max]` | X = 随机整数 |
| `SetXToLevelsGainedInPastTurns [N]` | X = 过去 N 回合的升级数 |
| `SetXToLevelsOpponentGainedInPastTurns [N]` | 对手版本 |

### 6.5 条件的写法

```text
If StageContains 2 Other && HasTrait 音楽|パイロット
{
    ...
}
Else
{
    ...
}
```

- `If` 后面可以跟 `Else`；`Else` 只配对它前面最近的 `If`。
- `IfTarget` 用于“检查当前目标第一张”：

```text
TargetTop Deck 1
Reveal
IfTarget HasTrait 幻想郷
{
    TargetSelf
    GainPower 2000
}
```

- `IfOther` 用于“检查触发这个自动效果的卡”：

```text
Auto: OnOtherFrontalAttacked
{
    IfOther HasTrait 音楽|パイロット
    {
        ...
    }
}
```

- `If HasTarget` 用于“有目标才继续”：

```text
TargetLocation Stage
NarrowTargets Other
ChooseCharacterFromTargets
If HasTarget
{
    ...
}
```

### 6.6 条件作用域：句首条件覆盖到句号

一个能力以**句号**为界。句首的条件（「你的回合中」「这张卡在前列」「你的等级在3以上」等）作用于该句号前的**全部逗号子句**，不是只修饰紧挨着的那一子句。

```text
【永】你的回合中，此卡不能侧面攻击，此卡的下方有指示物的话，此卡的战斗力＋5000。
```

正确：两个子句都在 `If MyTurn` 内：

```text
Cont: GiveSelf
{
    If MyTurn
    {
        GainSpecialEffect CannotSideAttack
        If HasMarker
        {
            GainPower 5000
        }
    }
}
```

错误：把 ＋5000 挪到 `If MyTurn` 外，会变成常时加成。

- 「A，B的话，C」通常读作：在 A 的前提下，若 B 则 C；A 是外层条件，B 是内层条件。
- 反过来，若某个子句自带「…时」「…的场合」并且与前句并列（中间常用分号或另起一句），才按并列拆开。
- 拿不准时先按句号/分号切句，逐句列条件，再写嵌套 `If`；不要为了“少一层”把条件拍平。

---

## 7. 目标选择

### 7.1 目标来源

| 命令 | 含义 |
|---|---|
| `TargetSelf` | 目标 = 这张卡 |
| `TargetOther` | 目标 = 触发这个自动效果的卡（不是泛指的“另一张”） |
| `TargetFacing` | 目标 = 正对面的角色 |
| `TargetBattleOpponent` | 目标 = 战斗对手 |
| `TargetMyCharacterInBattle` | 目标 = 自己战斗中的角色（助太刀用） |
| `TargetLocation [区域]` | 目标 = 该区域所有卡 |
| `TargetTop [区域] [N]` | 目标 = 该区域顶部 N 张 |
| `TargetBottom [区域] [N]` | 目标 = 该区域底部 N 张 |
| `TargetNthCardFromTop/Bottom [区域] [N]` | 目标 = 指定第 N 张 |
| `TargetBrainstormed` | 目标 = 集中翻开的卡 |
| `TargetMarkersUnderTargets` | 目标 = 当前目标下的所有标记 |
| `TargetMarkerOwner` | 目标 = 标记所属的角色 |
| `TargetFormerMarkers` | 目标 = 从场上离开后留下的标记 |
| `TargetRemembered` | 目标 = 用 `RememberTargets` 记住的卡 |
| `TargetSentToPayCost` | 目标 = 支付费用时送走的卡 |
| `TargetRestedToPayCost` | 目标 = 支付费用时横置的卡 |
| `TargetFacingTargets` | 目标 = 当前目标正对面的卡 |
| `AddSelfToTargets` | 把这张卡加入目标列表 |
| `FirstTarget` | 只保留目标列表第一张 |
| `FirstTargets [N]` | 只保留前 N 张 |
| `ReverseTargets [区域]` | 目标 = 该区域中不在当前目标里的卡 |
| `ChooseRandomTarget` | 从当前目标中随机选 1 张 |
| `NarrowToHighestPower` / `NarrowToLowestPower` | 只保留力量最高/最低的 |
| `NarrowToHighestLevel` / `NarrowToLowestLevel` | 只保留等级最高/最低的 |
| `ShuffleTargets` | 随机打乱目标顺序 |
| `ReverseTargetOrder` | 反转目标顺序 |

### 7.2 过滤

| 命令 | 含义 |
|---|---|
| `NarrowTargets [条件]` | 从当前目标中删掉不满足条件的 |
| `ClearTargets` | 清空目标 |
| `SaveTargets` | 保存当前目标（不跨效果持久） |
| `LoadTargets` | 恢复上次 `SaveTargets` 的目标 |
| `AddSavedToCurrentTargets` | 把保存的目标加入当前目标（去重） |
| `PushTargets` / `PopTargets` | 目标列表入栈/出栈 |
| `PushSavedTargets` / `PopSavedTargets` | 保存目标入栈/出栈 |
| `PopAndAddToTargets` | 出栈并加入当前目标 |
| `RememberTargets` / `TargetRemembered` | 真正跨效果持久记住目标（“本卡效果选择过的卡”）；不要用 `SaveTargets` 代替 |
| `TargetLocation Marker` | 这张卡下方的标记（属于此卡的指示物） |
| `RememberSlot` / `PlaceOnRememberedSlot` | 记住舞台位置 / 放到记住的位置 |
| `RemoveCurrentFromSavedTargets` | 从保存目标里删掉当前目标 |
| `AddCurrentToSavedTargets` | 把当前目标加入保存目标 |

### 7.3 让玩家选择

| 命令 | 含义 |
|---|---|
| `ChooseCharacterFromTargets [文本]` | 从舞台目标中**正好选 1 个**；没有合法目标时什么也不发生，目标清空 |
| `ChooseCharacterFromTargets_Optional [文本]` | 从舞台目标中**最多选 1 个** |
| `ChooseCharactersFromTargets [Min] [Max] [文本]` | 从舞台目标中选 Min～Max 个 |
| `ChooseCardsFromTargets [Min] [Max] [条件]` | 打开搜索窗，从当前目标中选 Min～Max 张；选中的成为新目标 |
| `OpponentChooseCardsFromTargets [Min] [Max] [条件]` | 对手从当前目标中选 Min～Max 张 |
| `ChooseMultipleCharacters [Min] [Max] [条件]` | 从双方舞台所有角色中选；**不要当普通选择用** |
| `ChooseCharacter` / `ChooseCharacters` / `ChooseCard` | 已弃用，避免使用 |
| `ChooseRandomTarget` | 随机选 1 个当前目标 |
| `ChooseNumber [Min] [Max] [文本]` | 选一个整数，写入 `Answer` |
| `OpponentChooseNumber` | 对手选数字 |
| `ChooseAnyTrait` | 从所有特征中选 1 个，写入 `CHOSEN_TRAIT` |
| `ChooseTraitFromTarget` | 从目标特征中选 1 个 |
| `ChooseAuto` / `ChooseAct` / `ChooseCont` | 选择目标卡的自动/起动/永续能力 |
| `GainChosenEffect` | 目标获得之前选中的能力 |

### 7.4 标准目标链

“从某区域选 1 张满足条件的角色”：

```text
TargetLocation Stage
NarrowTargets Other && HasTrait 幻想郷
ChooseCharacterFromTargets 选择1个其他《幻想郷》角色
GainPower 1000
```

“从休息室选 1 张等级 X 以下的角色加入手牌”：

```text
SearchLocationForTargets WaitingRoom 1 1 Compare ThatCardsLevel X OrLess && IsCharacter
RevealTargets
MoveCard Hand
```

“从卡组顶看 3 张，选 1 张加入手牌，其余进休息室”：

```text
Peek Deck 3
ChooseCardsFromTargets 0 1 HasTrait 音楽|パイロット && IsCharacter
RevealTargets
MoveCard Hand
PutTheRestIntoTheWaitingRoom
```

“从卡组检索 1 张，展示后加入手牌，洗切”：

```text
SearchDeck IsCharacter && Compare ThatCardsLevel 1 OrLess
```

> `SearchDeck` 已经包含“检索至多 1 张、展示、加入手牌、洗切”。

### 7.5 标记（Marker）与跨效果记忆的标准写法

**标准标记放置（源卡 + 从休息室选卡放到自身下方）：** 用 `TargetSelf` 保存源卡，再把选出的卡放到保存目标下；不要只写 `SearchLocationForTargets ... Marker_FaceUp`，否则标记归属容易错。

```text
Auto: OnPlay
{
    TargetSelf
    SaveTargets
    SearchLocationForTargets WaitingRoom 0 1 NameEquals [卡名]
    If HasTarget
    {
        Reveal
        MarkerTargetsUnderSavedTarget_FaceUp
    }
}
Text ...
```

> 引擎也支持直接 `Marker_FaceUp`（“把当前目标放到本效果所属卡下方”），例如 `TargetTop Deck 1; Reveal; IfTarget HasTrait ... { Marker_FaceUp }`；但需要明确锚点时优先用上面的 `TargetSelf + SaveTargets + MarkerTargetsUnderSavedTarget_FaceUp` 模式。

**跨效果记住选择（例如登场选 1 个角色，离场时处理它）：**

```text
Auto: OnPlay
{
    TargetLocation Stage
    NarrowTargets Other
    ChooseCharacterFromTargets Choose a character.
    RememberTargets
}
Text ...
Auto: OnSentFromStageToWaitingRoom
{
    TargetRemembered
    NarrowTargets OnStage
    MoveCard WaitingRoom
}
Text ...
```

- 条件判断用 `RememberedByThisCard`（如 `If StageContains 1 RememberedByThisCard`）。
- `RememberSlot` / `PlaceOnRememberedSlot` 记住的是**舞台位置**，不跨效果持久；跨效果记住卡使用 `RememberTargets`。

**`SaveTargets` 的常用场景（同一效果内复用目标）：**

```text
TargetLocation Stage
ChooseCharacterFromTargets ...
SaveTargets
... // 后续对同一目标操作，或用 LoadTargets / AddSavedToCurrentTargets
```

**Granular locations**：详见 2.2 节。不要用 `FrontRow`/`BackRow`（不存在的名字）；用 `CenterStage` / `Backstage` / `LeftCenterStage` / `MiddleCenterStage` / `RightCenterStage` / `LeftBackStage` / `RightBackStage` 及 `Opponent*` 版本。

---

## 8. 动作命令

### 8.1 游戏动作

| 命令 | 含义 |
|---|---|
| `Burn [N]` | 给对手 N 点伤害 |
| `BurnSelf [N]` | 给自己 N 点伤害 |
| `AntiCancelDamage [N]` | 给对手 N 点伤害；即使被取消也把翻开的卡放进时钟 |
| `DrawCard` | 抽 1 张；可选抽用 `*OptionalDraw` |
| `PlayEvent` | 从任意区域打出目标事件（不检查条件/费用） |
| `PlayClimax` | 从任意区域把目标高潮放到高潮区（唯一的效果放置方式） |
| `SkipTheBattle` | 跳过本次战斗剩余步骤 |
| `SkipToEndPhase` | 跳到结束阶段 |
| `EndMainPhase` / `EndAttackPhase` | 结束主要/攻击阶段 |
| `ExtraTurn` | 获得一个额外回合 |
| `WinGame [文本]` / `LoseGame [文本]` | 直接胜利/败北 |
| `TriggerCheck` | 手动执行一次触发检查（“执行 2 次触发判定/执行 2 次的话”的追加效果用它，见 12.65） |
| `TriggerCustomEvent [名称]` | 触发己方舞台/回忆区/时钟顶所有卡的 `OnCustomEvent [名称]` 自动能力 |
| `Bond [卡名]` | 从休息室选择指定卡名的卡加入手牌（BOND 效果快捷写法，可用 `|` 连接多个卡名） |
| `LevelUp` | 重复把卡组顶放入时钟直到升级 |
| `Refresh` / `OpponentRefresh` | 把自己/对手休息室的全部卡返回卡组并洗切（不只是牌库用完时的刷新）；用于“将休息室全部返回卡组洗切” |
| `StockSwap` | 对手库存全部进休息室，再从对手卡组顶补同样数量 |
| `ExtraCounterStep` | 下一次反击步骤结束时再来一次 |
| `FightTarget_CounterStep` / `_DamageStep` / `_BattleStep` | 让两张卡在指定步骤战斗 |

### 8.2 移动 / 放置

| 命令 | 含义 |
|---|---|
| `MoveCard [区域]` | 把当前目标移动到区域；也可用于特定舞台位置（如 `MiddleCenterStage`）。目标是对方区域的卡时用 `Opponent*` 目标区域，例如 `MoveCard OpponentWaitingRoom` / `MoveCard OpponentDeck` / `MoveCard OpponentStock` / `MoveCard OpponentMemory` / `MoveCard OpponentHand` / `MoveCard OpponentClock`；`Opponent*` 修饰的是要移入的**归属区域**。把**对手的卡**移动时若漏写 `Opponent`（如 `MoveCard Memory`/`WaitingRoom`/`Deck`），卡会进入**你**的对应区域——这是常见错误 |
| `MoveCards [区域]` | 多目标移动版本 |
| `MoveCardToBottom [区域]` | 移动到区域底部；对手的卡写 `MoveCardToBottom OpponentDeck`（也见别名 `MoveCard BottomOfOpponentDeck`、`MoveCard BottomOfDeck`、`MoveCard BottomOfStock`） |
| `Bounce` | 目标从舞台返回手牌 |
| `PlaceOnStage [EmptySlot] [AllowCenter] [AllowBackstage] [Rested]` | 把目标放到舞台；参数见 8.7 |
| `OpponentPlaceOnStage ...` | 对手选择放置位置 |
| `PlaceOnStageRested`（宏内命令） | 放置为横置 |
| `PlaceOnStageReversed ...` | 放置为倒置（不触发 OnReverse） |
| `PlaceOnRememberedSlot` | 放到 `RememberSlot` 记住的位置 |
| `MoveToOpenPosition [AllowCenter] [AllowBackstage]` | 移动到同所有者舞台的空位 |
| `MoveToOpenPositionWithOpponent` | 移动到正对面有角色的空位；**该命令不接受参数**，官方卡表写作不带布尔值的 `MoveToOpenPositionWithOpponent` |
| `MoveToOpenPositionWithoutOpponent` | 移动到正对面没有角色的空位 |
| `MoveToFacing` | 移动到正对这张卡的位置，或与正对面角色交换 |
| `Exchange` | 交换两个目标（两目标必须都在可交换区域；跨“舞台↔休息室”的互换优先用 `RememberSlot + PlaceOnRememberedSlot`）。**不要把卡换进高潮区**：高潮区互换用 `MoveCard` 把原高潮移出，再用 `PlayClimax` 放入新高潮 |
| `Change` | 把目标放到这张卡刚离开的位置（竖置），触发 OnChange |
| `Fusion` | 融合/合体：把选中的手牌卡放到这张卡的位置，并**把这张表侧放到新卡下方作为指示物**（对应“放置到此卡的位置。之后，此卡正面朝上作为指示物”）；优先于 `Change + MarkerSelfUnderOther`；替换源须为普通卡，若替换源是此卡自身下方指示物则走 §12.73 |
| `AddSelfToTargets` | 把效果所属卡自己加入当前目标列表（用于“那个角色和此卡”同时获得能力/强化） |
| `ChangeRested` | 同上，但横置 |
| `Revive` | 回到之前的位置，横置 |
| `Flicker` | 目标进回忆区，然后由所有者放回舞台任意位置 |
| `RearrangeStage` / `RearrangeOpponentStage` | 任意重排舞台 |
| `InsertCard [区域] [位置]` | 插入到卡组/时钟/库存的第 N 张 |
| `InsertCardToBottom [区域] [位置]` | 从底部插入 |
| `Marker_FaceUp` / `Marker_FaceDown` | 把当前目标放到这张卡下作标记 |
| `MarkerTargetsUnderSavedTarget_FaceUp` / `_FaceDown` | 把当前目标放到保存目标的第一张下作标记（**效果所属卡自己**要成为标记时：先 `SaveTargets` 保存目标角色，再 `TargetSelf`，最后 `MarkerTargetsUnderSavedTarget_FaceUp`） |
| `ChooseCharacterToPlaceMarkersUnder [条件]` | 选一个角色，把当前目标全部放到它下面作标记 |

### 8.3 卡组 / 休息室操作

| 命令 | 含义 |
|---|---|
| `SearchDeck [条件]` | 从卡组检索至多 1 张，展示，加入手牌，洗切 |
| `SearchWaitingRoom [条件]` | 从休息室检索至多 1 张，展示，加入手牌 |
| `SearchLocationForTargets [区域] [Min] [Max] [条件]` | 打开搜索窗选目标；**不展示、不洗切** |
| `SearchLocationForMultipleTargets [区域] [Min] [Max] [条件]` | 多目标搜索 |
| `OpponentSearchLocationForTargets` | 对手搜索，你选目标 |
| `SearchWaitingRoomForTarget [条件]` | 只把休息室符合条件的卡设为目标，不加入手牌 |
| `Peek [区域] [N]` | 看顶 N 张，移到 ScryArea，成为目标；对对手卡组写 `Peek OpponentDeck N` |
| `PeekTop [区域]` | 看顶 1 张，移到 ScryArea，成为目标 |
| `PeekBottom [区域] [N]` | 看底 N 张 |
| `EndPeek` | 把 ScryArea 剩余的卡按原顺序放回卡组顶；官方卡表通常写裸 `EndPeek`，部分宏写 `EndPeek Deck` 也见使用；放回对手卡组顶时仍写 `EndPeek`（按 ScryArea 所属） |
| `RevealUpTo [区域] [N]` | 公开顶 N 张，成为目标；与 `Peek` 不同，牌是公开的，后续可直接 `ChooseCardsFromTargets`/`MoveCard`，通常不需要再写 `RevealTargets` |
| `RevealExactly [区域] [N]` | 公开正好 N 张 |
| `Reveal` | 把目标暂时移到公开区再放回原位 |
| `RevealTargets` | 把目标逐张移到公开区并**不再放回**（用于加入手牌前） |
| `Reorder` | 打开窗口调整目标顺序；目标不足 2 张时先 `If Compare TargetCount 2 OrMore`（或 `SetXValue TargetCount`）保护，否则只 `View` |
| `OpponentReorder` | 对手调整 |
| `PutTheRestIntoTheWaitingRoom` | 把 ScryArea 剩余的所有卡送休息室 |
| `PutTheRestInToTheWaitingRoom` | 同上（旧拼写，仍可工作） |
| `Mill [N]` | 把自己卡组顶 N 张送休息室，并成为目标 |
| `MillOpponent [N]` | 对手版本 |
| `MillBottom [N]` / `MillOpponentBottom [N]` | 从底部送 |
| `MillUpTo [区域] [N]` | 从指定区域顶送最多 N 张；送掉的卡会成为目标，可用 `NarrowTargets` 过滤后 `SetXValue TargetCount` |
| `Brainstorm [N]` | 翻自己卡组顶 N 张进休息室；这些卡成为“集中卡” |
| `OpponentBrainstorm [N]` | 对手版本 |
| `PerClimax { ... }` | 对每张集中翻到的高潮重复一次块 |
| `ShuffleLocation [区域]` | 洗切指定区域 |
| `Discard [N] [条件]` | 弃 N 张满足条件的手牌 |
| `OpponentDiscard [N] [条件]` | 对手弃 |
| `Heal` | 把时钟顶 1 张送休息室 |
| `BlindStock` | 把卡组顶 1 张里侧放入库存 |

### 8.4 状态 / 数值修改

| 命令 | 含义 |
|---|---|
| `Rest` / `Stand` / `Reverse` | 横置 / 竖置 / 倒置目标 |
| `GainPower [N/X]` / `LosePower [N/X]` | 力量增减 |
| `GainSoul [N/X]` / `LoseSoul [N/X]` | 魂增减 |
| `GainLevel [N/X]` / `LoseLevel [N/X]` | 等级增减 |
| `GainTrait [特征]` | 获得特征（到回合结束） |
| `LoseTrait [特征]` / `RemoveTrait` | 失去特征 |
| `GainName [卡名]` | 获得卡名 |
| `GainColor [颜色]` / `ChangeColor [颜色]` | 获得/改变颜色 |
| `GainSpecialEffect [效果]` | 获得特殊效果（见 8.8）；`CannotUseEvents`/`CannotUseBackup` 常放在自身 `Cont: GiveSelf` 中表示玩家不能从手牌使用事件/助太刀 |
| `GainEffect { ... }` | 目标获得 `{}` 中定义的完整效果（到回合结束） |
| `GainEffectUntil [时机] { ... }` | 获得效果直到指定时机；多个时机用竖线分隔 |
| `AddToOtherCardsTriggerIcon [图标] [条件]` | 把指定触发图标赋予满足条件的**其他卡**（对应“你其他全部区域的「X」获得触发标记”；放在 `Cont: GiveSelf { TargetLocation Climax; IfTarget HasTrigger ... { ... } }` 内）。不要用卡头字段 `ConditionalTrigger` 塞进 `GainEffect` |
| `SelectableWithTriggerIcon [图标]` | 扩展某触发图标（如 `Door`）的可选范围为某张休息室卡（对应“你门潮效果可以选择自己休息室的「X」”；放在 `Cont: GiveWaitingRoom { If NameEquals X { ... } }` 内） |
| `View` | 查看当前目标（不改变区域/顺序；常配合 `TargetTop Deck N`，对应“看顶 N 张后按原顺序放回”） |
| `DontStand` | 目标在下个竖置阶段不能竖置 |
| `BlockEncore` / `BlockOpponentEncore` | 禁止自己/对手再演 |
| `BlockOpponentEvents` / `BlockOpponentClimax` / `BlockOpponentAct` / `BlockOpponentBackup` | 禁止对手对应行动 |
| `IncreaseMaxHandSize [N]` / `IncreaseOpponentMaxHandSize [N]` | 手牌上限增减 |
| `ChangeCost [N]` | 这张卡费用增减（通常负数） |
| `ReduceAllAbilityCost [N]` | 这张卡的自动/起动库存费用减少 |
| `TempLabel [标签]` / `RemoveTempLabel [标签]` | 添加/移除临时标签 |
| `FlipFaceDown` / `FlipFaceUp` | 翻面 |
| `CopyAllAutoEffects [目标]` | 复制目标的全部自动能力 |
| `CopyAllWrittenAutoEffects` | 只复制印刷的自动能力 |
| `CopyNamesFromSavedTargets` | 复制保存目标的卡名 |
| `ResolveChosenEffect` | 强制目标执行之前选中的自动能力 |

### 8.5 延迟 / 持续

| 命令 | 含义 |
|---|---|
| `UntilEndOfOpponentsTurn` | 让下一条持续到回合结束的修改延长到对手回合结束。**必须紧接那条修改**（`GainPower`/`GainSoul`/`GainEffect`/`GainSpecialEffect` 等）；中间插入 `TargetSelf`/`TargetLocation`/`Choose...`/`NarrowTargets` 会切断绑定，使时长退化为“本回合结束” |
| `GainEffectUntil [时机] { ... }` | 目标获得 `{}` 内效果直到指定时机（如 `OnEndOfAttack`） |
| `ScheduleEffect [时机] { Effect: { ... } }` | 在下次该时机发生一次性效果；即使这张卡离场也生效 |
| `ApplyEffectToPlayerUntil [效果类型] [结束时机] [条件]` | 给玩家施加持续效果直到指定时机；仅在确有对应官方/参考卡时使用（如 `ReceiveNoDamageFromAutoEffects EndOfOpponentsTurn Phase Climax && Not MyTurn`） |
| `ScheduleEffectForTargets [时机] { Effect: { ... } }` | 对每个目标分别安排；目标离场则取消 |
| `ScheduleEffectWithTargets [时机]` | 安排时保留目标 |
| `ScheduleRepeatingEffect [时机] { Effect: { ... } }` | 到回合结束为止，每次该时机都触发 |
| `ScheduleRepeatingEffectForTargets [时机]` | 目标版本 |
| `ScheduleEffectUntilEndOfTurn [时机]` | 本回合内下一次该时机触发 |
| `TimesPerTurn [N]` | 这个自动/起动能力每回合最多 N 次 |
| `UsesPerTurn [N]` | 新的“每回合可选择使用次数” |
| `AskToUse` | 询问是否使用无费用自动能力；AI 总是选是 |
| `MarkUsed` / `MarkUsedIfHasTarget` | 增加 `UsesPerTurn` 计数 |
| `RefundTimesPerTurn` | 这次发动不计入次数 |
| `Quick` / `Slow` / `Instant` | 结算顺序标记 |

### 8.6 UI / 选择

| 命令 | 含义 |
|---|---|
| `Message [文本]` | 在屏幕上显示提示 |
| `OpponentMessage [文本]` | 给对手显示 |
| `Question [文本]` | 是非问题，配合 `If Yes` / `If No` |
| `Question_Obvious [文本]` | 是非问题；AI 总是选是；玩家在未开启“询问可选效果”时也自动选是 |
| `OpponentQuestion` / `OpponentQuestion_Obvious` | 对手回答 |
| `MultipleChoiceQuestion [问题]\|选项0\|选项1` | 多选，结果写入 `Answer`（从 0 开始） |
| `OpponentMultipleChoiceQuestion` | 对手多选 |
| `ChooseNumber [Min] [Max] [文本]` | 选数字，写入 `Answer` |
| `ChooseRandomTarget` | 随机选目标 |
| `View` / `OpponentView` | 查看目标，不移动 |
| `RevealHand` / `RevealOpponentHand` | 公开手牌 |
| `AIChoice [上下文]` | 告诉 AI 这次选择的目的；不影响人类规则 |

### 8.7 `PlaceOnStage` 的四个参数

官方定义：

```text
PlaceOnStage [Empty Slot] [Allow Center Stage] [Allow Backstage] [Rested]
```

观察到的语义（与样本一致）：

| 参数 | 含义 |
|---|---|
| 第 1 个 | `True` = **只能**放在空位；`False` = 任意合法位置（包括空位或替换已有角色） |
| 第 2 个 | `True` = 允许前列中央 |
| 第 3 个 | `True` = 允许后列 |
| 第 4 个 | `True` = 以横置状态放置；`False` = 竖置 |

常见组合：

```text
// 任意位置（空位或替换），竖置 —— “放到舞台任意位置”
PlaceOnStage False True True False

// 只能放空位（前列），竖置 —— “放到没有角色的位置”
PlaceOnStage True True False False

// 只能放空位（任意列），竖置
PlaceOnStage True True True False

// 只能放到后列空位，竖置（官方宏 *OnAttackMill1PutLevel0OnField 用）
PlaceOnStage False False True False

// 任意位置，横置（待机潮）
PlaceOnStage False True True True
```

> 若卡文是“放到舞台任意位置”，用 `False True True False`；若是“放到没有角色的位置”，用 `True True True False`（或 `True True False False` 限前列）。部分官方旧卡会省略参数只写 `PlaceOnStage`，新生成代码建议写全四个布尔值。

> 如果引擎版本不同，先跑一张测试卡确认。

### 8.8 常用 `GainSpecialEffect` 标志

> “这张卡和它的战斗对手都不会倒置”没有单一标志：对目标卡用 `GainEffect`，内部同时定义 `Cont: GiveSelf { GainSpecialEffect CannotBeReversed }` 和 `Cont: GiveFacing { GainSpecialEffect CannotBeReversed }`（官方参考卡表写法）。
>
> `CannotUseEvents` / `CannotUseBackup` 常写在自身 `Cont: GiveSelf` 中，表示该卡持有者不能从手牌使用事件/助太刀。
>
> “这张卡/战斗对手本回合不能使用再演”是单卡限制：`GainSpecialEffect CannotEncoreThis`。`BlockEncore` / `BlockOpponentEncore` 是**玩家级**的整回合封锁，不要混用。
>
> “此卡可以攻击对手后列角色”用 `GainSpecialEffect CanAttackBackstage`；带条件版本可用 `CanAttackBackstageWhere [条件]`。
>
> “这张卡的战斗中，对手不能从手牌中使用事件/助太刀”：用 `GainSpecialEffect NoEventsOnAttack` / `NoBackupOnAttack`（通常包在 `GainEffect { Cont: GiveSelf { ... } }` 内）。它们限制的是**对手**；`CannotUseEvents` / `CannotUseBackup` 限制的是此卡持有者自己从手牌使用事件/助太刀，方向相反。
>
> `GainSpecialEffect` 只处理无参数内置效果；有参数效果使用各自命令（如 `GainPower`/`DontStand`/`FreeSideAttack` 等）。

| 标志 | 含义 |
|---|---|
| `CannotSideAttack` | 不能侧面攻击 |
| `CannotFrontalAttack` | 不能正面攻击 |
| `CannotAttack` | 不能攻击 |
| `CannotAttackHigherLevel` | 不能攻击等级更高的角色 |
| `CannotStand` | 不能竖置 |
| `CannotMove` | 不能移动 |
| `CannotReturnToHand` | 不能返回手牌 |
| `CannotGoToMemory` | 不能思出 |
| `CannotBeChosen` | 不能被对手效果选择 |
| `CannotUseEvents` | 此卡持有者不能从手牌使用事件卡 |
| `CannotUseBackup` | 此卡持有者不能从手牌使用助太刀 |
| `NoBackupInBattle` | 战斗中不能用助太刀（旧/通用写法；对手战斗封锁优先 `NoBackupOnAttack`） |
| `NoEventsOnAttack` | 这张卡的战斗中，对手不能从手牌使用事件卡 |
| `NoBackupOnAttack` | 这张卡的战斗中，对手不能从手牌使用助太刀 |
| `CannotBeReversed` | 不会被倒置 |
| `CannotBeReversedByCost0` | 不会被费用 0 的卡倒置 |
| `FreeSideAttack` | 侧面攻击不减魂 |
| `IgnoreColorRequirement` | 无视颜色条件 |
| `ReceiveNoDamageFromAutoEffects` | 不受自动效果伤害 |
| `DoubleTrigger` | 触发步骤执行 2 次触发检查 |
| `GreatPerformance` | 大活躍（引擎特殊处理） |
| `CannotEncoreThis` | 这张卡在本回合不能使用再演（单卡限制） |
| `CanAttackBackstage` | 这张卡可以攻击对手后列角色；带条件版本 `CanAttackBackstageWhere [条件]` |
| `DamageFromTheBottom` | 这张卡造成的伤害从卡组底进行伤害处理（官方写法，**不要**写成自拟的 `DamageFromDeckBottom`，也不要只留 Text） |

---

## 9. 永续效果作用域（Cont 标签）

| 标签 | 作用对象 |
|---|---|
| `GiveSelf` | 这张卡（在舞台时） |
| `GiveAll` | 自己舞台所有角色 |
| `Assist` | 后列这张卡前方的两个角色 |
| `GiveFacing` | 正对面的对手角色 |
| `Global` | 双方舞台所有符合条件的角色 |
| `InHand` | 这张卡在手牌时 |
| `GiveHand` | 自己手牌中的卡（这张卡在舞台时） |
| `GiveSelfEverywhere` | 这张卡在任意区域 |
| `GiveSelfInMemory` | 这张卡在回忆区表侧时 |
| `GiveSelfInClock` | 这张卡在时钟任意位置时 |
| `GiveSelfInDeck` | 这张卡在卡组时 |
| `GiveSelfInWaitingRoom` | 这张卡在休息室时 |
| `GiveSelfInLevel` | 这张卡在等级区时 |
| `Alarm` | 这张卡在时钟顶时，双方舞台所有角色 |
| `Memory` | 这张卡在回忆区时，双方舞台所有角色 |
| `MarkerGiveOwner` | 这张卡是表侧标记时，其所属角色 |
| `GiveClock` / `GiveOpponentClock` | 自己/对手时钟 |
| `GiveMemory` / `GiveOpponentMemory` | 自己/对手回忆区 |
| `GiveWaitingRoom` / `GiveOpponentWaitingRoom` | 自己/对手休息室 |
| `GiveDeck` / `GiveOpponentDeck` | 自己/对手卡组 |
| `GiveLevel` / `GiveOpponentLevel` | 自己/对手等级区表侧卡 |
| `GiveClimax` / `GiveOpponentClimax` | 自己/对手高潮区 |
| `GiveAllYourCards` / `GiveAllOpponentsCards` | 自己/对手所有区域的卡 |
| `LevelGiveAllYourCards` | 自己所有区域的卡（配合卡牌后的 `InLevel` 实现“经验：等级区有这张卡→给其他卡能力”） |
| `MemoryGiveHand` / `MemoryGiveAllYourCards` 等 `Memory*` 系列 | 这张卡在回忆区时，作用于手牌/全部卡等指定区域 |
| `AlarmGiveHand` / `AlarmGiveAllYourCards` 等 `Alarm*` 系列 | 这张卡在时钟顶时，作用于指定区域 |

> 永续效果里的 `TargetLocation` 只用于计数；不能真正移动卡。`If` 会对每个受影响卡分别测试。
>
> 常见组合：`GainEffect { Cont: GiveSelf { ... } }` 给目标卡获得能力；`Cont: GiveAll { If Other && ... { GainEffect { Cont: GiveSelf { ... } } } }` 给其他卡能力；`Cont: GiveFacing` 在 `GainEffect` 内给目标卡的正对面角色减魂（如 `LoseSoul 3`）也可用。

### 9.1 记忆（Memory）与经验（Experience）的正确写法

**先区分「记忆」的四种用法**（最常见的错误是把条件当成 `InMemory`）：

| 卡文 | 正确写法 | 反例 |
|---|---|---|
| “记忆 你的思出区有「X」/有卡的话，**本卡在舞台上触发的能力（攻击时/战斗对手倒置时/触发时）**” | 在效果块内用条件：`If LocationContains Memory N NameEquals X` / `If Compare CardsInMemory 1 OrMore`；**不加** `InMemory` | 加 `InMemory` 会让能力只在思出区触发，舞台上永远不触发 |
| “记忆 思出区有**此卡/这张卡**的话，……” | 效果块后加 `InMemory`（如 050/075/097） | — |
| “回忆区有这张卡时，给其他卡能力/加成” | `Cont: Memory { If MyCard && ... { GainEffect { ... } } }` | `InMemory` + `Cont: GiveSelf` |
| “回忆区里的自身获得能力/数值” | `Cont: GiveSelfInMemory` / `Cont: GiveSelfEverywhere` | — |

判断口诀：**“思出区有此卡” → `InMemory`；“思出区有某卡/有卡” → 条件**。不要因为句子里出现“记忆”就机械加 `InMemory`。

**`InMemory` 不是永续作用域。** 它只是效果块后缀，表示上面的 `Auto:` / `Act:` 在回忆区时触发：

```text
Auto: StartMyEncoreStep
{
    If StageContains 1 NameEquals [某卡]
    {
        PayCost 1 Discard 1 Any
        {
            Burn 1
        }
    }
}
Quick
InMemory
Text MEMORY ...
```

**“回忆区有这张卡时，给其他卡能力/加成”用 `Cont: Memory`：**

```text
Cont: Memory
{
    If MyCard && NameEquals [目标卡名]
    {
        GainEffect
        {
            Cont: GiveSelf
            {
                If Compare MyLevel 3 OrMore
                {
                    GainSpecialEffect CannotBeChosen
                }
            }
            Text ...
        }
    }
}
Text 【永】你的回忆区有这张卡，你所有的「[目标卡名]」获得以下能力。...
```

- `Memory` 作用域覆盖双方舞台所有角色；`MyCard` 过滤成“你的卡”，`NameEquals` 过滤具体卡名。
- 若只想让**回忆区里的自身**获得能力，用 `Cont: GiveSelfInMemory` 或 `Cont: GiveSelfEverywhere`。
- `InLocation Memory` / `LocationContains Memory 1 NameEquals ...` 只适合做“回忆区是否有某卡”的条件，不能替代 `Cont: Memory` 的赋予能力结构。

**经验卡（“等级区有这张卡”）用 `Cont: LevelGiveAllYourCards` + 块后的 `InLevel`：**

```text
Cont: LevelGiveAllYourCards
{
    If LocationContainsOrLess Level 1 && NameEquals [本卡名]
    {
        IncreaseMaxHandSize 1
    }
}
InLevel
Text 【永】经验 等级区有这张卡，...手牌张数上限+1。
```

- 普通的“经验 N 以上”条件仍用 `Compare Experience N OrMore`（Experience = 等级区卡等级合计）。
- 不要写 `Experience [卡名]` 作为条件；引擎没有这种条件名。

---

## 10. 宏（CommonEffects）

### 10.1 调用规则

```text
*MacroName
*MacroName(参数1,参数2)
```

- 参数用逗号分隔；卡名里有逗号要写成 `\,`。
- `TRAITLIST` 参数用 `|` 分隔多个特征；没有特征要求时写 `Any`。
- 宏是文本替换；宏内部可能改变目标列表和 X，写后续代码时要注意。
- 宏定义在 `assets/CommonEffects.txt`（索引：`references/common-effects-index.md`），格式为：

```text
Define: MacroName(PARAM1,PARAM2)
    Cont: GiveSelf
    {
        ...
    }
    Text ...
```

- 宏的 `Text` 里用 `$参数名` 引用参数，代码块里直接写参数名。
- 不要在卡里重复定义宏；如果某个模式出现很多次，才考虑加到 CommonEffects。
- **宏与 Text**：先看宏定义是否自带 `Text`。自带 `Text` 的宏（如高潮宏、`*GainPowerForEachOther`、`*YellowLevel0Bomb`、`*SendEarlyPlayToWaitingRoom` 等）替代整条效果时通常**不再**在卡里重复写同内容 `Text`，否则显示会重复；只有宏仅含代码不含 `Text`、或参考卡表要求保留原卡文时，才在宏后写 `Text`。`*PutCardFromWaitingRoomIntoStock(REQUIREMENT)` 这类纯代码宏后仍需 `Text`。
- **先核对宏体语义，再决定用哪个宏**：名字相近的宏可能对应完全不同的能力。例如 `*RunInFrontOfCharacter` 是「移动到空位且正对位有对手」（081 的卡文），不是「正面有对手→移动到任意空位」（063）。条件、目标、显示文本三者都吻合才套用。
- **宏自带 `Text` 会覆盖卡文**：套用自带 Text 的宏后不要再补原卡文；若宏的 Text 与 JSON 卡文不同（哪怕只是条件差异），说明宏选错了。

### 10.2 这两份卡表用到的宏（65 个）

| 宏 | 用途 |
|---|---|
| `*500Assist` / `*1000Assist` / `*1500Assist` / `*2000Assist` | 应援 +500/+1000/+1500/+2000 |
| `*LevelAssist` | 应援 +500 × 前方角色等级 |
| `*LevelAssistTrait(TRAITLIST)` | 应援 +500 × 等级，限指定特征 |
| `*Level3Assist` | 等级 3 以上前方角色 +2000 |
| `*PowerOnMyTurn(POWER)` | 你的回合中 +POWER |
| `*GainPowerWithEnoughCharacters(POWER,NUMBER,TRAITLIST)` | 其他指定特征角色有 NUMBER 个以上时，自身 +POWER |
| `*GainPowerWhenAttackingLevel2(POWER)` / `Level3` | 攻击时，正面角色等级 2/3 则 +POWER |
| `*GainPowerWhenOtherAttacks(POWER,TRAITLIST)` | 其他角色攻击时 +POWER |
| `*OnAttackGivePower(POWER,TRAITLIST)` | 攻击时选 1 个特征角色 +POWER |
| `*OnAttackGivePowerForEachOther(POWER,TRAITLIST)` | 攻击时按其他特征角色数 ×POWER 加给 1 个角色 |
| `*OnPlayGivePower(POWER,TRAITLIST)` | 登场时选 1 个特征角色 +POWER |
| `*GiveCharacterPower(POWER,TRAITLIST)` | 选 1 个特征角色 +POWER |
| `*GiveOtherCharacterPower(POWER,TRAITLIST)` | 选 1 个其他特征角色 +POWER |
| `*OnPlayGainPowerForEach(POWER,TRAITLIST)` | 登场时自身按特征角色数 +POWER |
| `*WhenOtherAttackedSacrificeToGivePower(POWER,TRAITLIST)` | 其他角色被攻击时牺牲自己给 +POWER |
| `*EarlyPlay4OrMore(TRAITLIST)` | 特征角色 4 个以上时手牌等级 -1 |
| `*EarlyPlay2OrLessClimax` | 休息室高潮 2 张以下时手牌等级 -1 |
| `*FreeRunner` | 对手攻击阶段开始时可移动到前列空位 |
| `*RunInFrontOfCharacter` | 对手攻击阶段开始时可移动到正对面有角色的空位 |
| `*GainBounceWhenFrontalAttacked` | 被正面攻击时可以返回手牌 |
| `*OptionalDraw` | 可以抽 1 |
| `*OptionalHeal` | 可复用的“可以回复”片段（无时机）：可以把自己时钟顶 1 张送休息室 |
| `*OptionalBurn(AMOUNT)` | 可以给对手 AMOUNT 伤害 |
| `*OptionalBlindStock` | 可以把卡组顶 1 张放入库存 |
| `*Healer` | 完整的登场时回血能力：`Auto: OnPlay` + `If Compare CardsInClock 1 OrMore` + `Question_Obvious` + `If Yes { Heal }`；**自带 `Tag Healer` 与 `Text`**（`Text`＝「【自】此卡从手牌登场时，你可以将自己时计区上方1枚卡送入控室。」，`Question_Obvious` 文案＝「是否将时计区上方1枚卡送入控室?」）。用它时不要再写 `Auto: OnPlay`，也不要再追加 JSON 的 `Text` |
| `*OptionalHeal` | **不带时机**的可选回血片段（`Question_Obvious` + `Heal`），用于在别的效果块里插入“可以回复” |
| `*StockHealer` | 登场时弃 1 手牌，把时钟顶 1 张放库存 |
| `*Check4Add1(TRAITLIST)` | 看顶 4，选 1 张特征卡加入手牌，其余进休息室 |
| `*Check4Add1Level1OrHigher` | 看顶 4，选 1 张等级 1 以上卡加入手牌 |
| `*CheckAndAdd(NUMBER)` | 看顶 NUMBER，选 1 张加入手牌，其余进休息室 |
| `*Act1RestSelfCheck3Add1Brainstorm` | 起动集中：翻 4，每张高潮看顶 3 选 1 |
| `*Act1RestSelfSalvageBrainstorm(TRAITLIST)` | 起动集中：每张高潮从休息室回收 1 张特征卡 |
| `*Act1RestSelfDrawBrainstorm5` | 起动集中：翻 5，每张高潮抽 1 |
| `*DropSearch(TRAITLIST)` | 登场时支付 1 库存 + 弃 1，检索 1 张特征卡 |
| `*BondDiscard(CARDNAME)` | 登场时弃 1，回收休息室指定卡名（`*Bond1`/`*BondClock` 为库存/时钟费用版本） |
| `*MemoryBackup` | 助太刀使用后，战斗中的角色获得“战斗对手倒置时送对手回忆区” |
| `*HandEncore` | 再演：弃 1 张角色卡；`*HandEncoreTrait(TRAITLIST)` 限制特征 |
| `*ClockEncore` | 再演：卡组顶 1 张进时钟 |
| `*GiveAllOpponentsEncore2` | 对手所有角色获得再演 2 |
| `*PutCardFromWaitingRoomIntoStock(REQUIREMENT)` | 从休息室选 1 张满足条件的卡进库存 |
| `*CannotBeReversedByCost0` | 不会被费用 0 的卡倒置 |
| `*CannotSideAttack` | 不能侧面攻击 |
| `*CharacterFacingThisCannotMove` | 正对面的角色不能移动 |
| `*ClimaxExchange` | 登场时支付 1 + 弃 1 高潮，回收休息室 1 张高潮 |
| `*ChooseCardsToPutIntoWaitingRoomReturnTheRestInAnyOrder(MIN,MAX)` | 选 MIN～MAX 张进休息室，其余按任意顺序放回卡组顶 |
| `*OnAttackCheck2ChooseTrigger` | 攻击时看顶 2，选 1 张放回卡组顶，其余进休息室 |
| `*OnPlayFlicker` | 登场时选对手 1 个角色，思出后再放回舞台 |
| `*OnPlayReorderTop2` | 登场时看顶 2 并调整顺序 |
| `*OnPlayTradeClimaxForCharacter(TRAITLIST)` | 登场时弃 1 高潮，回收休息室 1 张特征角色 |
| `*OnAttackPay1ToDoubleTrigger` | 攻击时支付 1，本次攻击执行 2 次触发检查 |
| `*Scry` | 看卡组顶 1 张，选择放回卡组顶或送休息室（无时机，常嵌在 `Auto:` 内） |
| `*ScryToBottom` | 看卡组顶 1 张，选择放回卡组顶或放到卡组底 |
| `*ScryOnPlay` / `*OnPlayScry` | 登场时 Scry（放回顶或送休息室） |
| `*ScryToBottomOnPlay` / `*OnPlayScryToBottom` | 登场时 Scry（放回顶或放底） |
| `*ContForEachOtherTrait(POWER,LIST_TRAIT)` | 永续：其他指定特征角色每有 1 个，自身 +POWER |
| `*GlobalPower(POWER,TRAITLIST)` | 永续：其他己方指定特征角色 +POWER |
| `*GainPowerForEachOther(POWER,TRAITLIST)` | 永续：其他指定特征角色每有 1 个，自身 +POWER |
| `*OnPlayMill2GainPowerForEachCharacter(POWER,TRAITLIST)` | 登场时翻顶 2 送休息室，按其中特征角色数 ×POWER 加给自身 |
| `*OnPlayMax4Memory` | 登场时若任一玩家回忆区 ≥5 张，选 4 张保留，其余送休息室 |
| `*OnPlayGiveOtherPower(POWER,TRAITLIST)` / `*OnAttackGiveOtherPower(POWER,TRAITLIST)` | 登场/攻击时选 1 个其他指定特征角色 +POWER |
| `*OnAttackGainPowerForEachOther(POWER,TRAITLIST)` | 攻击时按其他指定特征角色数 ×POWER 加给自身 |
| `*CheckAndAdd(NUMBER)` | 看顶 NUMBER，选至多 1 张加入手牌，其余送休息室 |
| `*CheckAndAddOne(NUMBER,REQUIREMENT)` | 看顶 NUMBER，选至多 1 张满足条件卡展示后加入手牌，其余送休息室 |
| `*CheckAndAddAll(NUMBER,REQUIREMENT)` | 看顶 NUMBER，把全部满足条件的卡加入手牌，其余送休息室 |
| `*Check4Add1Level1OrHigher` | 看顶 4，选 1 张等级 1 以上卡加入手牌 |
| `*OptionalDrawDiscard` | 可以抽 1，若抽则弃 1 |
| `*EarlyPlay2OrLessClimax` | 休息室高潮 ≤2 张时手牌等级 -1 |
| `*EarlyPlay4OrMore(TRAITLIST)` | 特征角色 ≥4 个时手牌等级 -1 |
| `*LevelAssist` / `*LevelAssistTrait(TRAITLIST)` / `*Level3Assist` | 应援：前方角色按等级/特征加力量 |
| `*MoveOtherToBackstageOnReverse` | 战斗对手倒置时，选己方其他角色横置并移到后列空位 |
| `*EncoreStepIfNoneRestedPayToRest` | 再演步骤开始时若前列无其他横置角色，支付 1 横置自身 |
| `*2SoulClimax` | 高潮：全体角色魂 +2 |
| `*ChoiceClimax` | 选择潮：触发时从休息室选 1 张有魂触发的角色加入手牌或库存 |
| `*DoorClimax` | 门潮：触发时回收休息室 1 张角色；永续 +1000/+1 |
| `*GateClimax` | 门潮（回收高潮）；永续 +1000/+1 |
| `*StandbyClimax` | 待机潮：触发时从休息室把等级 ≤ 自己等级 +1 的角色横置放舞台 |
| `*WindClimax` | 风潮：触发时弹回对手 1 个角色；永续 +1000/+1 |
| `*BarClimax` | 宝潮：触发时这张卡回手，卡组顶 1 张进库存；永续 +1000/+1 |
| `*BookClimax` | 书潮：触发时抽 1；永续 +1000/+1 |
| `*BagClimax` | 袋潮：触发时卡组顶 1 张进库存；永续 +1000/+1 |
| `*ShotClimax` | 射击潮：伤害被取消时给对手 1 伤害；永续 +1000/+1 |
| `*1K1Climax` | 双魂潮：永续全体 +1000/+1 |
| `*DrawClimax` | 双魂潮：登场抽 1，选 1 个角色 +2000/+1 |
| `*RedLevel0Bomb` / `*RedLevel2Bomb` | 倒置时，战斗对手等级 0/2 以下则可倒置它 |
| `*YellowLevel0Bomb` / `*YellowCost0Bomb` | 倒置时，战斗对手等级 0 / 费用 0 以下则放到对手库存顶，然后把对手库存底 1 张送休息室 |
| `*GreenLevel0Bomb` | 倒置时，战斗对手等级 0 以下则把对手时钟顶 1 张送休息室，然后把战斗对手放到对手时钟顶 |
| `*GreenCost0Bomb` | 倒置时，战斗对手费用 0 以下则把对手时钟顶 1 张送休息室，然后把战斗对手放到对手时钟顶 |
| `*GreenEarlyPlayBomb` | 倒置时，战斗对手等级高于对手等级则把对手时钟顶 1 张送休息室，然后把战斗对手放到对手时钟顶 |
| `*BlueCost0Bomb` | 倒置时，战斗对手费用 0 以下则送卡组底 |
| `*RedCost0Bomb` / `*BlueLevel0Bomb` / `*YellowEarlyPlayBomb` 等 | 按 CommonEffects 中的颜色×条件炸弹宏命名使用（`*<Color><Level0/Level2/Cost0/EarlyPlay>Bomb`）；不确定先查宏定义 |
| `*OnOtherAttackedSacrificeToGivePower(POWER,TRAITLIST)` | 其他己方指定特征角色被攻击时，把此卡送休息室使战斗中角色 +POWER（与 `*WhenOtherAttackedSacrificeToGivePower` 同族） |
| `*PlayCharacterFromHand(REQUIREMENT)` | 从手牌选择满足条件的 1 个角色放置到舞台任意位置（可用于“从手牌放置到舞台”效果） |
| `*GiveNamePower(POWER,NAME)` | 永续：其他/己方指定卡名角色 +POWER（按宏定义；若卡文限定其他/特征，优先用显式 `Cont:`） |
| `*MoveOtherWithTraitToBackstageOnReverse(TRAITLIST)` | 战斗对手倒置时，把其他指定特征角色横置移到后列空位 |
| `*GreatPerformance` | 给予“大活躍”能力的占位宏（真实效果由引擎特殊处理；常配合 `GainEffect`） |
| `*GainPowerWhenAttackingLevel2(POWER)` / `Level3(POWER)` | 攻击时，若正面角色等级恰好 2（`Exactly`）/ 等级 3 以上（`OrMore`）则自身 +POWER；卡文是“等级 2 以上”时不要直接套 Level2 宏，需显式 `If Compare TargetCardsLevel 2 OrMore` |
| `*ExchangeCardInLevelWithWaitingRoom(LEVELREQ,WRREQ)` | 等级区满足条件 1 的卡与休息室满足条件 2 的卡互换（如 `(Any,Any)`） |
| `*GainPowerOnPlay(POWER)` / `*OnPlayGainPower(POWER)` / `*OnPlayGainPowerForEach(POWER,TRAITLIST)` | 登场时自身 +POWER（`*OnPlayGainPower` 宏体省略 TargetSelf，官方宏可用；按宏调用即可） |
| `*GivePowerOnPlay(POWER,TRAITLIST)` | 登场时选择 1 个指定特征己方角色 +POWER |
| `*OnAttackMill1PutLevel0OnField` / `*OnAttackMill1PutLevel0OnStage` | 攻击时若其他角色 ≤1，翻顶 1 送休息室；若是等级 0 角色则放到后列任意空位 |
| `*RedLevel1Bomb` | 红潮 1 级炸弹：倒置时战斗对手等级 1 以下则倒置它 |
| `*Downgrade` | 选对手 1 个等级 ≥1 的角色，对手从休息室选 1 个等级 < 该等级的角色互换位置（对手早出降级互换） |
| `*SendEarlyPlayToWaitingRoom` | 选对手舞台上等级高于对手等级的角色（早出）送休息室 |

> 完整宏列表见随附的 `assets/CommonEffects.txt`（引擎宏库，当前版本 239 个 `Define:`），速查表见 `references/common-effects-index.md`；这里列出两份卡表与 Overlord/Persona 等参考卡表常用/易错的宏。遇到不确定的宏名，先在宏库里 `grep -n "^Define: 宏名"` 查定义，不要臆造。

查询宏定义的示例：

```bash
grep -n "^Define:" assets/CommonEffects.txt | head -50
grep -n -A 15 "^Define: Scry" assets/CommonEffects.txt
```

常见误用：
- `*CheckAndAdd(NUMBER)` 等旧宏内部可能仍调用已弃用命令（如 `ChooseCard`）；官方卡表仍在使用这些宏。validator 只检查宏存在/参数个数，不展开宏体；若手写展开版，用新命令 `ChooseCardsFromTargets`，若用官方宏则保留宏调用并记录。
- `*Act1RestSelfSalvageBrainstorm(Any)` 等带 `TRAITLIST` 宏在无特征要求时传 `Any`；宏体会生成 `HasTrait Any`（引擎按无特征限制处理），按宏签名写即可，不要自己改写成奇怪的 `IsCharacter && HasTrait Any` 以外的形式。
- `*DropSearch(TRAITLIST)` 宏体是 `SearchDeck HasTrait TRAITLIST`（未显式写 `IsCharacter`）；卡文要求角色时仍按官方宏使用，并在报告里说明。
- `*Healer` 自带 `Auto: OnPlay` + `Tag Healer` + `Text`；如果效果原文是“登场时，你可以回复”，写在卡里的 `Auto: OnPlay` 下方会重复嵌套，应视结构直接用 `*Healer` 或仅用 `*OptionalHeal`。它内嵌的 `Text` 是「【自】此卡从手牌登场时，你可以将自己时计区上方1枚卡送入控室。」（用“时计区上方1枚卡/控室”等旧译词），故用 `*Healer` 后**不要再追加 JSON 的 `Text`**；若卡面原文措辞与宏文本不同且必须逐字呈现，改手写展开（等价手写见上表：`Auto: OnPlay { If Compare CardsInClock 1 OrMore { Question_Obvious …; If Yes { Heal } } }` + 自己的 `Text`）。
- `*OptionalHeal` / `*OptionalDraw` / `*OptionalDrawDiscard` 只是可复用的代码片段，**不带时机**，必须放在 `Auto:` / `Act:` / 其他块内部。
- `*OptionalHeal` 的宏体是 `Question_Obvious` + `If Yes { Heal }`，没有“时计区有卡”判断。官方手写表常写成 `If Compare CardsInClock 1 OrMore { Question ...; If Yes { Heal } }`：两者是同一效果的两种写法（差别只是手写版空时计区不弹窗，且 `Question` 是真实询问、`Question_Obvious` 对 AI 恒为是）。看到官方展开写法不必改自己的宏调用。
- **官方卡表存在把 `*OptionalHeal` 直接写在卡顶层（前面没有 `Auto: OnPlay`）的错误**（如 PRS/S138-061，共 4 张）：宏体不带时机，这样写永远不触发。对照官方卡表时不要照抄这种写法；要么包进 `Auto: OnPlay { *OptionalHeal }`，要么用自带时机的 `*Healer`。validator 会在给了 `--common-effects` 时报 `timing-less macro ... at card level`。
- `*Scry` 不带时机，放在 `Auto:` 块内；`*ScryOnPlay` / `*OnPlayScry` 才自带 `Auto: OnPlay`。
- `*OnAttackCheck2ChooseTrigger` 是“攻击时看顶 2，选 1 放回卡组顶，其余进休息室”，不是“触发两次”；双触发见 `*OnAttackPay1ToDoubleTrigger` 或 `GainSpecialEffect DoubleTrigger`。

### 10.3 高潮宏对照

> “颜色”列表示宏是否自带 `Color`。写“无”表示宏不设置颜色，卡头仍必须写 `Color`（高潮卡打出处需要颜色条件）。

| 宏 | Trigger | 颜色 | 永续 | 触发效果 |
|---|---|---|---|---|
| `*2SoulClimax` | `DoubleSoul` | 无 | 全体魂 +2 | 无额外 |
| `*1K1Climax` | `DoubleSoul` | 无 | 全体 +1000/+1 | 无额外 |
| `*DrawClimax` | `DoubleSoul` | 无 | 无 | 抽 1，选 1 个角色 +2000/+1 |
| `*ChoiceClimax` | `Choice` | Y | 全体 +1000/+1 | 选休息室有魂触发的角色回手/库存 |
| `*DoorClimax` | `Door` | R | 全体 +1000/+1 | 休息室 1 个角色回手 |
| `*GateClimax` | `Gate` | B | 全体 +1000/+1 | 休息室 1 张高潮回手 |
| `*StandbyClimax` | `Standby` | R | 无 | 休息室等级 ≤ 自己等级 +1 的角色横置放舞台 |
| `*WindClimax` | `Wind` | Y | 全体 +1000/+1 | 对手 1 个角色回手 |
| `*BarClimax` | `Bar` | G | 全体 +1000/+1 | 这张卡回手，卡组顶 1 张进库存 |
| `*BookClimax` | `Book` | B | 全体 +1000/+1 | 抽 1 |
| `*BagClimax` | `Bag` | G | 全体 +1000/+1 | 卡组顶 1 张进库存 |
| `*ShotClimax` | `Shot` | Y | 全体 +1000/+1 | 本次伤害被取消时给对手 1 伤害 |

> 自定义图标（`Recovery`、`Focus`）没有现成高潮宏：必须在文件顶部写 `CustomTriggerIcon` + `CustomTriggerEffect`，卡头写 `Trigger Recovery` / `Trigger Focus`，再自己写永续与触发效果。**`recovery` 不是 `*DoorClimax`。**
>
> TCGToolWS 图标名到 CyberWS 的完整对应（`draw`→Book、`treasure`→Bar、`stock`→Bag、`bounce`→Wind、`recovery`→Custom Recovery、`focus`→Custom Focus）见 19.3 节。
>
> 高潮宏自带 `Color` 时，官方卡表通常**不写 `Color` 行**：`*ChoiceClimax`(Y)、`*DoorClimax`(R)、`*StandbyClimax`(R)、`*GateClimax`(B)、`*BookClimax`(B)、`*BarClimax`(G)、`*BagClimax`(G)、`*WindClimax`(Y)、`*ShotClimax`(Y)。`*2SoulClimax`、`*1K1Climax`、`*DrawClimax` 及自定义触发高潮需要显式写 `Color`。

### 10.4 两份卡表的风格差异

- **Macross/SE45**：
  - 大量使用 `*Macro`（如 `*PowerOnMyTurn`、`*OnAttackGivePower`、`*Check4Add1`）。
  - `Combo` + Link 潮的判断较多。
  - 角色等级 3 常见 `Soul 2`。
- **TouHou/S130**：
  - 更常写显式代码块（`Auto:` / `Cont:` / `Act:`）。
  - 出现 `Act_Backup`、`Counter` 事件、`InMemory`、标记、`MoveCards` 等。
  - 同样使用日文 `Name` + 中文 `Text`。
- 两者都遵循同一套 DSL；差别只是“用宏还是展开写”。生成时优先模仿同系列已有卡。

---

## 11. 把中文卡文翻译成代码的流程

### 11.1 十步法

1. **判断卡类型**：角色 / 事件 / 高潮。
2. **填卡头**：卡号、卡名、颜色、等级、费用、力量、魂、特征、触发、Combo。
3. **切分卡文**：按 `【自】`、`【起】`、`【永】`、`【自】【CX联动】`、`【起】【反击】` 切效果。
4. **识别时机**：`时` / `开始时` / `攻击时` / `倒置时` / `放置到舞台时` / `从舞台放置到休息室时`。
5. **识别费用**：方括号 `[...]` 里的内容；注意 `(1)` = 1 库存。
6. **识别条件**：`的话`、`你的回合中`、`其他...有 N 个以上`、`等级在 N 以上`、`卡组在 N 张以下`。
7. **识别目标**：`选择`、`至多`、`任意`、`自己/对手`、`角色/卡`、`休息室/卡组/手牌`。
8. **识别动作**：抽、看、公开、加入手牌、放置到舞台、返回手牌、送休息室、送库存、思出、横置、竖置、倒置、交换、洗切、造成伤害、回复。
9. **处理可选/选择/重复/延迟**：`你可以` → `PayCost`/`Question`；`以下 N 个选 1` → `MultipleChoiceQuestion`；`执行 N 次` → `Repeat N`；`下一个...开始时` → `ScheduleEffect`。
10. **补 `Text` 和 `EndCard`**，按第 14 节校验。

### 11.2 切分示例

卡文：

> 【自】[1张手牌放置到休息室] 这张卡从手牌放置到舞台时，你可以支付费用。支付了的话，你公开自己卡组顶1张卡，从自己的休息室选择1张等级X以下的角色卡返回手牌。X是公开的卡的等级。（高潮卡视为0级。公开的卡放回原处）

切分：

| 片段 | 结论 |
|---|---|
| `【自】` | 自动能力 |
| `[1张手牌放置到休息室]` | 费用：`Discard 1 Any` |
| `这张卡从手牌放置到舞台时` | 时机：`OnPlay` |
| `你可以支付费用` | `PayCost` 可选 |
| `支付了的话` | 费用支付后的效果块 |
| `公开自己卡组顶1张卡` | `TargetTop Deck 1` + `Reveal` |
| `X是公开的卡的等级` | `SetXValue TargetCardsLevel` |
| `从休息室选择1张等级X以下的角色卡返回手牌` | `SearchLocationForTargets WaitingRoom 1 1 Compare ThatCardsLevel X OrLess && IsCharacter` + `RevealTargets` + `MoveCard Hand` |
| `高潮卡视为0级` | 引擎默认；无需额外代码 |
| `公开的卡放回原处` | `Reveal` 会自动放回；无需 `EndPeek` |

结果：

```text
Auto: OnPlay
{
    PayCost Discard 1 Any
    {
        TargetTop Deck 1
        Reveal
        SetXValue TargetCardsLevel
        SearchLocationForTargets WaitingRoom 1 1 Compare ThatCardsLevel X OrLess && IsCharacter
        RevealTargets
        MoveCard Hand
    }
}
Text 【自】[1张手牌放置到休息室] 这张卡从手牌放置到舞台时，你可以支付费用。支付了的话，你公开自己卡组顶1张卡，从自己的休息室选择1张等级X以下的角色卡返回手牌。X是公开的卡的等级。（高潮卡视为0级。公开的卡放回原处）
```

---

## 12. 常见效果模板

### 12.1 常时自身强化

```text
Cont: GiveSelf
{
    If MyTurn
    {
        GainPower 1000
    }
}
```

或：

```text
*PowerOnMyTurn(1000)
```

### 12.2 条件常时强化

```text
Cont: GiveSelf
{
    If StageContains 2 Other && HasTrait 音楽|パイロット
    {
        GainPower 2000
    }
}
```

### 12.3 全场/其他角色强化

```text
Cont: GiveAll
{
    If Other && HasTrait 幻想郷
    {
        GainPower 500
    }
}
```

### 12.4 应援

```text
Cont: Assist
{
    GainPower 500
}
Tag Backstage
```

### 12.5 登场检索

```text
Auto: OnPlay
{
    SearchDeck IsCharacter && Compare ThatCardsLevel 1 OrLess
}
```

### 12.6 登场可选支付 + 检索

```text
Auto: OnPlay
{
    PayCost 1 Discard 1 Any
    {
        SearchDeck HasTrait 音楽|パイロット
    }
}
```

### 12.7 看顶 N 选 1 加入手牌

```text
Peek Deck 4
ChooseCardsFromTargets 0 1 HasTrait 音楽|パイロット && IsCharacter
RevealTargets
MoveCard Hand
PutTheRestIntoTheWaitingRoom
```

- 卡文写「看」就用 `Peek`（私有查看）；`RevealUpTo` 表示把顶 N 张**公开**，只有卡文写「公开／展示」时才用。
- `Peek` 之后选牌前加 `If HasTarget`；`RevealUpTo` 之后同理。
- 选中的卡用 `RevealTargets` 展示后加入手牌，剩余用 `PutTheRestIntoTheWaitingRoom`。
- 不要用 `RevealUpTo` 代替 `Peek` 来“少写一层 RevealTargets”，那会把未选的卡也暴露给对手。

### 12.8 公开顶 1，若是特征卡则强化

```text
Auto: OnPlay
{
    TargetTop Deck 1
    Reveal
    IfTarget HasTrait 幻想郷
    {
        TargetSelf
        GainPower 2000
    }
}
```

### 12.9 攻击时强化

```text
Auto: OnAttack
{
    TargetLocation Stage
    AIChoice GainPower 1000
    ChooseCharacterFromTargets 选一个角色战斗力+1000
    GainPower 1000
}
```

或：

```text
*OnAttackGivePower(1000,Any)
```

### 12.10 CX 联动

卡头：

```text
Combo いけないボーダーライン
```

推荐写法（官方参考卡表常用，精确监听指定高潮）：

```text
Auto: OnSpecificClimaxPlay いけないボーダーライン
{
    If StageContains 2 Other && HasTrait ...
    {
        ...
    }
}
```

等价写法（在攻击等其他时机里检查高潮区）：

```text
Auto: OnAttack
{
    If Climax いけないボーダーライン
    {
        ...
    }
}
```

> 条件里出现“高潮区有「X」”且前置文本是【CX联动】时，优先 `Combo X` + `Auto: OnSpecificClimaxPlay X`；如果同一能力还依赖“攻击时”等另一时机，则用对应时机 + `If Climax X`。

Link 潮的复杂判断（Macross 样本）：

```text
If Climax AXIA〜ダイスキでダイキライ〜 || LocationContains Climax 1 HasTrait Link && LocationContains WaitingRoom 1 NameEquals AXIA〜ダイスキでダイキライ〜 && LocationContains Memory 2 NameEquals 翔べ女神
```

### 12.11 倒置时炸弹

```text
Auto: OnReversed
{
    TargetBattleOpponent
    IfTarget OnStage && Compare TargetCardsLevel 0 OrLess && Not CardPosition Reverse
    {
        Question 是否将战斗对手倒置?
        If Yes
        {
            Reverse
        }
    }
}
```

或 `*RedLevel0Bomb`。

### 12.12 再演

```text
Auto: Encore Discard 1 IsCharacter
{
}
Text 【自】再演[手牌中1张角色卡放置到休息室]
```

或 `*HandEncore` / `*ClockEncore`。

### 12.13 助太刀

简单：

```text
Backup 2000
```

复杂：

```text
Act_Backup: 1
{
    TargetMyCharacterInBattle
    GainPower 2000
}
ActivationRequirement Compare MyLevel 1 OrMore
```

### 12.14 反击事件

```text
Event: ...
Counter
Effect:
{
    PayCost Rest 1 CardPosition Stand
    {
        ...
    }
}
```

### 12.15 集中

```text
Act: 1 RestSelf
{
    Brainstorm 4
    PerClimax
    {
        ...
    }
}
```

或 `*Act1RestSelfDrawBrainstorm`。

### 12.16 休息室回收

```text
SearchLocationForTargets WaitingRoom 1 1 IsCharacter && Compare ThatCardsLevel X OrLess
RevealTargets
MoveCard Hand
```

或 `SearchWaitingRoom ...`。

### 12.17 替换（Change / PlaceOnRememberedSlot）

默认“此卡变成/换成另一张卡”用 `Change`（放在此卡刚离开的位置并触发 OnChange）：

```text
Act: SendSelf WaitingRoom
{
    SearchLocationForTargets WaitingRoom 1 1 NameEquals <卡名>
    Change
}
```

若卡文是“将此卡放置到休息室，从手牌/休息室选择 1 张卡**放置到此卡原来的位置**”，且不希望触发 Change 语义，可用 `RememberSlot` + `PlaceOnRememberedSlot`（官方参考卡表在 `PayCost ... SendSelf WaitingRoom` 里用）：

```text
Auto: OnSpecificClimaxPlay <高潮名>
{
    If Compare MyLevel 2 OrMore
    {
        RememberSlot
        PayCost 1 Discard 1 Any SendSelf WaitingRoom
        {
            SearchLocationForTargets WaitingRoom 0 1 NameEquals <目标卡名>
            PlaceOnRememberedSlot
            SearchWaitingRoom NameEquals <另一卡名>
        }
    }
}
```

> `RememberSlot` 只记住当前效果内的舞台位置；`RememberTargets` 才是跨效果记住卡。

### 12.18 绊 / 共鸣

绊（BOND）是关键词/标记，**不是特征**；卡文含「绊」时不要写 `HasTrait 絆`。

```text
Auto: OnPlayedNormally
{
    PayCost Discard 1 Any
    {
        Bond <卡名>
    }
}
```

也可以显式写（官方参考卡表也常见）：

```text
Auto: OnPlay
{
    PayCost Clock RestSelf
    {
        SearchWaitingRoom NameEquals <卡名>
    }
}
```

- 检查“持有绊”的卡：`NarrowTargets With BOND` 或 `TargetLocation ...; NarrowTargets With BOND`。
- 检查“是这张卡记住的绊对象”等：`RememberedByThisCard` / `BondTargetOfSavedTarget`。
- 官方宏：`*Bond1(CARDNAME)`、`*BondClock(CARDNAME)`、`*BondDiscard(CARDNAME)`。

共鸣（Resonate）是租借/公开手牌同名卡的费用，与绊不同：

```text
Auto: StartOpponentAttackPhase
{
    PayCost Resonate <卡名>
    {
        ...
    }
}
```

### 12.19 标记（Marker）

标准写法（源卡从休息室选卡放到自身下方）：

```text
Auto: OnPlay
{
    TargetSelf
    SaveTargets
    SearchLocationForTargets WaitingRoom 0 1 NameEquals <卡名>
    If HasTarget
    {
        Reveal
        MarkerTargetsUnderSavedTarget_FaceUp
    }
}
```

若效果是“公开卡组顶，若满足条件则放到自身下方”，官方也常用：

```text
Auto: OnPlay
{
    TargetTop Deck 1
    Reveal
    IfTarget HasTrait <特征>
    {
        Marker_FaceUp
    }
}
```

使用标记：

```text
TargetSelf
TargetLocation Marker
NarrowTargets NameEquals <卡名>
PlaceOnStage False True True False
```

或 `TargetLocation Marker; FirstTarget; MoveCard Stock` / `MoveCard WaitingRoom`。

### 12.20 记忆（Memory）

**只在回忆区触发 Auto/Act：** 效果块后加 `InMemory`（如 `Auto: StartMyEncoreStep { ... } Quick InMemory`）。

**回忆区有此卡 → 给其他卡能力：** 用 `Cont: Memory` 作用域 + `MyCard` 过滤（不要用 `InMemory` + `Cont: GiveSelf`）：

```text
Cont: Memory
{
    If MyCard && NameEquals <目标卡名>
    {
        GainEffect
        {
            Cont: GiveSelf
            {
                ...
            }
            Text ...
        }
    }
}
Text 【永】MEMORY 你的回忆区有这张卡，你所有的「<目标卡名>」获得以下能力。...
```

**回忆区有此卡 → 自身效果：** 用 `Cont: GiveSelfInMemory` 或 `Cont: GiveSelfEverywhere`。

**“回忆区有此卡”作为条件：** `LocationContains Memory 1 NameEquals <本卡名>` 或 `InLocation Memory`（仅用于条件判断，不用于赋予能力）。

### 12.21 经验卡（InLevel）与普通 Experience 条件

**“等级区有这张卡时给其他卡能力”**：

```text
Cont: LevelGiveAllYourCards
{
    If LocationContainsOrLess Level 1 && NameEquals <本卡名>
    {
        ...
    }
}
InLevel
Text 【永】经验 ...
```

**“经验 N 以上”**（等级区卡的等级合计）：

```text
If Compare Experience 3 OrMore
{
    ...
}
```

### 12.22 0 费使用（HandAction）

```text
HandAction Send 1 WaitingRoom NameEquals <卡名>
{
    TargetSelf
    PlaceOnStage False True True False
}
ActivationRequirement Compare MyLevel 3 OrMore
Text 【永】你从手牌中使用这张卡时，可以选择自己1个「<卡名>」放置到休息室。这样做的话，这张卡0费使用。
```

- `ActivationRequirement` 写在 `HandAction` 块之后，用于等级/颜色条件。
- 不能写成 `Cont: InHand { ... GainEffect ... }`；`Cont: InHand + GainSpecialEffect IgnoreColorRequirement` 只用于“无视颜色要求”，不是替代打出流程。
- 手牌费用里若写弃牌，注意不能弃掉自身（通常指定其他卡名或 `WaitingRoom` 的指定卡）。

### 12.23 双触发与“执行 2 次触发检查后”的效果

```text
Auto: OnAttack
{
    GainSpecialEffect DoubleTrigger
    GainEffect
    {
        Auto: OnThisTriggerCheck
        {
            TargetTop Stock 1
            MoveCard WaitingRoom
        }
        TimesPerTurn 1
        Quick
    }
}
Quick
Text 【自】这张卡攻击时，那次攻击中你在触发步骤执行2次触发判定。执行2次的话，你将库存顶1张卡放置到休息室。
```

- `*OnAttackPay1ToDoubleTrigger` 是“支付 1 库存执行 2 次触发检查”，与“触发检查后弃库存”不同。
- 若只是获得双触发而无后续效果：`GainSpecialEffect DoubleTrigger`。
- `Auto: OnThisTriggerCheck` 表示“这张卡的触发检查时”。

### 12.24 跨效果记住选择（RememberTargets）

```text
Auto: OnPlay
{
    TargetLocation Stage
    NarrowTargets Other
    ChooseCharacterFromTargets Choose a character.
    RememberTargets
}
Text ...
Auto: OnSentFromStageToWaitingRoom
{
    TargetRemembered
    NarrowTargets OnStage
    MoveCard WaitingRoom
}
Text ...
```

- 条件检查：`If StageContains 1 RememberedByThisCard`。
- 不要用 `SaveTargets` / `LoadTargets`，它们不跨效果持久。

### 12.25 自定义事件（OnCustomEvent / TriggerCustomEvent）与 EffectText

部分“联动/追击”效果（如 Overlord 079 的 Evileye 联动）用自定义事件：

```text
GainEffect
{
    Auto: OnCustomEvent EvileyeA
    {
        If Not StageContains 1 Other && NameEquals <本卡名>
        {
            Question_Obvious 是否追击?
            If Yes
            {
                TriggerCustomEvent RennerA
            }
        }
    }
    Quick
    EffectText Following up on Evileye
}
```

- `EffectText` 像 `Text`，但不显示在卡牌预览。
- 自定义事件名（如 `EvileyeA`、`RennerA`）是人为约定的标识符，需与另一张卡的 `TriggerCustomEvent` 对应；不会出现在 JSON 文本里，参考卡表已给出固定命名时照抄并确认两端一致，不确定时在报告里标出。
- 复杂联动（如“你在自己的某卡 CX联动选择效果执行后，可以再执行未选择的效果”）可能表现为给自身 `GainEffect` 添加 `OnCustomEvent` 监听 + 对应卡 `TriggerCustomEvent`；若参考卡表存在，按参考卡表的结构实现，不要只写文字说明。

### 12.26 阶段/位置条件

- 位置：`InLocation LeftCenterStage` / `MiddleCenterStage` / `RightCenterStage` / `LeftBackStage` / `RightBackStage` / `CenterStage` / `Backstage`。
- 对手版本在 `TargetLocation` / `LocationContains` / `InLocation` 里加 `Opponent` 前缀：`OpponentCenterStage`、`OpponentBackstage`、`OpponentStage`。
- “前列没有其他角色”：`LocationContainsOrLess CenterStage 0 Other`。
- “正面无角色或倒置”：`FacingIsEmptyOrReversed`。
- “战斗中且不在再演步骤”：`InBattle && Not Phase Encore`。

### 12.27 记忆/等级区/区域展示补充

- 展示牌组顶 N 张并选择：`RevealUpTo Deck N` → `If HasTarget { ChooseCardsFromTargets 0 1 <条件> ... }`；`RevealUpTo` 已公开牌，之后不需要额外 `RevealTargets`（`Peek` 才需要 `RevealTargets` 在加入手牌前展示）。
- AI 辅助选卡提示：`AIChoice AddToHand` 写在 `ChooseCardsFromTargets` 前。
- 选择目标不强制时：`ChooseCharacterFromTargets_Optional`。
- 只取第一个目标：`FirstTarget`；反转某区域目标：`ReverseTargets <区域>`。
- 移动卡到对手区域：`MoveCard OpponentWaitingRoom` / `MoveCard OpponentDeck` / `MoveCard OpponentMemory`。

### 12.28 延迟效果

```text
ScheduleEffect StartDrawPhase
{
    Effect:
    {
        ...
    }
}
```

### 12.29 多选一

```text
MultipleChoiceQuestion 选择效果。\n1. ...\n2. ...|效果1|效果2
If Answer 0
{
    ...
}
If Answer 1
{
    ...
}
```

### 12.30 可选抽 / 回血 / 伤害

```text
*OptionalDraw
*OptionalHeal
*OptionalBurn(3)
```

### 12.31 随机弃对手手牌

```text
TargetLocation OpponentHand
ChooseRandomTarget
MoveCard OpponentMemory
```

### 12.32 持续到对手回合结束

```text
UntilEndOfOpponentsTurn
GainPower 2000
```

或：

```text
UntilEndOfOpponentsTurn
GainEffect
{
    ...
}
```

### 12.33 等级 N 以上获得能力（Cont + GainEffect，而不是 ActivationRequirement）

```text
Cont: GiveSelf
{
    If Compare MyLevel 2 OrMore
    {
        GainEffect
        {
            Act: 1 SendSelf WaitingRoom Discard 1 Any
            {
                SearchLocationForTargets Hand 0 1 NameEquals <卡名>
                Change
            }
            Text ...
        }
    }
}
Text 【永】你的等级在2级以上的话，此卡获得以下能力。...
```

> 若能力本身是原卡已有的 Act，仅限制在等级 N 以上才能发动，用 `ActivationRequirement Compare MyLevel N OrMore`；若卡文是“等级 N 以上时获得以下能力”，用上面的 `Cont + GainEffect`。

### 12.34 本回合不能进行第 4 次以上攻击

```text
SearchLocationForTargets WaitingRoom 0 1 IsCharacter && Compare ThatCardsLevel 0 OrLess && HasTrait <特征>
PlaceOnStage True True True False
TargetLocation Stage
GainEffect
{
    Cont: GiveAll
    {
        If Compare AttacksThisTurn 3 OrMore
        {
            GainSpecialEffect CannotAttack
        }
    }
    Text 【永】你不能进行第4次以上的攻击
}
```

### 12.35 指定触发图标的触发检查（不是任意高潮）

```text
Auto: OnTriggerCheck
{
    IfOther IsClimax && HasTrigger Gate
    {
        PayCost Discard 1 Any
        {
            SearchWaitingRoom IsCharacter
        }
    }
}
```

也可写成：

```text
Auto: OnTriggerCheckClimax
{
    IfOther HasTrigger Standby
    {
        Question Draw a card?
        If Yes
        {
            DrawCard
            Discard 1 Any
        }
    }
}
```

- `OnTriggerCheck`：任意己方角色触发检查时；`IfOther` 此时指触发检查的卡。
- `OnTriggerCheckClimax`：翻到**任意**高潮时；配合 `IfOther HasTrigger <图标>` 指定图标；卡文明确说“翻到高潮卡时”优先用这个。
- `OnThisTriggerCheck`：这张卡自己的触发检查时。

### 12.36 仅在本回合登场期间有效的触发能力

```text
Auto: OnPlay
{
    GainEffect
    {
        Auto: OnAttack
        {
            PayCost 1 Discard 2 Any
            {
                SearchLocationForTargets Deck 0 2 IsCharacter && HasTrait <特征>
                RevealTargets
                MoveCards Hand
                ShuffleLocation Deck
            }
        }
    }
}
Quick
Text 【自】[(1) 2张手牌放置到休息室] 此卡从手牌放置到舞台的回合中，此卡攻击时，你可以支付费用。...
```

或者简单的当前回合判定：

```text
Auto: OnAttack
{
    If PlayedThisTurn
    {
        ...
    }
}
```

### 12.37 高潮阶段/战斗中不受对手自动效果伤害（完整形式）

```text
Auto: OnAttack
{
    If Climax <高潮名> &&& StageContains 2 Other && HasTrait <特征>
    {
        Burn 1
        ApplyEffectToPlayerUntil ReceiveNoDamageFromAutoEffects EndOfOpponentsTurn Phase Climax && Not MyTurn
        UntilEndOfOpponentsTurn
        GainEffect
        {
            Cont: GiveSelf
            {
                If InBattle && Not Phase Encore
                {
                    GainSpecialEffect ReceiveNoDamageFromAutoEffects
                }
            }
        }
    }
}
```

> `If Climax <卡名>` 后接其他条件：`&&&` 是官方主流写法，`&&` 在官方卡里也有（如 `If Climax 虜にしてア・ゲ・ル♡ && StageContains 3 Other`）且能正常解析。两种都不是错误；同一文件里保持一种即可，没有参考卡表时用 `&&&`。

### 12.38 精确张数条件（不是“以上/以下”）

```text
TargetLocation Memory
NarrowTargets NameEquals <卡名>
If Compare TargetCount 1 Exactly
{
    ...
}
```

`TargetCount` 是经过 `TargetLocation` / `NarrowTargets` 过滤后的数量；`Compare MyLevel N Exactly` 表示“正好等级 N”。

### 12.39 多张检索与多位置放置

```text
SearchLocationForTargets WaitingRoom 0 3 NameEquals <卡名A>|<卡名B>
PlaceOnStage False True True False
```

- `SearchLocationForTargets [区域] [Min] [Max] [条件]` 的 Max 可大于 1；`PlaceOnStage` 可对选出的多张目标逐一放置到不同位置。
- 若卡文是“从手牌选择至多 1 张放到舞台任意位置”：`SearchLocationForTargets Hand 0 1 NameEquals <卡名>` + `PlaceOnStage False True True False`。
- “翻出的那些卡**全部**满足条件”：`Mill 2` 后 `NarrowTargets <条件>` + `If Compare TargetCount 2 OrMore`（或 `RevealUpTo Deck N` + `If HasTarget` + `NarrowTargets ...`）。
- “从牌组顶公开至多 N 张，从其中选 1 张加入手牌，其余进休息室”：

```text
RevealUpTo Deck 3
If HasTarget
{
    AIChoice AddToHand
    ChooseCardsFromTargets 0 1 <条件>
    RevealTargets
    MoveCard Hand
    PutTheRestIntoTheWaitingRoom
}
```

### 12.40 手牌减费/手牌赋予（Cont: GiveHand + IfOwner）

```text
Cont: GiveHand
{
    IfOwner InLocation Backstage
    {
        If NameEquals <手牌目标卡名> &&& LocationContains Backstage 1 NameEquals <另一卡名>
        {
            ChangeCost -1
        }
    }
}
Text 【永】后列有此卡且...的话，你手牌的「<手牌目标卡名>」费用-1。
```

### 12.41 角色助太刀头字段

```text
Character: ...
Level 2
Cost 1
Trigger Soul
...
Backup 3000
Auto: OnUseThisCardsBackup
{
    ...
}
Text ...
```

- 角色卡的 `Backup N` 自动生成“助太刀 N”的助太刀效果（费用/等级按卡头与卡文；需要额外效果用 `Auto: OnUseThisCardsBackup`）。
- 角色卡**不需要** `Counter`；`Counter` 只用于事件卡头。
- 若卡文写明“助太刀N 等级M”且带额外限制/费用，仍可用 `Backup N` + `ActivationRequirement` 或完整 `Act_Backup`。

### 12.42 从手牌/牌组以外放置到舞台的时机

```text
Auto: OnPlay|PlacedBy <卡名或效果文本>
{
    ...
}
```

- `OnPlay` = 从手牌正常放置到舞台；`PlacedBy <卡名>` = 被指定卡效果放置到舞台；竖线合并表示二者任一。
- 若卡文是“通过「X」放置到舞台时，你可以回复”：用 `Auto: OnPlay|PlacedBy X { *OptionalHeal }`。
- `PlacedBy [全部大写效果文本]` 也支持效果文本匹配；不确定时用卡名形式。
- 「通过待机图标（standby）的效果放置到舞台时」写作 `Auto: OnPlay|PlacedBy Standby`。`PlacedBy` 后面是引擎的放置标记 / 触发图标名，不是宏名：不要写 `PlacedBy StandbyClimax`（`*StandbyClimax` 只是高潮宏名，写成它能力将永不触发）。其他角色/对手视角对应 `OnOtherPlacedBy Standby` / `OnOpponentPlacedBy Standby`。

### 12.43 与目标共享特征（SameTraitAsSavedTarget）

```text
TargetLocation Stage
ChooseCharacterFromTargets 选择自己的1个角色
SaveTargets
MoveCard Stock
If HasTarget
{
    TargetTop Deck 1
    Reveal
    IfTarget SameTraitAsSavedTarget
    {
        PlaceOnStage False True True False
    }
}
```

- `IfTarget SameTraitAsSavedTarget` 检查当前目标（公开的牌）与保存目标（被移动角色）是否共享至少 1 个特征；官方参考也可能把 `SaveTargets` 放在 `MoveCard` 之后。

### 12.44 卡组内同名张数/必须拥有某卡才能使用

- 卡文“此卡和与此卡同名的卡在卡组中至多可以投入 N 张”：卡头写 `DeckLimit N`。
- 卡文“同名的卡可以投入任意张数”：卡头写 `Army`。
- 卡文“你没有「X」的话，此卡不能从手牌中使用”：卡头写 `Requirement StageContains 1 NameContains X`（或 `NameEquals X`）；`NameContains` 支持 `A|B` 多语言卡名。
- 卡文“你不能从手牌中使用事件卡或助太刀”：`Cont: GiveSelf { GainSpecialEffect CannotUseEvents; GainSpecialEffect CannotUseBackup }`（作用在自身/所有者限制上，参考卡表按此写法）。
- “费用 0 以下”炸弹宏用 `*<Color>Cost0Bomb`（如 `*GreenCost0Bomb`、`*YellowCost0Bomb`），不是 `Level0Bomb`。

### 12.45 条件触发图标（ConditionalTrigger）

卡文“你的高潮区有 [icon:choice] 的高潮卡的话，所有区域的此卡获得 [icon:choice] 触发标记”：

```text
ConditionalTrigger Choice LocationContains Climax 1 HasTrigger Choice
Text 【永】...
```

- 字段放在卡头区域（`Trait` 等之后、效果块之前），后一行可跟 `Text` 说明。
- 图标若通常附带魂触发（如待机/门），用 `LoneStandby` / `LoneGate` 避免额外魂。
- 条件满足时这张卡在所有区域获得该触发图标；可用反例参考：`ConditionalTrigger LoneGate LocationContains Climax 1 HasTrigger Gate`。

### 12.46 警铃（Alarm）

`Alarm` 是效果块**后缀**，表示该 `Auto:` 只在“这张卡位于己方时计区最上方”时触发：

```text
Auto: StartMainPhase
{
    *OptionalDrawDiscard
}
Alarm
Text 【自】【时计区】警铃 ...
```

- 永续警铃用 `Cont: Alarm`（见第 9 节）；自动/起动警铃在块后写 `Alarm`。
- `Alarm` 与 `InMemory` / `InLevel` / `InWaitingRoom` 一样都是后缀，不是前缀。

### 12.47 单卡不能再演（CannotEncoreThis）

卡文“此卡或此卡的战斗对手倒置时，那个回合中，那个角色不能使用再演”：

```text
Auto: OnOpponentReverse|OnReversed
{
    TargetBattleOpponent
    IfTarget CardPosition Reverse
    {
        TargetBattleOpponent
        GainSpecialEffect CannotEncoreThis
    }
    TargetSelf
    IfTarget CardPosition Reverse
    {
        TargetSelf
        GainSpecialEffect CannotEncoreThis
    }
}
```

- 官方旧代码可能用 `IfThatCard`（已弃用）；新写可用 `IfTarget`（基于当前目标第一张）。
- `CannotEncoreThis` 是**单卡**不能再演；`BlockEncore` / `BlockOpponentEncore` 是整回合玩家级封锁，二者不要混用。

### 12.48 伤害被取消时造成相同伤害

```text
Auto: OnDamageCancel
{
    *OptionalBurn(LastDamageGiven)
}
TimesPerTurn 1
Text 【自】这个能力1回合至多发动1次。此卡造成的伤害被取消时，你可以给对手造成相同伤害。
```

等价手写：`SetXValue LastDamageGiven` + `Burn X`；`LastDamageGiven` 是触发本次能力的伤害量比较值。

- 卡文有“**你可以**给对手造成相同的伤害”才用 `*OptionalBurn(LastDamageGiven)`；没有“可以”时是强制伤害，写 `SetXValue LastDamageGiven` + `Burn X`，不要套 `*OptionalBurn`。
- `OnDamageCancel` / `OnDamageCanceled` 两种拼写官方都在用（官方文档：damage dealt by THIS card is canceled）；同一个文件里保持一种。
- 若卡文还带“选择自己其他1个角色，那个回合中，给予这个能力”，见 §12.72 的有限嵌套写法。

### 12.49 两区域卡互换（手牌↔休息室 / 等级↔休息室）

**手牌高潮与休息室高潮互换（官方写法）：**

```text
SearchLocationForTargets Hand 0 1 IsClimax && HasTrigger Bar
If HasTarget
{
    Reveal
    SaveTargets
    SearchLocationForTargets WaitingRoom 1 1 IsClimax && HasTrigger Bar
    AddCurrentToSavedTargets
    Reveal
    LoadTargets
    Exchange
}
```

**等级区与休息室各选 1 张互换：** 直接用宏 `*ExchangeCardInLevelWithWaitingRoom(Any,Any)`（前参为等级区条件，后参为休息室条件）。

- `Exchange` 需要当前目标正好 2 张；不要忘记在 `Exchange` 前把两边目标合并（`SaveTargets` / `AddCurrentToSavedTargets` / `LoadTargets`）。
- 通过搜索/选择取得另一半目标时，搜索后必须加 `If HasTarget` 再 `Exchange`；否则没有合法卡时 `Exchange` 会只剩 1 个目标。
- 这类互换通常不需要额外 `Quick`；`Quick` 会改变结算语义，文本未写就不要加。

### 12.50 区域内“所有卡都满足条件”

卡文“你的回忆区有 2 张以上，且回忆区全部是满足 X 的卡”：

```text
If Compare CardsInMemory 2 OrMore
{
    TargetLocation Memory
    NarrowTargets Not <不满足条件1> && Not <不满足条件2>
    If Compare TargetCount 0 Exactly
    {
        LoseLevel 1
    }
}
```

- 思路：找“不满足条件的卡”，数量为 0 即全部满足。
- 官方参考也可能写成 `Not LocationContains Memory 1 Not <条件>`；注意 `||` 优先级较低，复杂 OR 条件优先拆成嵌套 `If` 或用上面的 TargetCount 写法验证语义。

### 12.51 多高潮名 CX 联动 / 非高潮区条件型 CX 联动

- 卡头 `Combo` 支持用 `|` 写多个高潮名：`Combo Not Holding Back|Dream to Achieve`。
- 若【CX联动】文本**不是**“高潮区有 X”或“X 放置到高潮区时”，而是“支付把手牌中指定高潮卡放置到休息室的费用”：

```text
Combo Not Holding Back|Dream to Achieve
Auto: OnPlay
{
    PayCost Discard 1 NameEquals Not Holding Back|Dream to Achieve
    {
        SearchWaitingRoom NameEquals Not Holding Back|Dream to Achieve
    }
}
Text 【自】【CX联动】[手牌的「...」或「...」1张放置到休息室] 此卡从手牌放置到舞台时，...
```

- 不要机械套用 `Auto: OnSpecificClimaxPlay` / `If Climax`；先看【CX联动】后面的文本到底是“高潮区有/高潮放置到高潮区”还是“把手牌高潮作为费用”。

### 12.52 `PlaceOnStage` 任意位置 vs 空位

- “放到舞台任意位置”：`SearchLocationForTargets ...` → `PlaceOnStage False True True False`。
- “放到没有角色的位置（空位）”：`PlaceOnStage True True True False`（或 `True True False False` 限前列）。
- “放到后列空位”：`PlaceOnStage False False True False`。
- 官方宏 `SearchDeckToPlaceOnStage(REQUIREMENT, RESTED)` 可封装检索并放置到舞台。

### 12.53 特殊费用的触发性助太刀

```text
Auto: OnUseThisCardsBackup
{
    ...
}
Quick
ActivationRequirement Compare MyLevel 1 OrHigher
Text ...
Backup 3000
```

- `Backup N` 自动生成标准助太刀基础；额外效果用 `Auto: OnUseThisCardsBackup`，额外等级/时机限制用 `ActivationRequirement` / `Quick`。
- 若卡文的自费与标准助太刀不同（例如 `手牌中此卡公开放置到卡组底`），官方参考卡表仍可能保留 `Backup N` 并用 `OnUseThisCardsBackup` 补足；无法完整表达时保留参考写法并在报告中标注。
- 需要完全自定义费用/效果时改用 `Act_Backup: [费用] { ... }` + `ActivationRequirement`。

### 12.54 从手牌选择 1 张放到舞台

```text
SearchLocationForTargets Hand 0 1 NameEquals <卡名>
If HasTarget
{
    PlaceOnStage False True True False
}
```

- 从手牌选择角色放置到任意位置时，不需要先 `Reveal`/`RevealTargets`；`SearchLocationForTargets Hand ...` 已经是选择窗口。
- 可在此后接 `GainSoul 1` 等（此时当前目标仍是刚放下的卡）或 `TargetSelf` 重新指向源卡。

### 12.55 OR 费用与 CostOptions

卡文 `[(2) 或 手牌中的 1 张「X」放置到休息室]`：

```text
CostOptions 支付2库存|丢弃手牌中的X
PayCost 2 OR Discard 1 NameEquals <卡名>
{
    ...
}
```

- `CostOptions 文本1|文本2` 必须放在带 `OR` 的 `PayCost` 前一行，选项顺序与 `OR` 两侧对应。
- 费用里的 `Discard X Any` 支持变量 X（先用 `SetXValue`/`AddToXValue` 设好 X）。
- `SendClimax WaitingRoom` 只送走高潮区当前那张高潮，不能带 `NameEquals`；需要限定卡名时靠外层 `If Climax <卡名>` / `Combo <卡名>`。
- `Act:`/`PayCost` 支持多个 `&&&` 分段，如：
  `PayCost 1 Discard 1 Any &&& Rest 1 Other && CardPosition Stand && HasTrait 戦車道`。

### 12.56 搭乘（MarkerSelfUnderOther）

卡文 `【起】搭乘 [此卡正面朝上作为其他你的「X」的标记] ...`：

```text
Act: MarkerSelfUnderOther NameEquals <其他角色卡名>
{
    ...
}
```

- 带费用：`Act: 1 MarkerSelfUnderOther NameEquals <卡名>` 或 `PayCost MarkerSelfUnderOther NameEquals <卡名> && ...`。
- 也可写 `MarkerSelfUnderOther_FaceUp [条件]` / `_FaceDown`；条件参数通常直接写 `NameEquals ...`，是否需要 `Other` 按卡文/参考卡表。
- 此模式是把“这张卡作为标记放到另一张己方角色下面”，可作为起动能力费用或起动能力本身。

### 12.57 按图标过滤的集中（不是 PerClimax）

卡文“那些卡中每有 1 张触发标记是 <门> 的高潮，执行以下行动”：

```text
Act: 1 RestSelf
{
    Brainstorm 5
    TargetBrainstormed
    NarrowTargets HasTrigger Gate
    SetXValue TargetCount
    If Compare X 1 OrMore
    {
        Repeat X
        {
            ...
        }
    }
}
```

- `PerClimax` 只按“任意高潮卡”数量重复，不能按图标过滤；需要指定图标时用 `TargetBrainstormed` + `NarrowTargets HasTrigger <图标>` + `SetXValue TargetCount` + `Repeat X`。
- 任意高潮数量也可用 `Compare BrainstormedClimax N OrMore` / `SetXValue BrainstormedClimax`。
- `MillUpTo Deck N` 送掉的卡会成为目标，可 `NarrowTargets ...` 后 `SetXValue TargetCount`（例：数其中《戦車道》角色）。

### 12.58 连续查看/多次选择（ScryArea）

“看顶至多 3 张，选至多 1 张加入手牌，选至多 1 张放库存，其余休息室”：

```text
Peek Deck 3
ChooseCardsFromTargets 0 1 Any
MoveCard Hand
TargetLocation ScryArea
ChooseCardsFromTargets 0 1 Any
MoveCard Stock
PutTheRestIntoTheWaitingRoom
```

- 第一次 `ChooseCardsFromTargets` 会改变当前目标；移走第一张后，剩余牌仍在 ScryArea，但已不在当前目标列表，要用 `TargetLocation ScryArea` 重新取得目标再选第二张。

“看顶 1 张，选择放到卡组顶/卡组底/休息室”：

```text
PeekTop Deck
MultipleChoiceQuestion 选择放置位置。|卡组顶|卡组底|休息室
If Answer 0
{
    EndPeek
}
If Answer 1
{
    MoveCardToBottom Deck
}
If Answer 2
{
    MoveCard WaitingRoom
}
```

- 查看对手卡组顶 1 张并二选一（上方/休息室）：`TargetTop OpponentDeck; Peek OpponentDeck 1; MultipleChoiceQuestion ...; If Answer 0 { EndPeek } Else { MoveCard OpponentWaitingRoom }`。
- 注意这种三选一不是两路的 `*Scry` / `*ScryToBottom`。

### 12.59 特定图标高潮的入场 / 触发

“你的触发标记为 <书> 的高潮放置到高潮区时”：

```text
Auto: OnClimaxPlay
{
    TargetOther
    IfOther HasTrigger Book
    {
        ...
    }
}
```

- `OnClimaxPlay` 时 `IfOther` 指刚放置的高潮卡；可用 `HasTrigger Book/Gate/Choice/Door/...` 过滤图标。
- “你的触发标记为 <门> 的高潮触发时”：`Auto: OnTriggerCheck { IfOther HasTrigger Door { ... } }` 或 `Auto: OnTriggerCheckClimax { IfOther HasTrigger Door { ... } }`。
- 卡文“此卡从手牌放置到高潮区时”用 `Auto: OnPlay`（高潮卡块内）。
- 如果 JSON 高潮卡**没有**永续 `战斗力+1000，灵魂值+1`，不要套 `*BookClimax` 等宏；写 `Color X` + `Trigger Book` + 显式 `Auto: OnPlay`/`Cont`。触发说明 `（<抽取>: 此卡触发时，可以抽1张）` 只需 `Trigger Book` 即可，不要重复写触发效果（除非卡表显式展开）。

### 12.60 休息室全回卡组 / 库存重置 / 对手卡组顶

```text
Refresh
```

- `Refresh` = 把自己的休息室全部返回卡组并洗切；`OpponentRefresh` 为对手版。
- `StockSwap` = 对手库存全部送休息室，再从对手卡组顶补相同张数（不需要自己写循环）。
- “查看对手卡组顶 1 张，放回卡组顶或送休息室”用 `Peek OpponentDeck 1` + `EndPeek` / `MoveCard OpponentWaitingRoom`，不要用 `PeekTop OpponentDeck` 猜参数。
- “将对手卡放回卡组/对手休息室”时，`MoveCard OpponentDeck` / `MoveCard OpponentWaitingRoom` 的 `Opponent` 指目标所属区域。

### 12.61 不同卡名标记数量 / 标记名称相关 X

```text
TargetLocation Marker
If Compare TargetsWithDifferentNames 2 OrMore
{
    ...
}
```

或设 X：`TargetLocation Marker; SetXValue TargetsWithDifferentNames;`；需要 +1 时 `AddToXValue 1`。
也可用循环检查指定卡名的标记数量（`TargetLocation Marker; NarrowTargets NameEquals ...; If HasTarget { AddToXValue 1 }`），按参考卡表演进选择可读性更好的写法。

### 12.62 抽至多 N 张并弃相同张数

```text
SetXValue 0
Repeat N
{
    Question 是否抽1张卡?
    If Yes
    {
        DrawCard
        AddToXValue 1
    }
}
Discard X Any
```

- 若后续要按抽到的张数弃牌，用 X 累计实际抽到的张数；也可用 `MultipleChoiceQuestion |0|1|2` 分支展开（官方卡表见过）。
- “抽至多 N 张、弃相同张数”不要写死 `Discard N Any`。

### 12.63 把刚送休息室的卡按喜欢的顺序放回卡组底

```text
Mill N
SaveTargets
If Compare CardsInDeck 2 OrMore
{
    TargetTop WaitingRoom N
    IfTarget InSavedTargets
    {
        MoveCardToBottom Deck
        Reorder
    }
}
AddSavedToCurrentTargets
...
```

- `Mill` / `MillUpTo` 送掉的卡会成为目标，但 `MoveCardToBottom` 后若要继续引用它们，先 `AddSavedToCurrentTargets` 恢复目标。
- 卡文有「以喜欢的顺序」就**必须**写 `Reorder`；只写 `MoveCardToBottom` 会失去顺序选择。
- `TargetTop WaitingRoom N` + `IfTarget InSavedTargets` 用来确保取到的就是刚送走的那几张，避免与休息室原有卡混淆。
- 目标可能不足 2 张时，`Reorder` 前用 `If Compare TargetCount 2 OrMore` 保护。

从休息室按卡名选卡放卡组底的同类写法（没有 Mill 步骤）：

```text
SearchLocationForTargets WaitingRoom 0 2 NameEquals <卡名>
MoveCardToBottom Deck
If Compare TargetCount 2 OrMore
{
    Reorder
}
```

- 卡文「按喜欢的顺序放置到卡组底」无论卡来自刚 Mill 的卡组顶还是从休息室选出的卡，都必须有 `Reorder`；`MoveCardToBottom` 只移动、不提供排序窗口。
- 参考卡表存在省略 `Reorder` 的块（如 AGS/W108-042、CS/S114-013），属已知遗漏，不要照抄；对照时以卡文为准补齐。
- 卡文未写“公开”时不需要 `RevealTargets`；自己休息室本来就是公开信息，补了也无规则差异。

### 12.64 “选择1张”与“选择至多1张”

- 卡文「选择1张」= 有合法卡时必须选 1 张：`SearchLocationForTargets <区域> 1 1 <条件>`，或用强制的 `ChooseCharacterFromTargets`。
- 卡文「选择至多1张」= 可以选 0 张：min 写 0（`... 0 1 ...`），需要玩家选择时用 `ChooseCharacterFromTargets_Optional`。
- 不要把「至多1张」写成 `1 1`（会强制），也不要把「1张」写成 `0 1`（会允许放弃）。
- 选牌后若还有动作，加 `If HasTarget` 保护。

### 12.65 双重触发 + “执行 2 次的话”追加效果（TriggerCheck）

卡文只有“执行 2 次触发判定”时用 `GainSpecialEffect DoubleTrigger`。若还带“执行 2 次的话，……”，应写成“第一次触发检查 → 再 `TriggerCheck` 一次 → 第二次触发检查结算追加效果”：

```text
Auto: OnAttack
{
    GainEffect
    {
        Auto: OnThisTriggerCheck
        {
            GainEffect
            {
                Auto: OnThisTriggerCheck
                {
                    TargetTop Stock 1
                    MoveCard WaitingRoom
                }
                TimesPerTurn 1
                Quick
            }
            TriggerCheck
        }
        TimesPerTurn 1
        Quick
    }
}
Text 【自】这张卡攻击时，那次攻击中，你在触发步骤执行2次触发判定。执行2次的话，你将自己库存区顶1张卡放置到休息室。
```

- 不要写成 `DoubleTrigger + GainEffect { Auto: OnThisTriggerCheck { ... } TimesPerTurn 1 }`：`TimesPerTurn 1` 是**每回合**一次，会变成“当回合第一次攻击才结算”，且不在“第二次判定后”结算。
- 追加效果可能每回合触发一次时保留内层 `TimesPerTurn 1`。

### 12.66 给其他卡赋予触发图标（AddToOtherCardsTriggerIcon）

卡文“你的高潮区有 [icon:X] 的高潮的话，你其他全部区域的「Y」获得 [icon:X] 触发标记”：

```text
Cont: GiveSelf
{
    TargetLocation Climax
    IfTarget HasTrigger Choice
    {
        AddToOtherCardsTriggerIcon Choice NameEquals 夢みたいな生活 デンジ
    }
}
Text 【永】你的高潮区有触发标记是[icon:choice]的高潮卡的话，你其他全部区域的「夢みたいな生活 デンジ」的触发标记给予[icon:choice]。
```

- 卡头的 `ConditionalTrigger` 只用于**此卡自己在所有区域**获得图标；不要把它塞进 `GainEffect` 来给别的卡赋图标（引擎不识别）。

### 12.67 扩展某触发图标的可选范围（SelectableWithTriggerIcon）

卡文“你 [salvage] 的效果可以选择自己休息室的「X」”：

```text
Cont: GiveWaitingRoom
{
    If NameEquals ファースト間接キス
    {
        SelectableWithTriggerIcon Door
    }
}
Text 【永】你[icon:salvage]的效果可以选择自己休息室的「ファースト間接キス」。
```

- `salvage` 对应 `Door`。这类能力容易被误判为“无法实现”而只留 Text。

### 12.68 伤害从卡组底处理（DamageFromTheBottom）

```text
Cont: GiveSelf
{
    GainSpecialEffect DamageFromTheBottom
}
Text 【永】这张卡造成的伤害从卡组底进行伤害处理。
```

- 官方标志名是 `DamageFromTheBottom`；不要自拟 `DamageFromDeckBottom`，也不要只写 Text 不写代码。

### 12.69 融合 / 旧卡作为指示物（Fusion）

卡文“从手牌选择1张「X」放置到此卡的位置。之后，此卡正面朝上放置到那个角色的下方作为指示物”：

```text
Act: 1 Discard 1 NameEquals [指定费用卡]
{
    SearchLocationForTargets Hand 0 1 NameContains X
    If HasTarget
    {
        Fusion
    }
}
Text ...
```

- `Fusion` 一次完成“新卡放到此卡位置 + 此卡表侧作为其指示物”，优于 `Change + MarkerSelfUnderOther`（`Change` 后源卡已离场，锚定容易失败）。
- 若参考卡表写成 `Change` 后再用条件挑人放标记，需确认锚点是不是刚放下的那张卡。
- **替换源是此卡自身下方的指示物时，不要用 `Fusion`**（如“变身：从此卡的指示物或自己的休息室中选择1张「X」横置放置到此卡的位置”）。`Fusion` 默认替换源是一张正常卡牌；对当前处于标记状态的替换源，官方手写表（SPY/S106-079）改走 §12.73 的 Exchange 流程，先把该指示物 `MoveCard ScryArea` 解除标记从属，再交换。

“合体 [己方舞台1个「X」正面朝上放到此卡下作指示物] … 从卡组找「Y」放到此卡原位置，此卡与全部指示物放到「Y」下方，到下一个对手回合结束该角色+1500，卡组洗切”的完整写法：

```text
Act: MarkerOtherUnderThis_FaceUp 1 NameEquals X
{
    SearchLocationForTargets Deck 0 1 NameEquals Y
    If HasTarget
    {
        Fusion
        UntilEndOfOpponentsTurn
        GainPower 1500
    }
    ShuffleLocation Deck
}
```

- 费用标记必须表侧：用 `MarkerOtherUnderThis_FaceUp`，或在裸 `MarkerOtherUnderThis 1 NameEquals X` 后于块首补 `TargetLocation Marker` + `FlipFaceUp`。裸命令不保证表侧，漏写会让费用标记与 `Fusion` 后新卡下方的指示物保持里侧，违背“正面朝上放到那个…下方”。AGS/W108-042 的参考块即漏写此步，不要照抄。
- `Fusion` 的替换卡可以来自卡组：`SearchLocationForTargets Deck` 选出的卡作为当前目标即可；`SearchLocationForTargets` 不洗切，洗切要单独写 `ShuffleLocation Deck`。
- `ShuffleLocation Deck` 放在 `If HasTarget` 外，保证没找到卡时也洗切。
- `UntilEndOfOpponentsTurn` 紧接在 `Fusion` 之后、“`GainPower 1500`”之前；两者之间不要再插入目标指令。
- “按喜欢的顺序”若涉及把多张卡放到某张卡下方，由引擎的标记放置顺序处理，不套 `Reorder`；涉及卡组底的排序仍按 §12.63 写 `Reorder`。

### 12.70 “以下 N 个效果各执行 1 次”（ScheduleEffect + TriggerCustomEvent）

```text
Effect:
{
    PayCost Discard 1 Any
    {
        ScheduleEffect OnCustomEvent Toast
        {
            Effect:
            {
                ...
            }
        }
        ScheduleEffect OnCustomEvent Toast
        {
            Effect:
            {
                ...
            }
        }
        ScheduleEffect OnCustomEvent Toast
        {
            Effect:
            {
                ...
            }
        }
        TriggerCustomEvent Toast
    }
}
Text 你可以选择自己的1张手牌放置到休息室。这样做的话，以下3个效果各执行1次。
```

- 官方卡表用调度事件把“各执行1次”的多个效果独立结算；顺序展开写法语义接近，但复杂目标链建议沿用调度写法。

### 12.71 高潮区 ↔ 卡组/休息室互换（PushTargets / PopTargets / PlayClimax）

卡文“你从宣言的区域选择至多1张「A」或「B」，选择自己高潮区的1张「A」或「B」，各自的卡名不同的话互换”：

```text
If Climax いつか至る場所 ||| Climax ありのままでいること
{
    PayCost FlipSelfFaceDown
    {
        MultipleChoiceQuestion 宣言卡组或休息室。|卡组|休息室
        If Answer 0
        {
            SearchLocationForTargets Deck 0 1 IsClimax && NameEquals いつか至る場所|ありのままでいること
            PushTargets
            If LocationContains Climax 1 Not SameNameAsTarget
            {
                TargetLocation Climax
                MoveCard Deck
                PopTargets
                PlayClimax
            }
            ShuffleLocation Deck
        }
        If Answer 1
        {
            SearchLocationForTargets WaitingRoom 0 1 IsClimax && NameEquals いつか至る場所|ありのままでいること
            PushTargets
            If LocationContains Climax 1 Not SameNameAsTarget
            {
                TargetLocation Climax
                MoveCard WaitingRoom
                PopTargets
                PlayClimax
            }
        }
    }
}
```

- `PlayClimax` 是效果把卡放入高潮区的**唯一**方式；`Exchange` 不能把卡换进高潮区。
- `PushTargets`/`PopTargets` 保存/恢复宣言区域选出的卡；互换完成后再 `PlayClimax`。
- 卡文要求高潮区的卡也限定为 A/B 时，可在 `TargetLocation Climax` 后用 `NarrowTargets NameEquals A|B && Not SameNameAsTarget` 再 `MoveCard`（官方参考可能省略此过滤，需核对卡文）。
- “宣言卡组的话，卡组洗切”应放在洗切分支的末尾、`If` 外，保证没找到卡时也洗切。
- CX联动前置：即使卡文没有写“高潮区有”，只要能力要选择/互换指定高潮，就应加 `If Climax A|B`；`Combo` 头只是展示元数据，不能替代该条件。

### 12.72 自我递归的能力赋予（“选择其他1个角色，那个回合中，给予这个能力”）

卡文：『【自】这个能力1回合最多发动1次。此卡给对手造成的伤害被取消时，给对手造成相同的伤害，选择自己其他1个角色，那个回合中，给予这个能力。』（BD/W125-030）

DSL 没有“复制当前效果”的命令，只能把被赋予的能力**有限层嵌套**展开：

```text
PayCost 1 Discard 1 Any
{
    GainEffect
    {
        Auto: OnDamageCancel
        {
            SetXValue LastDamageGiven
            Burn X
            TargetLocation Stage
            NarrowTargets Other
            AIChoice Attacker
            ChooseCharacterFromTargets 选择自己其他1个角色，那个回合中，给予这个能力
            GainEffect
            {
                Auto: OnDamageCancel
                {
                    ...同上，再嵌套一层 GainEffect...
                }
                TimesPerTurn 1
                Text 『【自】...』
            }
        }
        TimesPerTurn 1
        Text 『【自】...』
    }
}
```

- **层数**：第 1 层在发动能力的此卡上；之后每层传给“其他1个角色”。舞台满员 5 人时需要 4 次传递（此卡→A→B→C→D），即**至少 5 层**；官方 W125-030 写了 5 次传递、**共 6 层**（第 6 层只会传回已有角色）。按官方写 6 层。
- **最深层只留效果**：第 6 层只有 `SetXValue LastDamageGiven` + `Burn X`，**不再**写 `TargetLocation`/`NarrowTargets`/`ChooseCharacterFromTargets`——选择后面没有任何动作时玩家会被要求选角色却什么都不发生（validator 会报 `Choose...FromTargets is the last statement`）。注意第 5 层的 `Choose` 后面紧跟第 6 层 `GainEffect`，是有意义的。
- `NarrowTargets Other` 的“其他”是相对**持有该能力的那张卡**，所以第 5 次传递能传回此卡；那是新实例（`TimesPerTurn` 重新计数），严格说与卡面的无限递归仍有差距，属于 DSL 限制，转写时在报告里说明。
- `GainEffect` 默认到回合结束，正好对应“那个回合中”；`TimesPerTurn 1` 写在每个 `GainEffect` 块内、`Auto` 块之后。
- `AIChoice` 只是给 AI 的选择提示，可省略。
- 用脚本按层数生成再校验括号，避免手写缩进/闭合出错。

### 12.73 变身替换源取自“此卡下方的指示物 / 休息室”（ScryArea + Exchange）

卡文：“【自】变身 你的再演步骤开始时，此卡是【横置】状态的话，你可以从此卡的指示物或自己的休息室中选择1张「X」，【横置】放置到此卡的位置。这样做的话，此卡正面朝上放置到那个角色的下方作为指示物。”（官方手写表 SPY/S106-079，X =「医療事務員 フィオナ」）

```text
Auto: StartMyEncoreStep
{
    If CardPosition Rest
    {
        Question Change this card with a "X"?
        If Yes
        {
            TargetSelf
            IfTarget HasMarker
            {
                MultipleChoiceQuestion 从此卡的指示物或自己的休息室中选择1张「X」。|指示物|休息室
                If Answer 0
                {
                    TargetLocation Marker
                    ChooseCardsFromTargets 0 1 NameEquals X
                    MoveCard ScryArea
                    SaveTargets
                    AddSelfToTargets
                    Exchange
                    TargetSelf
                    MarkerTargetsUnderSavedTarget_FaceUp
                    LoadTargets
                    Rest
                }
                If Answer 1
                {
                    SearchLocationForTargets WaitingRoom 0 1 NameEquals X
                    SaveTargets
                    AddSelfToTargets
                    Exchange
                    TargetSelf
                    MarkerTargetsUnderSavedTarget_FaceUp
                    LoadTargets
                    Rest
                }
            }
            Else
            {
                SearchLocationForTargets WaitingRoom 0 1 NameEquals X
                SaveTargets
                AddSelfToTargets
                Exchange
                TargetSelf
                MarkerTargetsUnderSavedTarget_FaceUp
                LoadTargets
                Rest
            }
        }
    }
}
Text 【自】变身 你的再演步骤开始时，此卡是【横置】状态的话，你可以从此卡的指示物或自己的休息室中选择1张「X」，【横置】放置到此卡的位置。这样做的话，此卡正面朝上放置到那个角色的下方作为指示物。
```

- **不要用 `Fusion`**：替换源可能是本卡下方的指示物（处于标记状态）。`MoveCard ScryArea` 先把它移出标记区、解除标记从属，之后才能像正常卡牌一样换位。
- 锚定链：`SaveTargets` 保存新卡 → `AddSelfToTargets` 把此卡加入目标 → `Exchange` 让新卡占据此卡原位、此卡暂入 ScryArea → `TargetSelf` → `MarkerTargetsUnderSavedTarget_FaceUp` 把此卡表侧压到新卡下 → `LoadTargets` 重新选中新卡 → `Rest` 横置。
- **存在性判断**：先 `TargetSelf; IfTarget HasMarker`；没有指示物时只给休息室分支，避免弹出选不到任何东西的“指示物”选项。
- **可选性用 `Question`，不用 `Question_Obvious`**：后者对 AI 恒为“是”，玩家未开启“询问可选效果”时也自动“是”，会把卡文的「你可以」默认成发动。
- `Rest` 前必须先 `LoadTargets`（或显式重新取目标），不要依赖 Exchange 后残留的当前目标。
- 参考表用 `0 1`（发动后允许选 0 张放弃）；卡文“选择1张”按字面也可写 `1 1`，与参考卡表保持一致即可。
- 替换源是手牌/卡组等**普通卡**时仍优先 `Fusion`（§12.69），本流程只用于“来源是此卡自身指示物”的情况。

---

## 13. 完整示例

### 13.1 简单自动 + 看顶（MDE/SE45-01）

```text
Auto: StartClimaxPhase
{
    Peek Deck 1
    EndPeek
}
Text 【自】你的高潮阶段开始时，你可以看自己卡组顶1张卡。（看的卡放回原处）
```

- `Peek Deck 1`：看顶 1 张，移到 ScryArea。
- `EndPeek`：把 ScryArea 的卡按原顺序放回卡组顶。
- 这是“看顶但不改变”的标准写法。

### 13.2 登场费用 + 公开顶 + X + 休息室回收（MDE/SE45-02）

```text
Auto: OnPlay
{
    PayCost Discard 1 Any
    {
        TargetTop Deck 1
        Reveal
        SetXValue TargetCardsLevel
        SearchLocationForTargets WaitingRoom 1 1 Compare ThatCardsLevel X OrLess && IsCharacter
        RevealTargets
        MoveCard Hand
    }
}
Text 【自】[1张手牌放置到休息室] 这张卡从手牌放置到舞台时，你可以支付费用。支付了的话，你公开自己卡组顶1张卡，从自己的休息室选择1张等级X以下的角色卡返回手牌。X是公开的卡的等级。（高潮卡视为0级。公开的卡放回原处）
```

- `TargetTop Deck 1` + `Reveal`：公开顶 1，`Reveal` 会自动放回。
- `SetXValue TargetCardsLevel`：X = 公开卡的等级。
- `SearchLocationForTargets` 只选目标，不展示、不洗切。
- `RevealTargets` + `MoveCard Hand`：展示并加入手牌。

### 13.3 永续 + 费用 + 卡组检索（MDE/SE45-04）

```text
*PowerOnMyTurn(1000)
Auto: OnPlay
{
    PayCost 1 SendFromWaitingRoomToBottom 1 Clock HasTrait 音楽|パイロット
    {
        SearchDeck IsCharacter && Compare ThatCardsLevel 1 OrLess
    }
}
```

- `*PowerOnMyTurn(1000)` 展开为 `Cont: GiveSelf { If MyTurn { GainPower 1000 } }`。
- 费用：1 库存 + 从休息室选 1 张《音楽》或《パイロット》放到时钟底。
- `SearchDeck` 自动完成检索、展示、加入手牌、洗切。

### 13.4 手牌等级减免 + CX 联动（MDE/SE45-13）

```text
Cont: InHand
{
    If Compare CardsInDeck 5 OrLess || Compare ClimaxInWaitingRoom 2 OrLess
    {
        LoseLevel 1
    }
}
*PowerOnMyTurn(6000)
Auto: StartEncorePhase
{
    If Climax いけないボーダーライン || LocationContains Climax 1 HasTrait Link && LocationContains WaitingRoom 1 NameEquals いけないボーダーライン && LocationContains Memory 2 NameEquals 翔べ女神
    {
        If FacingIsEmptyOrReversed &&& StageContains 1 Other && HasTrait 音楽|パイロット
        {
            PayCost SendClimax WaitingRoom
            {
                SearchLocationForTargets WaitingRoom 0 2 HasTrait 音楽|パイロット
                RevealTargets
                MoveCard Hand
            }
        }
    }
}
```

- `Cont: InHand` 在手牌中修改等级。
- `Auto: StartEncorePhase` 在你的再演步骤开始时触发。
- `If Climax ... || ...` 是 Link 潮的特殊判断。
- `SendClimax WaitingRoom` 把高潮区 1 张高潮送休息室作为费用。
- `SearchLocationForTargets WaitingRoom 0 2` 选至多 2 张，回收。

### 13.5 助太刀 + 使用后效果（THP/S130-022）

```text
Auto: OnUseThisCardsBackup
{
    If StageContains 1 HasTrait 幻想郷
    {
        Question 你想推自己的牌选yes，想推对面的牌选no？
        If Yes
        {
            Mill 3
        }
        Else
        {
            MillOpponent 3
        }
    }
}
Act_Backup: 1
{
    TargetMyCharacterInBattle
    GainPower 2000
}
ActivationRequirement Compare MyLevel 1 OrMore
```

- `Act_Backup: 1` 的费用是 1 库存；不要写“弃自身”，引擎自动处理。
- `TargetMyCharacterInBattle` 选自己战斗中的角色。
- `ActivationRequirement Compare MyLevel 1 OrMore` 是助太刀的等级限制。
- `Auto: OnUseThisCardsBackup` 在使用助太刀时触发。

### 13.6 反击事件 + 全体弃手 + 重复抽（THP/S130-055）

```text
Event: THP/S130-055
Name 空白のカード
Color G
Level 1
Cost 1
Counter
Cont: InHand
{
    GainSpecialEffect IgnoreColorRequirement
}
Requirement StageContains 3 HasTrait 幻想郷
Text 你《幻想郷》的角色在2个以下的话，这张卡不能从手牌中使用。这张卡可以在不满足颜色条件的情况下从手牌中使用。
Effect:
{
    PayCost Rest 1 CardPosition Stand
    {
        SetXValue CardsInHand
        TargetLocation Hand
        MoveCard WaitingRoom
        AddToXValue 1
        Repeat X
        {
            DrawCard
        }
        TargetLocation Stage
        ChooseCharacterFromTargets
        UntilEndOfOpponentsTurn
        GainEffect
        {
            Cont: GiveSelf
            {
                IncreaseMaxHandSize 1
            }
            Text 【永】你的手牌数量上限+1。
        }
    }
}
Text [选择自己1个竖置的角色横置] 你可以支付费用。这么做的话，将你的手牌全部放到休息室，抽X张牌。X是你通过这个效果放置到休息室的卡牌的张数+1。你选自己的1张角色，直到本回合的下一个回合结束为止，给与以下的能力。『【永】你的手牌数量上限+1。』
```

- `Counter` 允许在反击步骤使用。
- `Requirement` 是打出条件（不满足不能使用）。
- `PayCost Rest 1 CardPosition Stand`：横置 1 个竖置角色。
- `SetXValue CardsInHand` 在弃手牌前记录数量。
- `Repeat X { DrawCard }` 重复抽 X 次。
- `GainEffect` 给角色附加永续能力，`Text` 要放在 `GainEffect` 块内。

### 13.7 事件进回忆 + 回忆区自动（THP/S130-108）

```text
Event: THP/S130-108
...
Effect:
{
    SearchLocationForTargets WaitingRoom 0 1 IsCharacter && HasTrait 幻想郷
    Reveal
    MoveCard Hand
    TargetSelf
    MoveCard Memory
}
Text 你从自己休息室的选择1张《幻想郷》角色卡，加入手牌，这张卡思出。
Auto: StartClimaxPhase
{
    PayCost SendFromHand 1 ScryArea IsClimax
    {
        TargetLocation Stage
        AIChoice GainPower 1000
        ChooseCharacterFromTargets 选一个角色战斗力+1000
        GainPower 1000
        TargetLocation ScryArea
        MoveCard Hand
    }
}
InMemory
```

- `MoveCard Memory` 把事件卡本身思出。
- `InMemory` 标记上面的自动能力在回忆区也能触发。
- `SendFromHand 1 ScryArea IsClimax` 是“公开手牌 1 张高潮”的费用。
- 费用支付后，把 ScryArea 的卡返回手牌。

### 13.8 重复行动 + 宣言数字 + 两次伤害（THP/S130-003）

```text
Auto: OnPlay
{
    Repeat 2
    {
        PayCost Discard 1 HasTrait 幻想郷
        {
            DrawCard
        }
    }
}
Auto: OnAttack
{
    If Climax 「ブレイジングスター」 &&& StageContains 2 Other && HasTrait 幻想郷
    {
        PayCost 2 Discard 2 Any &&& Send 1 WaitingRoom Other && HasTrait 幻想郷
        {
            ChooseNumber 1 28
            SetXValue Answer
            Burn X
            Burn X
        }
    }
}
```

- `Repeat 2` 把“可选弃 1 抽 1”执行两次。
- `PayCost 2 Discard 2 Any &&& Send 1 ...`：2 库存 + 弃 2 + 送 1 个其他《幻想郷》角色；`&&&` 分隔两个费用段。
- `ChooseNumber 1 28` 写入 `Answer`；`SetXValue Answer` 把它变成 X。
- `Burn X` 两次 = 造成 X 点伤害两次。

---

## 14. 生成后校验清单

- [ ] 卡牌块以 `Character:` / `Event:` / `Climax:` 开头，以 `EndCard` 结尾。
- [ ] `Name` 不含 `_` 或 `|`。
- [ ] `Color` 是单字母 R/Y/B/G。
- [ ] 角色有 `Level`、`Cost`、`Power`；事件有 `Level`、`Cost`；高潮有 `Trigger` 或高潮宏。
- [ ] 每个 `Auto:` 的时机名合法；多个时机用 `|` 且无空格。
- [ ] 每个 `Act:` 的费用合法；库存费用在最前。
- [ ] 以条件/卡名结尾的费用后有 `&&&`（除非最后或 `Any`）。
- [ ] `PayCost` 块后如果需要“不支付”分支，已加 `Else`。
- [ ] 每个 `If` 都有 `{}`；`Else` 只配对一个 `If`。
- [ ] `Target...` 在 `MoveCard`/`GainPower` 等动作之前。
- [ ] `Choose...` 之前有目标；`ChooseCharacterFromTargets` 没有目标时不会崩溃，但效果为空。
- [ ] `If HasTarget` 保护可选目标效果。
- [ ] `SetXValue` 在 `X` 使用之前。
- [ ] `Repeat` / `PerClimax` / `ForEachTarget` 的块闭合。
- [ ] `GainEffect` 内的 `Text` 在块内、效果定义之后。
- [ ] `Text` 放在对应效果之后；`EffectText` 用于不显示在预览的文本；自带 `Text` 的宏后不要重复添加同内容 `Text`（除非参考卡表要求/宏只有代码）。
- [ ] 宏参数数量正确；卡名中的逗号写成 `\,`；特征列表用 `|`。
- [ ] 没有使用已弃用的 `ChooseCharacter` / `ChooseCharacters` / `ChooseCard` / `IfThatCard`（新写代码；官方宏体内旧写法不算）。
- [ ] 卡块 ID 使用 JSON 顶层键/基础卡号，没有误用 `all_cards[0]` 的 `S/R/SP` 异画 ID。
- [ ] 图标高潮宏使用前确认 JSON 有 `【永】...战斗力+1000，灵魂值+1`；否则写 `Color` + `Trigger <Icon>` + 显式效果。
- [ ] “触发标记为 X 的高潮入场/触发”使用 `OnClimaxPlay`/`OnTriggerCheck` + `IfOther HasTrigger <Icon>`。
- [ ] CX联动能力若从高潮区选择/互换指定高潮，已加 `If Climax A\|B`（即使卡文没写“高潮区有”）；`Combo` 头没有替代该条件。
- [ ] 高潮区互换没有用 `Exchange`；使用 `MoveCard` 把原高潮移出 + `PopTargets`/`PlayClimax` 放入新高潮（12.71）。
- [ ] 每个 `Peek` 都把剩余 ScryArea 卡处理掉（`EndPeek`/`PutTheRestIntoTheWaitingRoom`/`MoveCards`/`MoveCardToBottom`），没有只 `MoveCard Hand` 就结束。
- [ ] “此卡的战斗中，对手不能使用事件/助太刀”使用 `NoEventsOnAttack`/`NoBackupOnAttack`（不是己方的 `CannotUse*`）。
- [ ] “造成相同的伤害”带“你可以”才用 `*OptionalBurn(LastDamageGiven)`；否则 `SetXValue LastDamageGiven` + `Burn X`。
- [ ] 自我递归的“给予这个能力”写了 6 层 `GainEffect`，最深层没有残留的 `ChooseCharacterFromTargets`（12.72）。
- [ ] `If Climax <卡名>` 后面接其他条件用 `&&&` 或 `&&` 都可（`&&&` 为主流写法），同一文件保持一致。
- [ ] OR 费用有前一行的 `CostOptions`；`SendClimax` 未附加 `NameEquals`；`Discard X Any` 的 X 已赋值。
- [ ] 搭乘使用 `MarkerSelfUnderOther NameEquals ...`；按图标集中使用 `TargetBrainstormed` + `NarrowTargets HasTrigger ...`；多次 Scry 选择间有 `TargetLocation ScryArea`。
- [ ] 参考卡表与 JSON 的 OCR 卡名/特征差异已报告并保留 JSON 正确名；JSON 缺失的 T/P 卡未臆造。
- [ ] `InMemory` / `Alarm` / `InWaitingRoom` / `InLevel` / `InHand` 放在对应效果之后。
- [ ] `InMemory` 没有和 `Cont:` 混用；“回忆区有此卡→给其他卡能力”用了 `Cont: Memory` + `MyCard` / `IfOwner`，不是 `InMemory + Cont: GiveSelf`。
- [ ] 经验卡（等级区有这张卡）使用 `Cont: LevelGiveAllYourCards` + `InLevel`，没有编造 `Experience <卡名>` 条件。
- [ ] 绊使用 `With BOND` / `Bond <名>`，没有写成 `HasTrait 絆`。
- [ ] 跨效果记住选择使用 `RememberTargets` + `TargetRemembered` / `RememberedByThisCard`，没有用不持久的 `SaveTargets`。
- [ ] 0 费手牌使用使用 `HandAction ... { TargetSelf; PlaceOnStage ... }` + `ActivationRequirement`。
- [ ] 自定义触发（`Recovery`/`Focus`）在文件顶部有 `CustomTriggerIcon` / `CustomTriggerEffect`，高潮卡写 `Trigger <名称>`，没有误写成 `*DoorClimax`。
- [ ] 战斗对手倒置用 `OnReverseOpponent` / `OnOpponentReverse`，自身倒置才用 `OnReversed`。
- [ ] 标记放置使用 `TargetSelf + SaveTargets + MarkerTargetsUnderSavedTarget_FaceUp`（或官方参考卡表中的直接 `Marker_FaceUp` 用法）。
- [ ] 位置使用 `CenterStage` / `Backstage` / `LeftCenterStage` / `MiddleCenterStage` / `RightCenterStage` / `LeftBackStage` / `RightBackStage` 及 `Opponent*` 版本，没有臆造 `FrontRow`/`BackRow`。
- [ ] 使用 `PlaceOnStage`/`Marker`/`Remember`/`Cont: Memory`/`GainEffectUntil`/`ApplyEffectToPlayerUntil` 等复杂机制时已核对官方参考卡表。
- [ ] `Quick` / `Slow` / `Instant`、`TimesPerTurn` / `UsesPerTurn` 放在对应效果之后。
- [ ] `UntilEndOfOpponentsTurn` 放在它要修改的动作之前，且**紧邻**该动作（中间不要插 `TargetSelf`/`TargetLocation`/`Choose...`）。
- [ ] 移动**对手的卡**时，目的地带 `Opponent*`（`OpponentMemory`/`OpponentWaitingRoom`/`OpponentDeck`/`OpponentStock`/`OpponentClock`），没有误写成 `Memory`/`WaitingRoom`/`Deck`。
- [ ] “执行2次触发判定。执行2次的话，……”用 12.65 的 `TriggerCheck` 嵌套结构，没有用 `DoubleTrigger + TimesPerTurn` 近似。
- [ ] 卡文的“记忆”按要求 9.1 区分：只有“思出区有此卡”才加 `InMemory`；“思出区有某卡/有卡”是条件。
- [ ] 给其他卡赋予触发图标用 `AddToOtherCardsTriggerIcon`；卡头 `ConditionalTrigger` 只用于此卡自己。
- [ ] “门潮效果可以选择「X」”用 `Cont: GiveWaitingRoom { If NameEquals X { SelectableWithTriggerIcon Door } }`。
- [ ] “伤害从卡组底处理”用 `GainSpecialEffect DamageFromTheBottom`。
- [ ] “放置到此卡的位置，之后此卡作为指示物”且替换源是普通卡（手牌/卡组/休息室）时用 `Fusion`；替换源是**此卡下方的指示物**（变身取自身标记）时不要用 `Fusion`，改用 §12.73 的 `MoveCard ScryArea → SaveTargets → AddSelfToTargets → Exchange → TargetSelf → MarkerTargetsUnderSavedTarget_FaceUp → LoadTargets → Rest`；自己成为标记的通用写法仍是 `SaveTargets → TargetSelf → MarkerTargetsUnderSavedTarget_FaceUp`。
- [ ] 变身/替换的来源可能为空（指示物、休息室）时，先用 `TargetSelf; IfTarget HasMarker`（或 `LocationContains`）判断存在性，再决定是否给二选一，避免弹出无效选项。
- [ ] 可选变身/替换用 `Question`（真实询问）而非 `Question_Obvious`；替换落位后先 `LoadTargets` 再 `Rest`（或 `Stand`），不依赖残留的当前目标。
- [ ] `MoveToOpenPositionWithOpponent` 不带参数；`Backup N` 的库存费用取卡头 `Cost`（`Cost 0` 的卡助太刀不付库存），特殊费用用 `Act_Backup: N`。
- [ ] 句首条件（「你的回合中」「这张卡在前列」等）按句号核对过，后续逗号子句没有被错误拍平到条件外。
- [ ] 套用的宏其主体与自带 `Text` 都与卡文一致，不是只凭宏名匹配（例如 `*RunInFrontOfCharacter` 只适合「空位且正对位有对手」的卡文）。
- [ ] 卡文「看」用 `Peek`；「公开／展示」才用 `RevealUpTo`；选牌前有 `If HasTarget`。
- [ ] 「选择至多1张」用 `0 1`；「选择1张」用 `1 1` 或强制 `ChooseCharacterFromTargets`。
- [ ] `Reorder` 前确认目标 ≥2 张；`Exchange` 前确认正好 2 张且搜索后有 `If HasTarget`；文本未写时不加 `Quick`。
- [ ] 「按喜欢的顺序放回卡组底」用了 `SaveTargets → TargetTop WaitingRoom N → MoveCardToBottom → Reorder → AddSavedToCurrentTargets`，不是只 `MoveCardToBottom`；从休息室选卡的同类写法为 `SearchLocationForTargets WaitingRoom 0 N ...; MoveCardToBottom Deck; Reorder`。
- [ ] 待机高潮效果放置的时机写成 `PlacedBy Standby`（不是 `PlacedBy StandbyClimax`）。
- [ ] 合体费用「正面朝上放到此卡下」用了 `MarkerOtherUnderThis_FaceUp`，或裸命令后补 `TargetLocation Marker; FlipFaceUp`；`Fusion` 之后的洗切写在 `If HasTarget` 外。
- [ ] 卡块 ID：顶层键确实出现在 `all_cards` 中；若只有 `...S/...SP`（如 125S/126S/127S），用实际存在的卡号。
- [ ] `EndCard` 后没有遗漏的 `}`。

---

## 15. 常见坑

1. **`|`、`||`、`&&&` 不是一回事。**
   - `HasTrait 音楽|パイロット` = 特征 A 或 B。
   - `If A || B` = 逻辑或。
   - `If A &&& B` = 高优先级与 / 费用分段。
2. **`IfTarget` ≠ `IfOther` ≠ `IfThatCard`。**
   - `IfTarget` 看目标列表第一张。
   - `IfOther` 看触发这个自动效果的卡。
   - `IfThatCard` 是旧写法，新代码用 `IfTarget`。
3. **`AllYourCharacters` 在没有角色时是 false。**
4. **`SearchLocationForTargets` 不展示、不洗切。**
   - 要展示并加入手牌，后面写 `RevealTargets` + `MoveCard Hand`。
   - 要洗切，写 `ShuffleLocation Deck`。
5. **`SearchDeck` 已经包含展示、加入手牌、洗切。**
6. **`Reveal` 会把卡放回原处；`RevealTargets` 不会。**
7. **`Peek` 把卡移到 ScryArea；`EndPeek` 放回卡组顶；`PutTheRestIntoTheWaitingRoom` 送休息室。**
8. **`MoveCard` 是单目标/当前目标；`MoveCards` 用于多目标。**
9. **`Change` 是“目标放到这张卡刚离开的位置”；`Exchange` 是交换两个目标。**
10. **`PlaceOnStage` 四个布尔参数**，顺序是 `[空格] [前列中央] [后列] [横置]`。
11. **`Act_Backup` 的数字是库存费用，不是力量；力量在 `GainPower` 里。**
12. **`Requirement` 在效果前；`ActivationRequirement` 在效果后。**
13. **`TimesPerTurn` 与 `UsesPerTurn` 不同**；新模式配合 `AskToUse`/`MarkUsed`/`PayCost`。
14. **`Quick`/`Slow`/`Instant` 影响结算顺序**；不确定时不要乱加。
15. **`Army` 是“同名卡不限张数”，不是战斗关键词。**
16. **`Combo` 可以写多行**，表示多个 CX 联动名。
17. **`Soul` 省略时按 1 处理**（样本观察）；等级 3 常见 `Soul 2`。
18. **`Text` 可能重复**；不要把它当代码。以代码为准。
19. **`Name` 不能含 `_` 或 `|`；宏参数里的卡名逗号要转义。**
20. **旧卡可能用 `IfThatCard`、`ChooseCharacter` 等弃用写法；新卡不要模仿。**
21. **`OnReversed` ≠ `OnReverseOpponent` / `OnOpponentReverse`。** 前者是自身倒置，后两者是这张卡的战斗对手倒置；写反会让效果语义完全相反。
22. **`recovery` 不是 Door。** 治潮必须用 `Trigger Recovery` 并在文件顶部定义 `CustomTriggerIcon Recovery` / `CustomTriggerEffect Recovery`；不要写成 `*DoorClimax`。
23. **`InMemory` 不是永续作用域。** 它是 Auto/Act 的后缀；永续给回忆区其他卡能力用 `Cont: Memory`（配合 `MyCard`/`IfOwner`），自身在回忆区用 `Cont: GiveSelfInMemory`/`GiveSelfEverywhere`。
24. **经验卡不是 `Experience <卡名>` 条件。** 等级区有这张卡 → 用 `Cont: LevelGiveAllYourCards` + `InLevel`；普通“经验 N”才用 `Compare Experience N`。
25. **绊不是特征。** 用 `With BOND` / `Bond <卡名>`，不要 `HasTrait 絆`。
26. **`SaveTargets` 不跨效果。** 跨效果记住选择用 `RememberTargets`、`TargetRemembered`、`RememberedByThisCard`；舞台位置用 `RememberSlot`/`PlaceOnRememberedSlot`。
27. **0 费打出不是 `GainEffect`。** 用 `HandAction Send 1 WaitingRoom NameEquals <卡名> { TargetSelf; PlaceOnStage ... }` + `ActivationRequirement`。
28. **`Cont: InHand` + `GainSpecialEffect IgnoreColorRequirement` 只解决颜色条件**，不处理“弃指定卡 0 费打出”。
29. **位置名没有 `FrontRow` / `BackRow`。** 用 `CenterStage` / `Backstage` 及细分位置（`LeftCenterStage`、`MiddleCenterStage`、`RightCenterStage`、`LeftBackStage`、`RightBackStage`、`Opponent*`）。
30. **`IsColor` 参数写全名**（`Red`/`Green`/`Blue`/`Yellow`）；`Compare` 的 `OrLess`/`OrLower`、`OrMore`/`OrHigher` 引擎都接受，保持参考卡表写法即可。
31. **数据源冲突时以官方参考卡表为准并报告。** 官方文件也可能有占位符/笔误；遇到可疑差异要交叉验证，不要静默覆盖。
32. **句首条件不是只修饰第一个子句。** 「你的回合中，A，B的话＋C」的 C 也受“你的回合中”限制；拆条件按句号核对（见 6.6）。
33. **宏不能只看名字。** 相近宏可能对应别的卡：`*RunInFrontOfCharacter` 是“空位且正对位有对手”，不是“正面有对手→任意空位”；宏自带 `Text` 还会覆盖卡文。
34. **`RevealUpTo` 是公开，不是“看”。** 卡文写「看」用 `Peek`；只有「公开/展示」才用 `RevealUpTo`。
35. **`Reorder` 至少要有 2 张目标。** 不足时先判断 `TargetCount` 或直接 `View`；否则可能报错或弹出空窗口。
36. **「1张」和「至多1张」不同。** 「至多」用 `0 1`，`1 1` 是强制选 1。
37. **`If Climax <卡名>` 后接条件，`&&&` 与 `&&` 都能解析。** `&&&` 是官方主流写法；不要把 `&&` 当成错误去“修复”，也不要因为 §12.37 的模板改成 `&&&` 就断言旧卡有错。
38. **“给予这个能力”是递归，层数按舞台人数算。** 满员舞台要 4 次传递（至少 5 层），官方 W125-030 写 6 层；按 6 层写，最深层不要再留 `ChooseCharacterFromTargets`（§12.72）。
39. **“相同的伤害”不一定可选。** 卡文没有“你可以”时用 `SetXValue LastDamageGiven` + `Burn X`，`*OptionalBurn` 会多出一个询问。
40. **变身取自身指示物不是 `Fusion`。** 替换源在本卡下方作指示物时，先 `MoveCard ScryArea` 解除标记从属，再 `SaveTargets → AddSelfToTargets → Exchange → TargetSelf → MarkerTargetsUnderSavedTarget_FaceUp → LoadTargets → Rest`（§12.73）；直接 `Fusion` 会摆放/归属出错。
41. **来源二选一前先判存在性。** “从指示物或休息室中选择”先 `TargetSelf; IfTarget HasMarker`：有标记才给“指示物/休息室”二选一，没标记直接搜休息室，避免无效选项。
42. **可选变身用 `Question` 不用 `Question_Obvious`。** `Question_Obvious` 对 AI 恒为“是”、玩家未开启可选询问时也自动“是”，会把「你可以」变成默认发动；替换落位后先 `LoadTargets` 再 `Rest`，不要依赖残留目标。

---

## 16. 给 AI 的中间表示（IR）建议

在直接写 DSL 之前，先把卡文解析成下面的结构，能显著降低语法错误：

```json
{
  "id": "MDE/SE45-02",
  "type": "Character",
  "name": "“歌は希望”マキナ",
  "color": "Y",
  "level": 0,
  "cost": 0,
  "power": 1000,
  "soul": 1,
  "trigger": "Soul",
  "traits": ["音楽", "ワルキューレ"],
  "combo": null,
  "abilities": [
    {
      "kind": "Auto",
      "timing": "OnPlay",
      "optional": true,
      "cost": {
        "stock": 0,
        "discard": {"count": 1, "filter": "Any"}
      },
      "conditions": [],
      "targets": [
        {"op": "TargetTop", "location": "Deck", "count": 1},
        {"op": "Reveal"},
        {"op": "SetXValue", "value": "TargetCardsLevel"},
        {"op": "SearchLocationForTargets", "location": "WaitingRoom", "min": 1, "max": 1,
         "filter": "Compare ThatCardsLevel X OrLess && IsCharacter"}
      ],
      "actions": [
        {"op": "RevealTargets"},
        {"op": "MoveCard", "location": "Hand"}
      ],
      "text": "【自】[1张手牌放置到休息室] 这张卡从手牌放置到舞台时，你可以支付费用。支付了的话，你公开自己卡组顶1张卡，从自己的休息室选择1张等级X以下的角色卡返回手牌。X是公开的卡的等级。（高潮卡视为0级。公开的卡放回原处）"
    }
  ]
}
```

IR 的字段建议：

```text
Card {
  id, type, name, image?, color, level?, cost?, power?, soul?, trigger?,
  traits[], combo[]?, army?, deckLimit?, sharedDeckLimit?, abilities[], texts[]
}

Ability {
  kind: "Auto" | "Cont" | "Act" | "Effect" | "Act_Backup" | "HandAction",
  timing?: string,
  contScope?: string,
  cost?: Cost,
  optional?: boolean,
  conditions?: Condition[],
  targets?: TargetStep[],
  actions?: Action[],
  duration?: "default" | "untilEndOfOpponentsTurn",
  limit?: "timesPerTurn" | "usesPerTurn",
  quick?: boolean,
  slow?: boolean,
  instant?: boolean,
  gainedEffect?: Ability[],
  text: string
}
```

然后按第 11 节映射成 DSL。这样 AI 可以先检查“时机/费用/条件/目标/动作”是否齐全，再输出文本。

---

## 17. 机器可读语法（简化 EBNF）

```ebnf
card        = cardHeader , { effect } , "EndCard" ;
cardHeader  = ( "Character:" | "Event:" | "Climax:" ) , id , newline ,
              { headerField } ;
headerField = "Name" , text
            | "Image" , text
            | "Color" , ( "R" | "Y" | "B" | "G" )
            | "Level" , int
            | "Cost" , int
            | "Soul" , int
            | "Power" , int
            | "Combo" , text
            | "Army"
            | "DeckLimit" , int
            | "SharedDeckLimit" , text
            | "Trait1" , text
            | "Trait2" , text
            | "Trait3" , text
            | "Trigger" , triggerIcon
            | "Backup" , int
            | "Counter"
            | "Requirement" , condition
            | "Clone" , id ;

effect      = contEffect | autoEffect | actEffect | eventEffect
            | backupEffect | handAction | macroCall ;

contEffect  = "Cont:" , contScope , block ;
autoEffect  = "Auto:" , timing , [ "Encore" , cost ] , block ;
actEffect   = "Act:" , cost , block ;
eventEffect = "Effect:" , block ;
backupEffect= "Act_Backup:" , cost , block ;
handAction  = "HandAction" , cost , block ;
macroCall   = "*" , identifier , [ "(" , args , ")" ] ;

block       = "{" , { statement } , "}" ;
statement   = command , [ args ] , [ block ] | "If" , condition , block , [ "Else" , block ] ;

condition   = term , { ( "&&" | "&&&" | "||" | "|||" ) , term } | "Not" , term ;
term        = "HasTarget" | "MyTurn" | "OnStage" | "IsClimax" | "IsCharacter"
            | "IsEvent" | "Compare" , value , value , comparator
            | "StageContains" , int , condition
            | "AllYourCharacters" , condition
            | "LocationContains" , location , int , condition
            | "HasTrait" , traitList
            | "NameEquals" , name
            | ... ;

comparator  = "OrMore" | "OrLess" | "Exactly" | "GreaterThan" | "LessThan" ;
```

> 这只是简化语法；实际命令参数请以第 4～8 节和官方表为准。

---

## 18. 官方文档索引

- 官方 Documentation 表格（CyberWS 作者维护）：
  https://docs.google.com/spreadsheets/d/1MtDuqT_wljVBxsb9FDqEGJmt7TOQchBCUm-xEGHnXwo/
  - 分页 1：卡头字段与效果标签
  - 分页 2：Auto/Act 内部指令
  - 分页 3：效果时机
  - 分页 4：费用
  - 分页 5：条件
  - 分页 6：永续作用域
  - 分页 7：永续内部指令
  - 分页 8：比较值
  - 分页 9：宏说明
- 本地宏定义：`assets/CommonEffects.txt`（索引 `references/common-effects-index.md`）
- 本地示例：`Cards/Macross/SE45/CardData.txt`、`Cards/TouHou Project/S130/CardData.txt`（路径相对 `Weiss Schwarz_Data/StreamingAssets/`）

> 本指南已经把两份卡表出现的语法和官方核心语法合并；遇到新指令，先查上述表，再查其他卡组的 `CardData.txt` 用法。

---

## 19. 附：从 TCGToolWS JSON 生成 CardData

> 适用数据：`https://github.com/U-CLIMAX/TCGToolWS/blob/main/data/card-data/*.json`
> 示例：`data/card-data/mde-se45.json`（60 张：50 角色 + 3 事件 + 7 高潮）

### 19.1 JSON 结构

TCGToolWS 的卡牌 JSON 是“卡库 + 中文效果文本”，不是 CyberWS 代码。每张卡的字段：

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
  "effect": "【自】...<br>【起】...<img src="/effect-icons/choice.webp">...",
  "all_cards": [{"id": "MDE/SE45-01", "rarity": "N"}],
  "trigger_soul_count": 0
}
```

关键点：

- `effect` 是 HTML 片段：`<br>` 分句，`<img src="/effect-icons/xxx.webp">` 表示触发图标。
- `trigger_soul_count` 只表示“魂图标数量”，不直接等于 CyberWS 的 `Trigger`。
- `all_cards` 可能包含异画/不同稀有度的多个 ID。
- `power`/`cost`/`soul`/`trait` 可能是 `"-"`，表示该字段不适用。

### 19.2 字段映射

| TCGToolWS JSON | CyberWS CardData |
|---|---|
| `type` 角色卡/事件卡/高潮卡 | `Character:` / `Event:` / `Climax:` |
| JSON 顶层键（基础卡号） | 卡号（`all_cards` 里可能把 `...S`/`...R`/`...SP` 异画 ID 排在第一位，不能用 `all_cards[0].id` 覆盖基础卡号） |
| `all_cards[1..]` | 可选：用 `Clone` 或 `Image` 生成异画/异画元数据 |
| `name` | `Name`（以 JSON 为准；注意与旧 CardData 的差异） |
| `color` 黄色/红色/蓝色/绿色 | `Color Y/R/B/G` |
| `level` / `cost` / `power` / `soul` | 同名字段；`"-"` 省略 |
| `trait` 数组 / `"-"` | `Trait1` / `Trait2` / `Trait3`；`【LINK】` 时补 `Trait1 Link` |
| `trigger_soul_count`（角色） | `1` → `Trigger Soul`；`0` → 省略 |
| `trigger_soul_count`（高潮） | 不直接映射；按 `effect` 里的图标决定宏 |
| `effect` 的 `<br>` | 分句，逐条翻译成效果块 |
| `effect` 的 `<img ...>` | 按 19.3 映射为高潮宏/触发图标 |
| `【LINK】` | `Trait1 Link` + `Text` |
| `【CX联动】` | 卡头 `Combo 高潮名`（多个用 `Combo A|B`）；若文本是“高潮区有 X / X 放置到高潮区”用 `Auto: OnSpecificClimaxPlay X`（或对应时机 + `If Climax X`）；若只是“手牌中的 X 作为费用放置到休息室”则按实际时机 + 费用写，不强制 `If Climax`；**若能力从高潮区选择/互换指定高潮，即使卡文没写“高潮区有”，也要加 `If Climax A\|B` 前置；`Combo` 不替代该条件** |
| `【反击】` | 事件卡头 `Counter`（角色卡 `【起】【反击】助太刀` 写 `Backup N` 或 `Act_Backup`，**不要**给角色加 `Counter`） |
| `变身` / `CHANGE` | `Auto: <对应时机>` + `PayCost SendSelf Hand/WaitingRoom` + `SearchLocationForTargets ...` + `Change`（`Change` 把目标放到此卡刚离开的位置）；替换源是此卡自身指示物时改用 §12.73 的 ScryArea + Exchange 流程 |
| `SHIFT` | `Auto: Shift { If Compare MyLevel N OrMore { Shift } }` 或宏 `*ClockShift(LEVEL,COLOR)`；与“变身”不同 |
| 所有区域的此卡获得触发标记 X | 卡头 `ConditionalTrigger <Icon> <条件>`（如 `ConditionalTrigger Choice LocationContains Climax 1 HasTrigger Choice`） |
| 角色/战斗对手本回合不能再演 | `GainSpecialEffect CannotEncoreThis`（单卡）；不要用玩家级 `BlockEncore`/`BlockOpponentEncore` |
| 此卡可以攻击对手后列角色 | `GainSpecialEffect CanAttackBackstage`（条件版 `CanAttackBackstageWhere [条件]`） |
| 特殊费用助太刀 | 卡头 `Backup N` + `Auto: OnUseThisCardsBackup`（额外效果/费用补足）+ `Quick` / `ActivationRequirement`；或完整 `Act_Backup` |
| 卡文“同名卡最多投入 N 张” / “任意张数” | 卡头 `DeckLimit N` / `Army` |
| 卡文“没有 X 的话不能从手牌使用” | 卡头 `Requirement StageContains 1 NameContains X` |
| 高潮宏自带颜色 | 使用 `*ChoiceClimax`/`*StandbyClimax`/`*DoorClimax`/`*GateClimax`/`*BarClimax`/`*BookClimax`/`*BagClimax`/`*WindClimax`/`*ShotClimax` 时通常省略 `Color`；`*2SoulClimax`/自定义触发保留 `Color` |
| 图标高潮但无永续 +1000/+1 | 不用图标高潮宏；写 `Color X` + `Trigger <Icon>` + 显式 `Auto: OnPlay`/`Cont` |
| `搭乘` / 标记费用 | `Act: MarkerSelfUnderOther NameEquals <其他卡名> { ... }`（可带费用；也见 `_FaceUp` 变体） |
| “此卡的战斗中，对手不能使用事件/助太刀” | `GainSpecialEffect NoEventsOnAttack` / `NoBackupOnAttack` |
| “触发标记为 <X> 的高潮放置到高潮区时/触发时” | `OnClimaxPlay { IfOther HasTrigger <Icon> ... }` / `OnTriggerCheck { IfOther HasTrigger <Icon> ... }` |
| “集中每有 1 张触发标记为 X 的高潮” | `Brainstorm N; TargetBrainstormed; NarrowTargets HasTrigger <Icon>; SetXValue TargetCount; Repeat X { ... }` |
| `CostOptions` / OR 费用 | `CostOptions 选项1\|选项2` + `PayCost A OR B` |
| `助太刀N 等级M` | `Backup N` 或 `Act_Backup` + `ActivationRequirement Compare MyLevel M OrMore` |
| `记忆` / `MEMORY` | 区分四种：①“思出区有**此卡**” → `InMemory`；②“你的思出区有某卡/有卡”作为条件 → `LocationContains Memory`/`CardsInMemory`，**不加** `InMemory`；③持续给其他卡能力 → `Cont: Memory` + `MyCard`/`IfOwner`；④自身 → `Cont: GiveSelfInMemory` / `GiveSelfEverywhere` |
| “伤害从卡组底处理” | `Cont: GiveSelf { GainSpecialEffect DamageFromTheBottom }` |
| 移动对手的卡（记忆/休息室/卡组/库存/手牌/时钟） | 目的地带 `Opponent*`：`OpponentMemory` / `OpponentWaitingRoom` / `OpponentDeck` / `OpponentStock` / `OpponentClock` / `OpponentHand` / `BottomOfOpponentDeck` |
| “执行2次触发判定。执行2次的话，……” | 嵌套 `OnThisTriggerCheck` + `TriggerCheck`（12.65），不是 `DoubleTrigger + TimesPerTurn` |
| “你其他全部区域的「X」获得触发标记 Y” | `Cont: GiveSelf { TargetLocation Climax; IfTarget HasTrigger Y { AddToOtherCardsTriggerIcon Y NameEquals X } }` |
| “你 [salvage] 的效果可以选择自己休息室的「X」” | `Cont: GiveWaitingRoom { If NameEquals X { SelectableWithTriggerIcon Door } }` |
| “放置到此卡的位置。之后，此卡作为指示物” | `Fusion`（一次完成替换 + 自身作指示物；替换源须为普通卡）；通用自身作标记用 `SaveTargets → TargetSelf → MarkerTargetsUnderSavedTarget_FaceUp`；替换源是自身指示物时用 §12.73 |
| `经验` / `EXPERIENCE` | 等级区有这张卡并给效果用 `Cont: LevelGiveAllYourCards` + `InLevel`；普通“经验 N”用 `Compare Experience N OrMore` |
| `绊` / `BOND` | `With BOND` 条件 / `Bond <卡名>` 动作（或 `*BondDiscard(CARDNAME)` 等宏）；BOND 是标记不是特征 |
| 0 费手牌使用（弃指定卡） | `HandAction Send 1 WaitingRoom NameEquals <卡名> { TargetSelf; PlaceOnStage False True True False }` + `ActivationRequirement` |
| 指定卡跨效果记忆 | `RememberTargets` + `TargetRemembered` / `RememberedByThisCard`（不是 `SaveTargets`） |
| 标记放到自身下方 | `TargetSelf; SaveTargets; SearchLocationForTargets ...; If HasTarget { Reveal; MarkerTargetsUnderSavedTarget_FaceUp }` |

### 19.3 高潮图标映射

| JSON 图标 | CyberWS 写法 |
|---|---|
| `choice` | `*ChoiceClimax` |
| `standby` | `*StandbyClimax` |
| `salvage` | `*DoorClimax`（效果与门潮一致） |
| `soul` + `trigger_soul_count=2` | `*2SoulClimax` |
| `gate` | `*GateClimax` |
| `draw` 或 `book` | `*BookClimax`（抽 1） |
| `treasure` 或 `bar` | `*BarClimax`（回手 + 库存） |
| `stock` 或 `bag` | `*BagClimax`（库存） |
| `bounce` 或 `wind` | `*WindClimax`（弹回对手角色） |
| `shot` | `*ShotClimax` |
| `recovery` | `Trigger Recovery` + 文件顶部 `CustomTriggerIcon Recovery` / `CustomTriggerEffect Recovery { ... }`；永续部分需自己写，**绝不能**用 `*DoorClimax` |
| `focus` | `Trigger Focus` + 文件顶部 `CustomTriggerIcon Focus` / `CustomTriggerEffect Focus { ... }` |
| `discovery` / `chance` | 新图标；查官方参考卡表确认是否有对应实现，没有则报告，不要猜 |

注意：

- `standby` 高潮即使 `trigger_soul_count=1`，也不要额外写 `Trigger Soul`；`*StandbyClimax` 已经定义触发。
- `salvage` 不是 CyberWS 的触发名；它对应 CyberWS 的 `Door`。
- `recovery` 与 `salvage(Door)` 语义不同：Recovery 是“回血或费用 0 角色回手”，且需要自定义触发定义。
- 没有图标的 `trigger_soul_count=2` 通常是 `*2SoulClimax`。
- 有图标时，以图标为准，不要只看 `trigger_soul_count`。
- `effect` 里的图标还可能出现在“永续说明/触发说明”里（如 `[icon:draw]`），高潮卡优先根据 `effect` 描述判断触发效果；不要因为描述中有“抽 1 张卡”“可以”就把高潮卡误判成 `*OptionalDraw`。
- **图标高潮宏自带永续加成**：`*ChoiceClimax`/`*DoorClimax`/`*GateClimax`/`*BarClimax`/`*BookClimax`/`*BagClimax`/`*WindClimax`/`*ShotClimax` 等宏除 Trigger 外还带 `Cont: GiveAll { GainPower 1000; GainSoul 1 }`。如果 JSON 高潮卡只有触发说明 / `Auto: OnPlay` 效果而没有 `【永】...战斗力+1000，灵魂值+1`，不要用这些宏；写 `Color X` + `Trigger <Icon>` + 显式效果（例：`Trigger Book` + `Auto: OnPlay`）。
- “你的触发标记为 <X> 的高潮放置到高潮区时”用 `Auto: OnClimaxPlay { TargetOther; IfOther HasTrigger <Icon> { ... } }`；“触发时”用 `Auto: OnTriggerCheck { IfOther HasTrigger <Icon> ... }` 或 `OnTriggerCheckClimax + IfOther HasTrigger`。
- 高潮卡的 `Auto: OnPlay` 表示“此卡从手牌放置到高潮区时”。

### 19.4 效果文本预处理

1. 把 `<br>` 换成换行，得到多条效果/说明。
2. 把 `<img src="/effect-icons/X.webp">` 换成 `[icon:X]`，保留位置。
3. 去掉 HTML 标签；保留 `【自】`、`【起】`、`【永】`、`【反击】`、`【LINK】`、`【CX联动】` 等标记。
4. 把 `【横置】/【竖置】/【倒置】` 映射为 `Rest/Stand/Reverse`。
5. 按第 11 节的十步法切分时机/费用/条件/目标/动作。

### 19.5 转换流程

```text
JSON
  -> 字段归一化（type/color/id/level/cost/power/soul/trait）
  -> effect 清洗（<br>/<img>/HTML）
  -> 图标与触发映射（choice/standby/salvage/soul）
  -> 推断派生字段（Combo/Link/Backup/Counter/Memory/Experience）
  -> 按指南模板/宏翻译效果
  -> 生成 CardData 块
  -> 用第 14 节清单校验
  -> 与现有 CardData 对照（卡名/效果/触发/费用）
```

### 19.6 已知差异与缺口

- `data/card-data/mde-se45.json` 有 60 张；现有 CyberWS CardData 有 63 张，多出 `MDE/SE45-P01`～`P03` 三张 promo，JSON 里没有。
- 两者有 9 处卡名差异、8 处特征差异，例如：
  - 29/30/34/37/38/44/47：JSON 用「ワルキューレ」，现有 CardData 用「パイロット」。
  - 33：JSON 是双人名，现有 CardData 只有一个人名。
  - 59：JSON 是 `Diva in Abyss`，现有 CardData 是 `不確定性☆COSMIC MOVEMENT`。
  - 07/18：JSON 特征是 `音楽/パイロット`，现有 CardData 是 `音楽/ワルキューレ`。
  - 22/23/24/57/58/60：JSON 的 `trait` 为空，但效果里有 `【LINK】`，需要补 `Trait1 Link`。
  - 转换时建议以 JSON 的 `name` 为准；特征差异需人工确认。
- 复杂卡（如 17、18、56）涉及 `Repeat`、`SaveTargets`、`RememberSlot`、`OpponentSearchLocationForTargets`、`MultipleChoiceQuestion`、`GainEffect`，需要人工复核目标链和费用。
- `all_cards` 的异画 ID 是否要生成，取决于目标卡库；**卡块 ID 用 JSON 顶层键/基础卡号**，不要把 `all_cards[0].id` 的 `...S`/`...R`/`...SP` 异画 ID 当作卡块 ID（部分作品如 W141 会把它排在第一位）。

### 19.8 数据源仲裁与版本差异

- **一次写对时的本地参考（仅作最后手段）**：用户通常要写的是本地尚不存在的新卡，因此**不要**按卡号/卡名去找同卡或同系列卡表——一般查不到。只有在用户强烈要求一次编写正确、且本指南确实无法保证写法时，才可以把本机 CyberWS 安装目录的 `Weiss Schwarz_Data/StreamingAssets/Cards/**/CardData.txt` 当作**类似效果**的实现参照；这属于兜底手段，不优先考虑，并要控制时间，避免陷入长时间搜索。更推荐直接如实告知用户缺少哪些信息，用户会乐意提供。
- 同一 ID 同时存在 TCGToolWS JSON 和官方 CyberWS `CardData.txt` 时：**效果语义/原文以 JSON 为准**；官方卡表用于补齐可运行的命令写法（包括指南未收录的 `DamageFromTheBottom`/`Fusion`/`TriggerCheck`/`SelectableWithTriggerIcon`/`AddToOtherCardsTriggerIcon` 等）。卡头数值（name/power/soul/张数/卡号）冲突时逐条记录并报告，按目标卡池要求裁定，不要静默择一。
- 典型冲突：JSON 与官方卡表卡名/特征/数值/张数不一致；JSON 可能缺 promo/异画，官方表也可能缺新卡或有占位符/笔误（例如旧报告发现过占位符卡名、OCR 错字、ID 错位）。
- **卡名/特征 OCR 损坏时以 JSON 为准**：实测 W141 参考卡表出现大量 OCR 错字（`アリー`/`マリー`、`ビーチ`/`ピーチ`、`ブラウダ`/`プラウダ`、`黑森峰`/`黒森峰` 等），JSON 日文名更准确。遇到明显 OCR/笔误应保留 JSON 正确写法并在报告中列出，不要机械照抄官方错字；效果规则仍参考官方表。
- **参考卡表可能包含 JSON 没有的卡**：如 W141 参考表有 152 张（001–114 + `T01–T38` + `P01`），JSON 只有 114 张基础卡；不要臆造缺失 JSON 的卡，报告即可。
- 判断顺序建议：官方同 ID 卡表（规则/代码）→ JSON 卡名/效果原文 → 同系列/同机制卡 → 官方文档表格/`assets/CommonEffects.txt`。不要因为旧卡表存在就无脑照抄，也不要因为 JSON 更新就无脑覆盖官方。
- 检验脚本只能查语法/宏/时机，语义仍需按第 14 节清单人工复核高危机机制（见第 22 节）。

### 19.7 样例

6 张卡的实际转换样例：

`assets/mde-se45_from_json_sample.txt`

它覆盖了：普通自动 + 宏、纯宏卡、事件卡、`*ClimaxExchange`、`*StandbyClimax`、`*2SoulClimax`。

### 19.9 参考卡表优先时仍需报告的情况

- JSON 缺卡：例如 Overlord S99 JSON 只有 001–100，参考卡表有 001–109（101–109 不在 JSON）。
- JSON 与参考卡表卡名/特征语言不同：中文/日文 JSON 与英文官方卡表（Overlord 参考卡表使用英文 `Name`/`Trait`）时，若目标卡池要求英文卡名/特征，按官方卡表写入并记录映射；若只做效果代码转换，保留 JSON 名并说明差异。
- 参考卡表自身可能出错：实测出现过参考卡表效果与自身 Text 相反（如文本“对手回合 +1000”代码写成 `If MyTurn`）、把别的卡组特征写进卡（如 Overlord 某卡出现 Quintuplets 特征）、漏右括号等。遇到时以卡文/规则语义为准并在报告里标出，不要机械照抄。
- 参考卡表还可能漏 `Opponent` 前缀（把对手的卡写成 `MoveCard Deck`/`MoveCard Memory`）或卡名大小写不一致（`Easy Revenge!` vs JSON `Easy revenge!`、英文卡名）；以 JSON 效果语义为准，这类差异只报告，不改写 JSON 语义。
- JSON 与参考数值不一致（如个别 `power` 差异）：先报告，按官方卡表/卡面确认后再写。

---

## 20. 推荐给 AI 的系统提示词

```text
你是 CyberWS（Weiss Schwarz 模拟器）的卡牌效果编译器。
输入是一张卡的结构化信息：卡号、卡类型、卡名、颜色、等级、费用、力量、魂、特征、触发图标、卡文。
输出是一个合法的 CardData.txt 卡牌块，只输出卡牌块本身，不要解释。

必须遵守：
1. 先判断卡类型（Character / Event / Climax），再决定卡头字段。
2. 按【永】【自】【起】【自】【CX联动】【起】【反击】切分卡文。
3. 每条效果按“时机 → 费用 → 条件 → 目标 → 动作”的顺序生成。
4. 能用 CommonEffects 里的宏就用宏；宏参数用逗号分隔，卡名里的逗号写成 \,，特征列表用 |。
5. 费用字符串里，库存数字放最前；以条件或卡名结尾的费用后面加 &&&，除非它是最后一个或条件是 Any。
6. 可选效果用 PayCost / Question；多选一用 MultipleChoiceQuestion + If Answer；重复用 Repeat / PerClimax。
7. 每个效果后面紧跟它的 Text；GainEffect 内部的 Text 放在块内。
8. 不要使用已弃用的 ChooseCharacter / ChooseCharacters / ChooseCard / IfThatCard。
9. 输出前检查：块闭合、EndCard、目标存在、X 已赋值、宏参数数量正确。
10. 不确定的卡面机制，优先查 `assets/CommonEffects.txt` 和同类卡，不要臆造命令。
```

输入示例：

```json
{
  "id": "MDE/SE45-02",
  "type": "Character",
  "name": "“歌は希望”マキナ",
  "color": "Y",
  "level": 0,
  "cost": 0,
  "power": 1000,
  "soul": 1,
  "trigger": "Soul",
  "traits": ["音楽", "ワルキューレ"],
  "text": "【自】[1张手牌放置到休息室] 这张卡从手牌放置到舞台时，你可以支付费用。支付了的话，你公开自己卡组顶1张卡，从自己的休息室选择1张等级X以下的角色卡返回手牌。X是公开的卡的等级。（高潮卡视为0级。公开的卡放回原处）"
}
```

期望输出就是 13.2 节的卡牌块。

---

## 21. 一句话总结

**先判断卡类型和效果类型，再按“时机 → 费用 → 条件 → 目标 → 动作 → Text”的顺序写；能用宏就用宏，不能用宏就按标准目标链写；最后用第 14 节清单校验。**

---

## 22. 高危机机制速查（其他 Agent 实测问题汇总）

以下模式在其他 Agent 执行本 skill 时被反复写错，生成后逐项核对：

| 机制 | 正确写法 | 常见错误 |
|---|---|---|
| `recovery` 潮 | 文件顶部 `CustomTriggerIcon Recovery` + `CustomTriggerEffect Recovery { ... }`；卡头 `Trigger Recovery`；永续部分自己写 | `*DoorClimax` |
| 战斗对手倒置 | `Auto: OnReverseOpponent` / `Auto: OnOpponentReverse` | `Auto: OnReversed`（自身倒置，语义相反） |
| CX 联动 | `Combo X` + `Auto: OnSpecificClimaxPlay X`（或相应时机 + `If Climax X`） | 只用 `OnClimaxPlay` 漏参数/漏 Combo |
| 记忆永续给其他卡 | `Cont: Memory { If MyCard && NameEquals X { GainEffect { ... } } }` | `InMemory` + `Cont: GiveSelf` + `LocationContains Memory ...` |
| 记忆只在回忆区触发 | `Auto:`/`Act:` 后加 `InMemory` | 把 `InMemory` 当永续作用域 |
| 经验卡 | `Cont: LevelGiveAllYourCards { ... }` + `InLevel` | 编造 `Experience <卡名>` 条件 |
| 绊 | `With BOND` / `Bond <卡名>` / `*BondDiscard` | `HasTrait 絆` |
| 跨效果记住选择 | `RememberTargets` + `TargetRemembered` / `RememberedByThisCard` | `SaveTargets` + `LoadTargets` |
| 0 费手牌打出 | `HandAction Send 1 WaitingRoom NameEquals <卡名> { TargetSelf; PlaceOnStage ... }` + `ActivationRequirement` | `Cont: InHand` + `GainEffect` |
| 标记放到自身下 | `TargetSelf; SaveTargets; SearchLocationForTargets ...; If HasTarget { Reveal; MarkerTargetsUnderSavedTarget_FaceUp }` | 直接 `SearchLocationForTargets ... Marker_FaceUp` 导致归属/锚点不明 |
| 双触发后效果 | `GainEffect { Auto: OnThisTriggerCheck { GainEffect { Auto: OnThisTriggerCheck { ... } TimesPerTurn 1 Quick } TriggerCheck } TimesPerTurn 1 Quick }`（12.65） | `DoubleTrigger + TimesPerTurn`（变成每回合一次、且不在第二次判定后结算） |
| “记忆”是条件不是区域 | “你的思出区有 X/有卡” → `LocationContains Memory` / `CardsInMemory`，**不加** `InMemory`；只有“思出区有**此卡**”才加 | 见到“记忆”就加 `InMemory`，能力在舞台上永不触发 |
| 对手卡移动目的地 | `OpponentMemory`/`OpponentWaitingRoom`/`OpponentDeck`/`OpponentStock`/`OpponentClock`/`BottomOfOpponentDeck` | `MoveCard Memory`/`WaitingRoom`/`Deck`（进入我方区域） |
| 持续到对手回合结束 | `UntilEndOfOpponentsTurn` 紧接 `GainPower`/`GainEffect` 等修改 | 中间插 `TargetSelf`/`TargetLocation`，时长退化为本回合 |
| 给其他卡触发图标 | `Cont: GiveSelf { TargetLocation Climax; IfTarget HasTrigger Y { AddToOtherCardsTriggerIcon Y NameEquals X } }` | 卡头 `ConditionalTrigger` 塞进 `GainEffect` |
| 扩展潮触发可选范围 | `Cont: GiveWaitingRoom { If NameEquals X { SelectableWithTriggerIcon Door } }` | 只留 Text 或自造命令 |
| 伤害从卡组底 | `GainSpecialEffect DamageFromTheBottom` | 自造 `DamageFromDeckBottom` / 只留 Text |
| 融合/自身作指示物（替换源为普通卡） | `Fusion`；通用：`SaveTargets → TargetSelf → MarkerTargetsUnderSavedTarget_FaceUp` | `Change` 后再用条件挑人放标记（锚点易错） |
| 变身取自身指示物/休息室 | 先 `TargetSelf; IfTarget HasMarker`；`MoveCard ScryArea → SaveTargets → AddSelfToTargets → Exchange → TargetSelf → MarkerTargetsUnderSavedTarget_FaceUp → LoadTargets → Rest`（12.73） | 直接 `Fusion`（替换源是标记时摆放/归属错误）、无条件弹二选一、用 `Question_Obvious` 把「你可以」默认成发动 |
| `MoveToOpenPositionWithOpponent` | 不带参数 | 传 `True False` 等布尔值 |
| 助太刀库存费用 | `Backup N` 取卡头 `Cost`（Cost 0 不付库存）；特殊用 `Act_Backup: N` | 一律按 1 库存处理 |
| 前列位置 | `CenterStage` / `LeftCenterStage` / `MiddleCenterStage` / `RightCenterStage` / `Backstage` / `LeftBackStage` / `RightBackStage` 及 `Opponent*` | 臆造 `FrontRow` / `BackRow` 或只用粗粒度 `Stage` |
| 触发检查相关 | `OnTriggerCheck`（任意角色触发检查）、`OnTriggerCheckClimax`（翻到高潮）、`OnThisTriggerCheck`（这张卡的触发检查） | 混用三种时机 |
| 数据冲突 | 效果语义/原文以 JSON 为准；官方卡表用于补命令写法；卡头数值冲突逐条报告 | 静默采用某一方，或照抄官方与卡文相反的代码 |
| CX联动前置（选/换高潮） | 实际时机 + `If Climax A\|B`；`Combo` 仅展示 | 只写 `Combo`，漏 `If Climax` |
| 高潮区 ↔ 卡组/休息室互换 | `SearchLocationForTargets → PushTargets → If LocationContains Climax 1 Not SameNameAsTarget → TargetLocation Climax → MoveCard Deck/WR → PopTargets → PlayClimax` | 用 `Exchange` 把卡换进高潮区 |
| Peek 后的剩余卡 | `EndPeek` / `PutTheRestIntoTheWaitingRoom` / `MoveCards` / `MoveCardToBottom` | `Peek` + `MoveCard Hand` 后不处理其余卡 |
| 等级限制获得能力 | `Cont: GiveSelf { If Compare MyLevel 2 OrMore { GainEffect { Act: ... } } }` | 直接给原 Act 加 `ActivationRequirement` |
| 攻击次数上限 | `Cont: GiveAll { If Compare AttacksThisTurn 3 OrMore { GainSpecialEffect CannotAttack } }` | 留 TODO 或臆造命令 |
| 指定图标触发检查 | `Auto: OnTriggerCheck { IfOther IsClimax && HasTrigger Gate { ... } }` | 用 `OnTriggerCheckClimax` 当“指定 gate” |
| 精确张数 | `TargetLocation Memory; NarrowTargets NameEquals X; If Compare TargetCount 1 Exactly` | 用 `LocationContains ... &&& LocationContainsOrLess` 包办精确计数 |
| 高潮宏颜色 | 自带颜色的高潮宏省略 `Color`；`*2SoulClimax` 等保留 | 所有高潮都写 `Color` 或都不写 |
| 助太刀角色 | `Backup N` + `Auto: OnUseThisCardsBackup`，不需要 `Counter` | 给角色加 `Counter` 或漏 `Backup` |
| 卡组限制/使用条件 | `DeckLimit N`、`Army`、`Requirement ...` | 塞进效果代码或漏字段 |
| 条件获得触发图标 | 卡头 `ConditionalTrigger Choice LocationContains Climax 1 HasTrigger Choice`（+ `Text` 说明） | 只写 Text 不写字段 |
| 警铃 | `Auto: ... { ... }` 后另起一行 `Alarm` | 写成前缀 `Alarm: ...` 或漏掉 |
| 单卡不能再演 | `GainSpecialEffect CannotEncoreThis` | 用 `BlockEncore`/`BlockOpponentEncore`（玩家级整回合封锁） |
| 伤害取消造成同量伤害 | 可选：`Auto: OnDamageCancel { *OptionalBurn(LastDamageGiven) } TimesPerTurn 1`；强制：`SetXValue LastDamageGiven` + `Burn X` | 固定写 Burn 数值、臆造命令，或强制伤害也套 `*OptionalBurn` |
| 递归“给予这个能力” | 6 层 `GainEffect` 嵌套，最深层只剩 `Burn X`（12.72） | 只写 1–4 层（舞台满员后传不到）；选择后面没有任何动作 |
| `If Climax` 后接条件 | `If Climax <卡名> &&& StageContains ...`（`&&` 也可解析） | 把官方卡里的 `&&` 当成错误去改 |
| 两区域卡互换 | 两边取目标后 `SaveTargets`/`AddCurrentToSavedTargets`/`LoadTargets` + `Exchange`；等级↔休息室用 `*ExchangeCardInLevelWithWaitingRoom(A,B)` | 直接 `Exchange` 但目标不足 2 张 |
| 变身 vs SHIFT | 变身/CHANGE 用 `Change`（取自身指示物的变身走 12.73）；SHIFT 用 `Auto: Shift { ... Shift }` / `*ClockShift` | 把“变身”写成 `Auto: Shift`；取自身指示物时误用 `Fusion` |
| 多高潮名 CX 联动 | `Combo A|B` + 实际时机 + 对应费用（如 `Discard 1 NameEquals A|B`） | 把“手牌高潮作为费用”误写成 `If Climax` / `OnSpecificClimaxPlay` |
| `PlaceOnStage` 任意位置 | `PlaceOnStage False True True False` | 把第一参数 `True`/`False` 语义写反（`True` = 只能空位） |
| 攻击对手后列 | `GainSpecialEffect CanAttackBackstage` | 留空或只用注释 |
| 助太刀角色 | `Backup N`，需要额外效果加 `Auto: OnUseThisCardsBackup`；角色不需要 `Counter` | 给角色加 `Counter` 或漏 `Backup` |
| 主卡号/异画 | 顶层键出现在 `all_cards` 中时用顶层键；只有 `...S/...SP` 时用实际卡号（如 `125S`） | 直接取 `all_cards[0]` 或写一个不存在的裸编号 |
| 无永续加成的图标高潮 | `Color B` + `Trigger Book` + `Auto: OnPlay { ... }` | 套 `*BookClimax` 多出 +1000/+1 |
| 特定图标高潮入场/触发 | `OnClimaxPlay {.IfOther HasTrigger Book ... }` / `OnTriggerCheck { IfOther HasTrigger Door ... }` | 只判 `If Climax`/任意高潮 |
| 按图标集中 | `Brainstorm N; TargetBrainstormed; NarrowTargets HasTrigger <Icon>; SetXValue TargetCount; Repeat X` | `PerClimax`（不过滤图标） |
| 搭乘 marker 费用 | `Act: MarkerSelfUnderOther NameEquals <卡名> { ... }`（或带费用） | 自己造关键字/漏条件 |
| 对手战斗封锁 | `NoEventsOnAttack` / `NoBackupOnAttack` | `CannotUseEvents`/`CannotUseBackup`（己方限制） |
| OR 费用 | `CostOptions 支付2库存|弃手牌` + `PayCost 2 OR Discard 1 NameEquals X` | 不用 `OR`/`CostOptions` 或忘分段 |
| `SendClimax` 卡名 | 不加 `NameEquals`，靠外层 `If Climax X`/`Combo` 限定 | `SendClimax WaitingRoom NameEquals X` |
| 多次 Scry 选择 | 移动第一张后 `TargetLocation ScryArea` 再选第二张 | 第二次还沿用旧目标 |
| 三选一看顶 | `PeekTop` + `MultipleChoiceQuestion` 分支 `EndPeek`/`MoveCardToBottom Deck`/`MoveCard WaitingRoom` | 硬套 `*Scry`/`*ScryToBottom` |
| 休息室全回卡组 | `Refresh`（或 `OpponentRefresh`） | 手写循环（可用但优先 `Refresh`） |
| 抽至多 N 弃相同张数 | 累计 X 再 `Discard X Any` 或用 `MultipleChoiceQuestion` 分支 | 固定 `Discard N Any` |
| 不同卡名标记数量 | `TargetLocation Marker; If Compare TargetsWithDifferentNames N OrMore` 或 `SetXValue TargetsWithDifferentNames` | 用总标记数代替不同名标记数 |
| 句首条件作用域 | 「你的回合中，A，B的话＋C」→ `If MyTurn { A; If B { C } }` | 把 C 拍平到 `If MyTurn` 外 |
| 宏语义核对 | 套用前读宏体与自带 `Text`；`*RunInFrontOfCharacter` 只用于“空位且正对位有对手” | 只按宏名匹配，套成别的卡的卡文（063 vs 081） |
| 看 vs 公开 | 「看」= `Peek`；「公开/展示」= `RevealUpTo` | 用 `RevealUpTo` 实现“看”，把未选卡也公开 |
| 卡组底选序 | `Mill N → SaveTargets → TargetTop WaitingRoom N → MoveCardToBottom → Reorder → AddSavedToCurrentTargets` | 只 `MoveCardToBottom`，丢失“以喜欢的顺序” |
| 可选目标兜底 | `Peek`/`RevealUpTo` 后 `If HasTarget`；`Reorder` 判 `TargetCount≥2`；`Exchange` 判正好 2 张 | 直接 `Choose`/`Reorder`/`Exchange`，0/1 张时出错 |
| “1张 / 至多1张” | 「至多」= `0 1`；「1张」= `1 1` 或强制 `ChooseCharacterFromTargets` | 两者混用（强制变可选、可选变强制） |
