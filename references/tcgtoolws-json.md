# TCGToolWS JSON → CyberWS CardData 映射

## 1. 数据来源

仓库：`https://github.com/U-CLIMAX/TCGToolWS`
目录：`data/card-data/*.json`
示例（TCGToolWS 仓库内）：`data/card-data/mde-se45.json`

示例卡数：60（50 角色 + 3 事件 + 7 高潮）。现有 CyberWS `MDE/SE45` 为 63 张，多出 P01/P02/P03 三张 promo。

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
| `all_cards[0].id` | 卡号 |
| `all_cards[1..]` | 可选：`Clone` 或 `Image` 生成异画 |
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
| `【CX联动】` | `Combo 高潮名` + `If Climax 高潮名` |
| `【反击】` | 事件卡头 `Counter` |
| `助太刀N 等级M` | `Backup N` 或 `Act_Backup` + `ActivationRequirement Compare MyLevel M OrMore` |
| `记忆` | `Memory` 条件 / `InMemory` 标志 |
| `经验` | `Experience` 比较值 |
| `思出` | `MoveCard Memory` / `Memory` 区域 |

## 4. 高潮图标映射

JSON 的 `<img src="/effect-icons/X.webp">`：

| 图标 | CyberWS 写法 | 说明 |
|---|---|---|
| `choice` | `*ChoiceClimax` | 选择潮 |
| `standby` | `*StandbyClimax` | 待机潮 |
| `salvage` | `*DoorClimax` | 效果对应门潮（休息室角色回手） |
| `soul` + `trigger_soul_count=2` | `*2SoulClimax` | 双魂潮 |
| `gate` | `*GateClimax` | 门潮（回收高潮） |
| `book` | `*BookClimax` | 书潮（抽 1） |
| `bar` | `*BarClimax` | 宝潮（回手 + 库存） |
| `bag` | `*BagClimax` | 袋潮（库存） |
| `shot` | `*ShotClimax` | 射击潮 |
| `wind` | `*WindClimax` | 风潮（弹回） |

注意：

- `standby` 高潮即使 `trigger_soul_count=1`，也不要额外写 `Trigger Soul`；`*StandbyClimax` 已定义触发。
- `salvage` 不是 CyberWS 的触发名，它对应 `Door`。
- 没有图标、`trigger_soul_count=2` 通常是 `*2SoulClimax`。
- 有图标时，以图标为准，不要只看 `trigger_soul_count`。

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
  -> 与现有 CardData 对照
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
- 复杂目标链/重复/延迟/多选一。
- 卡名/效果与旧 CardData 的冲突裁决。
- `Army`、`DeckLimit`、`SharedDeckLimit` 等 JSON 没有的字段。
- 异画 ID 是否生成。
