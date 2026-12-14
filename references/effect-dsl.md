# CyberWS 卡牌效果代码化指南（面向纯文本 AI）

> 目标：让只能读文字的 AI 能根据卡牌中文/日文效果文本，写出 CyberWS 的 `CardData.txt` 效果代码。
>
> 本指南基于：
> - `Cards/Macross/SE45/CardData.txt`（52 张角色、3 张事件、8 张高潮）
> - `Cards/TouHou Project/S130/CardData.txt`（135 张角色、6 张事件、20 张高潮）
> - `CommonEffects(汉化).txt`（宏库）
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
7. **能用宏就用宏**：`*MacroName(参数)`。宏定义在 `CommonEffects(汉化).txt`，参数用逗号分隔；卡名里有逗号要写成 `\,`。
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
| `Backup` | `Backup 2000` | 简单助太刀：自动生成同费用/同等级限制的助太刀效果 |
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
| `Tag` | `Tag Encore` | 给 AI 的标签；官方已标记过时，可不写 |
| `Clone` | `Clone 卡号` | 复制另一张卡（除图像和 ID）；替代异画 |
| `ConditionalTrigger` | `ConditionalTrigger 图标 条件` | 满足条件时获得触发图标 |
| `CustomTriggerIcon` | `CustomTriggerIcon 名称` | 自定义触发图标（Blau/mod） |
| `CustomTriggerEffect` | `CustomTriggerEffect { ... }` | 自定义触发图标的效果 |
| `CustomTriggerSoul` | `CustomTriggerSoul` | 自定义触发图标附带魂触发 |
| `HandAction` | `HandAction 费用` | 替代打出方式；里面写放置自身/打出手牌的代码；费用含弃卡时注意不要弃到自身 |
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

---

## 4. 常用时机（Auto 标签）

> 这是两份卡表出现过的时机，加上最常见的一批。官方表还有更多；遇到新卡先查官方表。

### 4.1 登场 / 放置

| 时机 | 含义 |
|---|---|
| `OnPlay` | 这张卡从手牌放置到舞台时 |
| `OnPlayedNormally` | 这张卡被正常打出（不是被效果放置）时 |
| `PlacedBy [卡名/效果文本]` | 被指定卡/指定效果放置到舞台时 |
| `OnPlay` / `PlacedBy 卡名` | 上面两者之一 |
| `OnPlacedOnStageFromWaitingRoom` | 从休息室放置到舞台时 |
| `OnPlacedOnStageFromMemory` | 从回忆区放置到舞台时 |
| `OnPlacedOnStageFromDeck` | 从卡组放置到舞台时 |
| `OnOtherPlacedOnStageFromHand` | 其他角色从手牌放置到舞台时 |
| `OnOtherPlacedBy [卡名]` | 其他角色被指定卡放置时 |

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
| `OnSpecificClimaxPlay [卡名]` | 你打出指定高潮时 |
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
| `OnReversed` | 这张卡倒置时 |
| `OnReversedInBattle` | 这张卡在战斗中倒置时 |
| `OnReverseOpponent` | 这张卡的战斗对手倒置时 |
| `OnOpponentReverse` | 同上；样本中使用的别名 |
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
| `Encore [费用]` | 再演能力（必须空块） |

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
| `SendFromWaitingRoom [N] [Location] [条件]` | 把休息室 N 张满足条件的卡送到指定区域 |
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
| `IfThatCard [条件]` | 旧写法；官方已标记为易混淆，新代码用 `IfTarget` |
| `Compare [值A] [值B] [OrMore/OrLess/Exactly/GreaterThan/LessThan]` | 比较两个值 |
| `StageContains [N] [条件]` | 你的舞台上有 N 个以上满足条件的角色 |
| `StageContainsOrLess [N] [条件]` | 你的舞台上有 N 个以下满足条件的角色 |
| `AllYourCharacters [条件]` | 你舞台所有角色都满足条件；**没有角色时返回 false** |
| `LocationContains [区域] [N] [条件]` | 指定区域有 N 张以上满足条件的卡 |
| `LocationContainsOrLess [区域] [N] [条件]` | 指定区域有 N 张以下满足条件的卡 |
| `LocationContainsWithDifferentNames [区域] [N] [条件]` | 指定区域有 N 张以上**卡名不同**且满足条件的卡 |
| `HandContains [N] [条件]` | 手牌有 N 张以上满足条件的卡 |
| `Climax [卡名]` | 你的高潮区有指定卡名的高潮 |
| `HasTrait [特征]` | 这张卡有该特征；`\|` 表示 OR；`None` 表示无特征 |
| `NameEquals [卡名]` | 卡名完全相同 |
| `NameContains [字符串]` | 卡名包含该词（整词匹配） |
| `PrintedNameEquals` / `PrintedNameContains` | 只看印刷名，忽略获得的名字 |
| `IsClimax` / `IsCharacter` / `IsEvent` | 卡的种类 |
| `ColorIs` / `IsColor [Red/Green/Blue/Yellow]` | 卡的颜色 |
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
| `SetXToNumberOfCharacters [条件]` | X = 满足条件的己方角色数 |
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
| `RememberTargets` / `TargetRemembered` | 跨效果记住目标（很少用） |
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
| `OpponentChooseCardsFromTargets` | 对手选 |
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
| `TriggerCheck` | 手动执行一次触发检查 |
| `LevelUp` | 重复把卡组顶放入时钟直到升级 |
| `Refresh` / `OpponentRefresh` | 刷新自己/对手卡组 |
| `StockSwap` | 对手库存全部进休息室，再从卡组顶补同样数量 |
| `ExtraCounterStep` | 下一次反击步骤结束时再来一次 |
| `FightTarget_CounterStep` / `_DamageStep` / `_BattleStep` | 让两张卡在指定步骤战斗 |

### 8.2 移动 / 放置

| 命令 | 含义 |
|---|---|
| `MoveCard [区域]` | 把当前目标移动到区域；也可用于特定舞台位置（如 `MiddleCenterStage`） |
| `MoveCards [区域]` | 多目标移动版本 |
| `MoveCardToBottom [区域]` | 移动到区域底部 |
| `Bounce` | 目标从舞台返回手牌 |
| `PlaceOnStage [EmptySlot] [AllowCenter] [AllowBackstage] [Rested]` | 把目标放到舞台；参数见 8.7 |
| `OpponentPlaceOnStage ...` | 对手选择放置位置 |
| `PlaceOnStageRested`（宏内命令） | 放置为横置 |
| `PlaceOnStageReversed ...` | 放置为倒置（不触发 OnReverse） |
| `PlaceOnRememberedSlot` | 放到 `RememberSlot` 记住的位置 |
| `MoveToOpenPosition [AllowCenter] [AllowBackstage]` | 移动到同所有者舞台的空位 |
| `MoveToOpenPositionWithOpponent` | 移动到正对面有角色的空位 |
| `MoveToOpenPositionWithoutOpponent` | 移动到正对面没有角色的空位 |
| `MoveToFacing` | 移动到正对这张卡的位置，或与正对面角色交换 |
| `Exchange` | 交换两个目标 |
| `Change` | 把目标放到这张卡刚离开的位置（竖置），触发 OnChange |
| `ChangeRested` | 同上，但横置 |
| `Revive` | 回到之前的位置，横置 |
| `Flicker` | 目标进回忆区，然后由所有者放回舞台任意位置 |
| `RearrangeStage` / `RearrangeOpponentStage` | 任意重排舞台 |
| `InsertCard [区域] [位置]` | 插入到卡组/时钟/库存的第 N 张 |
| `InsertCardToBottom [区域] [位置]` | 从底部插入 |
| `Marker_FaceUp` / `Marker_FaceDown` | 把当前目标放到这张卡下作标记 |
| `MarkerTargetsUnderSavedTarget_FaceUp` / `_FaceDown` | 把当前目标放到保存目标的第一张下作标记 |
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
| `Peek [区域] [N]` | 看顶 N 张，移到 ScryArea，成为目标 |
| `PeekTop [区域]` | 看顶 1 张，移到 ScryArea，成为目标 |
| `PeekBottom [区域] [N]` | 看底 N 张 |
| `EndPeek` | 把 ScryArea 剩余的卡按原顺序放回卡组顶 |
| `RevealUpTo [区域] [N]` | 公开顶 N 张，成为目标 |
| `RevealExactly [区域] [N]` | 公开正好 N 张 |
| `Reveal` | 把目标暂时移到公开区再放回原位 |
| `RevealTargets` | 把目标逐张移到公开区并**不再放回**（用于加入手牌前） |
| `Reorder` | 打开窗口调整目标顺序 |
| `OpponentReorder` | 对手调整 |
| `PutTheRestIntoTheWaitingRoom` | 把 ScryArea 剩余的所有卡送休息室 |
| `PutTheRestInToTheWaitingRoom` | 同上（旧拼写，仍可工作） |
| `Mill [N]` | 把自己卡组顶 N 张送休息室，并成为目标 |
| `MillOpponent [N]` | 对手版本 |
| `MillBottom [N]` / `MillOpponentBottom [N]` | 从底部送 |
| `MillUpTo [区域] [N]` | 从指定区域顶送最多 N 张 |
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
| `GainSpecialEffect [效果]` | 获得特殊效果（见 8.8） |
| `GainEffect { ... }` | 目标获得 `{}` 中定义的完整效果（到回合结束） |
| `GainEffectUntil [时机] { ... }` | 获得效果直到指定时机；多个时机用竖线分隔 |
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
| `UntilEndOfOpponentsTurn` | 让下一条持续到回合结束的修改延长到对手回合结束 |
| `ScheduleEffect [时机] { Effect: { ... } }` | 在下次该时机发生一次性效果；即使这张卡离场也生效 |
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
| 第 1 个 | `True` = 必须放在空格；`False` = 可以放在已有角色的格（替换） |
| 第 2 个 | `True` = 允许前列中央 |
| 第 3 个 | `True` = 允许后列 |
| 第 4 个 | `True` = 以横置状态放置；`False` = 竖置 |

常见组合：

```text
// 从休息室放到任意位置（可替换），竖置
PlaceOnStage False True True False

// 放到前列空格，竖置
PlaceOnStage True True False False

// 放到任意位置，横置（待机潮）
PlaceOnStage False True True True
```

> 如果引擎版本不同，先跑一张测试卡确认。

### 8.8 常用 `GainSpecialEffect` 标志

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
| `CannotUseEvents` | 不能使用事件卡 |
| `CannotUseBackup` | 不能使用助太刀 |
| `NoBackupInBattle` | 战斗中不能用助太刀 |
| `NoEventsOnAttack` | 攻击时不能用事件 |
| `CannotBeReversed` | 不会被倒置 |
| `CannotBeReversedByCost0` | 不会被费用 0 的卡倒置 |
| `FreeSideAttack` | 侧面攻击不减魂 |
| `IgnoreColorRequirement` | 无视颜色条件 |
| `ReceiveNoDamageFromAutoEffects` | 不受自动效果伤害 |
| `DoubleTrigger` | 触发步骤执行 2 次触发检查 |
| `GreatPerformance` | 大活躍（引擎特殊处理） |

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

> 永续效果里的 `TargetLocation` 只用于计数；不能真正移动卡。`If` 会对每个受影响卡分别测试。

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
- 宏定义在 `CommonEffects(汉化).txt`，格式为：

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

### 10.2 这两份卡表用到的宏（65 个）

| 宏 | 用途 |
|---|---|
| `*500Assist` / `*1000Assist` / `*2000Assist` | 应援 +500/+1000/+2000 |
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
| `*OptionalHeal` | 可以把时钟顶 1 张送休息室 |
| `*OptionalBurn(AMOUNT)` | 可以给对手 AMOUNT 伤害 |
| `*OptionalBlindStock` | 可以把卡组顶 1 张放入库存 |
| `*Healer` | 登场时可以把时钟顶 1 张送休息室 |
| `*StockHealer` | 登场时弃 1 手牌，把时钟顶 1 张放库存 |
| `*Check4Add1(TRAITLIST)` | 看顶 4，选 1 张特征卡加入手牌，其余进休息室 |
| `*Check4Add1Level1OrHigher` | 看顶 4，选 1 张等级 1 以上卡加入手牌 |
| `*CheckAndAdd(NUMBER)` | 看顶 NUMBER，选 1 张加入手牌，其余进休息室 |
| `*Act1RestSelfCheck3Add1Brainstorm` | 起动集中：翻 4，每张高潮看顶 3 选 1 |
| `*Act1RestSelfSalvageBrainstorm(TRAITLIST)` | 起动集中：每张高潮从休息室回收 1 张特征卡 |
| `*Act1RestSelfDrawBrainstorm5` | 起动集中：翻 5，每张高潮抽 1 |
| `*DropSearch(TRAITLIST)` | 登场时支付 1 库存 + 弃 1，检索 1 张特征卡 |
| `*BondDiscard(CARDNAME)` | 登场时弃 1，回收休息室指定卡名 |
| `*MemoryBackup` | 助太刀使用后，战斗中的角色获得“战斗对手倒置时送对手回忆区” |
| `*HandEncore` | 再演：弃 1 张角色卡 |
| `*ClockEncore` | 再演：卡组顶 1 张进时钟 |
| `*GiveAllOpponentsEncore2` | 对手所有角色获得再演 2 |
| `*PutCardFromWaitingRoomIntoStock(REQUIREMENT)` | 从休息室选 1 张满足条件的卡进库存 |
| `*CannotBeReversedByCost0` | 不会被费用 0 的卡倒置 |
| `*ClimaxExchange` | 登场时支付 1 + 弃 1 高潮，回收休息室 1 张高潮 |
| `*ChooseCardsToPutIntoWaitingRoomReturnTheRestInAnyOrder(MIN,MAX)` | 选 MIN～MAX 张进休息室，其余按任意顺序放回卡组顶 |
| `*OnAttackCheck2ChooseTrigger` | 攻击时看顶 2，选 1 张放回卡组顶，其余进休息室 |
| `*OnPlayFlicker` | 登场时选对手 1 个角色，思出后再放回舞台 |
| `*OnAttackPay1ToDoubleTrigger` | 攻击时支付 1，本次攻击执行 2 次触发检查 |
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
| `*YellowLevel0Bomb` | 倒置时，战斗对手等级 0 以下则放到对手库存顶，然后把对手库存底 1 张送休息室 |
| `*GreenLevel0Bomb` | 倒置时，战斗对手等级 0 以下则把对手时钟顶 1 张送休息室，然后把战斗对手放到对手时钟顶 |
| `*GreenCost0Bomb` | 倒置时，战斗对手费用 0 以下则把对手时钟顶 1 张送休息室，然后把战斗对手放到对手时钟顶 |
| `*GreenEarlyPlayBomb` | 倒置时，战斗对手等级高于对手等级则把对手时钟顶 1 张送休息室，然后把战斗对手放到对手时钟顶 |
| `*BlueCost0Bomb` | 倒置时，战斗对手费用 0 以下则送卡组底 |

> 完整宏列表见 `CommonEffects(汉化).txt` 的 `Define:` 行；这里只列两份卡表用到的。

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

效果：

```text
Auto: OnAttack
{
    If Climax いけないボーダーライン
    {
        ...
    }
}
```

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

### 12.17 替换（Change）

```text
Act: SendSelf WaitingRoom
{
    SearchLocationForTargets WaitingRoom 1 1 NameEquals <卡名>
    Change
}
```

### 12.18 绊 / 共鸣

```text
Auto: OnPlayedNormally
{
    PayCost Discard 1 Any
    {
        Bond <卡名>
    }
}
```

```text
Auto: StartOpponentAttackPhase
{
    PayCost Resonate <卡名>
    {
        ...
    }
}
```

### 12.19 标记

```text
Auto: OnPlay
{
    SearchLocationForTargets WaitingRoom 0 1 NameEquals <卡名>
    Marker_FaceUp
}
```

使用标记：

```text
TargetSelf
TargetLocation Marker
NarrowTargets NameEquals <卡名>
PlaceOnStage False True True False
```

### 12.20 记忆

```text
Auto: StartClimaxPhase
{
    ...
}
InMemory
```

### 12.21 延迟效果

```text
ScheduleEffect StartDrawPhase
{
    Effect:
    {
        ...
    }
}
```

### 12.22 多选一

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

### 12.23 可选抽 / 回血 / 伤害

```text
*OptionalDraw
*OptionalHeal
*OptionalBurn(3)
```

### 12.24 随机弃对手手牌

```text
TargetLocation OpponentHand
ChooseRandomTarget
MoveCard OpponentMemory
```

### 12.25 持续到对手回合结束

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
- [ ] `Text` 放在对应效果之后；`EffectText` 用于不显示在预览的文本。
- [ ] 宏参数数量正确；卡名中的逗号写成 `\,`；特征列表用 `|`。
- [ ] 没有使用已弃用的 `ChooseCharacter` / `ChooseCharacters` / `ChooseCard` / `IfThatCard`（新代码）。
- [ ] `InMemory` / `Alarm` / `InWaitingRoom` / `InLevel` / `InHand` 放在对应效果之后。
- [ ] `Quick` / `Slow` / `Instant`、`TimesPerTurn` / `UsesPerTurn` 放在对应效果之后。
- [ ] `UntilEndOfOpponentsTurn` 放在它要修改的动作之前。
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
- 本地宏定义：`CommonEffects(汉化).txt`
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
| `all_cards[0].id` | 卡号（第一个 ID） |
| `all_cards[1..]` | 可选：用 `Clone` 或 `Image` 生成异画 |
| `name` | `Name`（以 JSON 为准；注意与旧 CardData 的差异） |
| `color` 黄色/红色/蓝色/绿色 | `Color Y/R/B/G` |
| `level` / `cost` / `power` / `soul` | 同名字段；`"-"` 省略 |
| `trait` 数组 / `"-"` | `Trait1` / `Trait2` / `Trait3`；`【LINK】` 时补 `Trait1 Link` |
| `trigger_soul_count`（角色） | `1` → `Trigger Soul`；`0` → 省略 |
| `trigger_soul_count`（高潮） | 不直接映射；按 `effect` 里的图标决定宏 |
| `effect` 的 `<br>` | 分句，逐条翻译成效果块 |
| `effect` 的 `<img ...>` | 按 19.3 映射为高潮宏/触发图标 |
| `【LINK】` | `Trait1 Link` + `Text` |
| `【CX联动】` | 卡头 `Combo 高潮名` + `If Climax 高潮名` |
| `【反击】` | 事件卡头 `Counter` |
| `助太刀N 等级M` | `Backup N` 或 `Act_Backup` + `ActivationRequirement Compare MyLevel M OrMore` |
| `记忆` | `Memory` 条件 / `InMemory` 标志 |
| `经验` | `Experience` 比较值 |

### 19.3 高潮图标映射

| JSON 图标 | CyberWS 写法 |
|---|---|
| `choice` | `*ChoiceClimax` |
| `standby` | `*StandbyClimax` |
| `salvage` | `*DoorClimax`（效果与门潮一致） |
| `soul` + `trigger_soul_count=2` | `*2SoulClimax` |
| `gate` / `book` / `bar` / `bag` / `shot` / `wind` | 对应的 `*GateClimax` / `*BookClimax` / ... |

注意：

- `standby` 高潮即使 `trigger_soul_count=1`，也不要额外写 `Trigger Soul`；`*StandbyClimax` 已经定义触发。
- `salvage` 不是 CyberWS 的触发名；它对应 CyberWS 的 `Door`。
- 没有图标的 `trigger_soul_count=2` 通常是 `*2SoulClimax`。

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
- `all_cards` 的异画 ID 是否要生成，取决于目标卡库；不需要就只取第一个 ID。

### 19.7 样例

6 张卡的实际转换样例：

`assets/mde-se45_from_json_sample.txt`（本 skill 内）

它覆盖了：普通自动 + 宏、纯宏卡、事件卡、`*ClimaxExchange`、`*StandbyClimax`、`*2SoulClimax`。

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
10. 不确定的卡面机制，优先查 CommonEffects(汉化).txt 和同类卡，不要臆造命令。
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
