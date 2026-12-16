# CommonEffects 宏索引

由 `assets/CommonEffects.txt`（引擎随附宏库）自动生成，共 239 个 `Define:`。参数取自 `Define: 宏名(参数)` 头；概要取自宏内嵌 `Text`。使用前仍应 `grep -n -A 20 "^Define: 宏名" assets/CommonEffects.txt` 核对完整定义与文本。

| 宏 | 参数 | 概要 | 内含时机 |
|---|---|---|---|
| `*Healer` |  | 【自】此卡从手牌登场时，你可以将自己时计区上方1枚卡送入控室。 | Auto |
| `*500Assist` |  | 【永】 ASSIST 应援 此卡前列的你的角色力量+500。 | Cont |
| `*1000Assist` |  | 【永】 ASSIST 应援 此卡前列的你的角色力量+1000。 | Cont |
| `*1500Assist` |  | 【永】 ASSIST 应援 此卡前列的你的角色力量+1500。 | Cont |
| `*2000Assist` |  | 【永】 ASSIST 应援 此卡前列的你的角色力量+2000。 | Cont |
| `*MyTurn1000Assist` |  | 【永】 ASSIST 应援 你的回合中，此卡前列的你的角色力量+1000。 | Cont |
| `*LevelAssist` |  | 【永】 ASSIST 应援 此卡前列的你的角色力量+X。X 等于那个角色的等级*500. | Cont |
| `*Level0Assist` |  | 【永】 ASSIST 应援 此卡前列的你的0级以下的角色力量+1000。 | Cont |
| `*RedLevel0Bomb` |  | 【自】此卡倒置时，如果战斗对手的等级在0级以下，你可以将那个角色倒置。 | Auto |
| `*RedLevel1Bomb` |  | 【自】此卡倒置时，如果战斗对手的等级在1级以下，你可以将那个角色倒置。 | Auto |
| `*RedLevel2Bomb` |  | 【自】此卡倒置时，如果战斗对手的等级在2级以下，你可以将那个角色倒置。 | Auto |
| `*RedCost0Bomb` |  | 【自】此卡倒置时，如果战斗对手的费用在0费以下，你可以将那个角色倒置。 | Auto |
| `*RedEarlyPlayBomb` |  | 【自】此卡倒置时，如果战斗对手的等级大于对方玩家等级，你可以将那个角色倒置。 | Auto |
| `*BlueLevel0Bomb` |  | 【自】此卡倒置时，如果战斗对手的等级在0级以下，你可以将那个角色放到对方卡组底。 | Auto |
| `*BlueLevel1Bomb` |  | 【自】此卡倒置时，如果战斗对手的等级在1级以下，你可以将那个角色放到对方卡组底。 | Auto |
| `*BlueLevel2Bomb` |  | 【自】此卡倒置时，如果战斗对手的等级在2级以下，你可以将那个角色放到对方卡组底。 | Auto |
| `*BlueCost0Bomb` |  | 【自】此卡倒置时，如果战斗对手的费用在0费以下，你可以将那个角色放到对方卡组底。 | Auto |
| `*BlueEarlyPlayBomb` |  | 【自】此卡倒置时，如果战斗对手的等级大于对方玩家等级，你可以将那个角色放到对方卡组底。 | Auto |
| `*YellowLevel0Bomb` |  | 【自】此卡倒置时，如果战斗对手的等级在0级以下，你可以将那个角色放到对方库存区上方，这样做的话，将对方库… | Auto |
| `*YellowLevel1Bomb` |  | 【自】此卡倒置时，如果战斗对手的等级在1级以下，你可以将那个角色放到对方库存区上方，这样做的话，将对方库… | Auto |
| `*YellowLevel2Bomb` |  | 【自】此卡倒置时，如果战斗对手的等级在2级以下，你可以将那个角色放到对方库存区上方，这样做的话，将对方库… | Auto |
| `*YellowCost0Bomb` |  | 【自】此卡倒置时，如果战斗对手的费用在0费以下，你可以将那个角色放到对方库存区上方，这样做的话，将对方库… | Auto |
| `*YellowEarlyPlayBomb` |  | 【自】此卡倒置时，如果战斗对手的等级大于对方玩家等级，你可以将那个角色放到对方库存区上方，这样做的话，将… | Auto |
| `*GreenLevel0Bomb` |  | 【自】此卡倒置时，如果战斗对手的等级在0级以下，你可以将对方时计区上方1枚卡送入对方控室，这样做的话，将… | Auto |
| `*GreenLevel1Bomb` |  | 【自】此卡倒置时，如果战斗对手的等级在1级以下，你可以将对方时计区上方1枚卡送入对方控室，这样做的话，将… | Auto |
| `*GreenLevel2Bomb` |  | 【自】此卡倒置时，如果战斗对手的等级在2级以下，你可以将对方时计区上方1枚卡送入对方控室，这样做的话，将… | Auto |
| `*GreenCost0Bomb` |  | 【自】此卡倒置时，如果战斗对手的费用在0费以下，你可以将对方时计区上方1枚卡送入对方控室，这样做的话，将… | Auto |
| `*GreenEarlyPlayBomb` |  | 【自】此卡倒置时，如果战斗对手的等级大于对方玩家等级，你可以将对方时计区上方1枚卡送入对方控室，这样做的… | Auto |
| `*HandEncore` |  | 【自】 ENCORE 再演 [将手牌1枚角色卡送入控室] | Auto |
| `*HandEncoreTrait` | `TRAITLIST` | 【自】 ENCORE 再演 [将手牌1枚 $TRAITLIST 的角色卡送入控室] | Auto |
| `*ClockEncore` |  | 【自】 ENCORE 再演 [将自己卡组上方1枚卡放入时计区] | Auto |
| `*Scry_Bottom` |  |  | — |
| `*ScryToBottom` |  |  | — |
| `*Scry` |  |  | — |
| `*ScryOnPlay` |  | 【自】此卡从手牌登场时，你检视自己卡组上方1枚卡，将那张卡放在卡组顶或送入控室。 | Auto |
| `*OnPlayScry` |  | 【自】此卡从手牌登场时，你检视自己卡组上方1枚卡，将那张卡放在卡组顶或送入控室。 | Auto |
| `*ScryToBottomOnPlay` |  | 【自】此卡从手牌登场时，你检视自己卡组上方1枚卡，将那张卡放在卡组顶或卡组底。 | Auto |
| `*OnPlayScryToBottom` |  | 【自】此卡从手牌登场时，你检视自己卡组上方1枚卡，将那张卡放在卡组顶或卡组底。 | Auto |
| `*DrawClimax` |  | 【自】此卡从手牌放到CX区时，抽1枚卡，选择1个你的角色，直到回合结束，力量 +2000，魂值 +1。 | Auto |
| `*OldStockSoulClimax` |  | 【自】此卡从手牌放到CX区时，将自己卡组上方1枚卡放到库存区，这个回合，你所有的角色魂值 +1 。 | Auto |
| `*OldStockSoul` |  | 【自】此卡从手牌放到CX区时，将自己卡组上方1枚卡放到库存区，这个回合，你所有的角色魂值 +1 。 | Auto |
| `*RedStockSoul` |  | 【自】此卡从手牌放到CX区时，选择你控室最多1枚红色的卡放到库存区，这个回合，你所有的角色魂值 +1 。 | Auto |
| `*YellowStockSoul` |  | 【自】此卡从手牌放到CX区时，选择你控室最多1枚黄色的卡放到库存区，这个回合，你所有的角色魂值 +1 。 | Auto |
| `*BlueStockSoul` |  | 【自】此卡从手牌放到CX区时，选择你控室最多1枚蓝色的卡放到库存区，这个回合，你所有的角色魂值 +1 。 | Auto |
| `*GreenStockSoul` |  | 【自】此卡从手牌放到CX区时，选择你控室最多1枚绿色的卡放到库存区，这个回合，你所有的角色魂值 +1 。 | Auto |
| `*2SoulClimax` |  | 【永】你所有的角色魂值 +2 。 | Cont |
| `*1K1Climax` |  | 【永】你所有的角色力量 +1000，魂值 +1 。 | Cont |
| `*BookClimax` |  | 此卡被触发时，抽最多1枚卡。 | Cont |
| `*GateClimax` |  | 此卡被触发时，选择你控室最多1枚CX卡，返回手牌。 | Cont |
| `*BagClimax` |  | 此卡被触发时，你可以将自己卡组上方1枚卡放到库存区。 | Cont |
| `*BarClimax` |  | 此卡被触发时，你将此卡返回手牌。你可以将自己卡组上方1枚卡放到库存区。 | Cont |
| `*ShotClimax` |  | 此卡被触发时，本回合中，现在的攻击角色的下一次伤害被取消时，给对手1点伤害。 | Cont |
| `*WindClimax` |  | 此卡被触发时，选择最多1个对方的角色，返回对方手牌。 | Cont |
| `*DoorClimax` |  | 此卡被触发时，选择你控室最多1个角色，返回手牌。 | Cont |
| `*StandbyClimax` |  | Standby: 此卡被触发时，选择你控室最多1张等级在自己玩家等级+1以下的角色卡，横置放到舞台任意位… | Auto |
| `*ChoiceClimax` |  | 此卡被触发时，选择你控室最多1张触发标记有魂标的角色卡返回手牌或放到库存区。 | Cont |
| `*Draw3SoulClimax` |  | 【自】此卡从手牌放到CX区时，抽1枚卡，选择1个你的角色，这个回合，魂值 +3 。 | Auto |
| `*2K1Climax` |  | 【自】此卡从手牌放到CX区时，选择最多2个你的角色，这个回合，力量 +2000 ，魂值 +1 。 | Auto |
| `*2K2Climax` | `COLOR` | 【自】此卡从手牌放到CX区时，选择最多2个你 COLOR 的角色，这个回合，力量 +2000 ，魂值 +… | Auto |
| `*3K1Climax` | `COLOR` | 【自】此卡从手牌放到CX区时，选择最多2个你 COLOR 的角色，这个回合，力量 +3000 ，魂值 +… | Auto |
| `*LightBulbClimax` | `COLOR` | 【永】你所有角色攻击力+1000，灵魂值+1 | Cont |
| `*TelescopeClimax` | `COLOR` | 【永】你所有角色攻击力+1000，灵魂值+1。 | Cont |
| `*FocusClimax` |  | 此卡被触发时，选择你控室最多1个事件或0费以下的角色，返回手牌。 | Cont |
| `*ContForEachOtherTrait` | `POWER,LIST_TRAIT` | 【永】你其他的 $LIST_TRAIT 的角色每有1个，此卡力量 +POWER 。 | Cont |
| `*GainPowerForEachOther` | `POWER,LIST_TRAIT` | 【永】你其他的 $LIST_TRAIT 的角色每有1个，此卡力量 +POWER 。 | Cont |
| `*ClimaxPhaseCheckTopRestIfClimax` |  | 【自】你的CX阶段开始时，公开你卡组上方1枚卡，如果公开的卡是CX卡，此卡横置。 | Auto |
| `*ClimaxPhaseCheckTopTributeOtherIfClimax` |  | 【自】你的CX阶段开始时，公开你卡组上方1枚卡，如果那张卡是CX卡，选择你其他的1个角色，送入控室。 | Auto |
| `*OnPlayCheckTopRestIfClimax` |  | 【自】此卡从手牌登场时，公开你卡组上方1枚卡，如果那张卡是CX卡，横置此卡。 | Auto |
| `*Bond1` | `CARDNAME` | 【自】 BOND/ 绊「CARDNAME」 [(1)] (此卡打出登场时，你可以支付费用。支付的话，选择… | Auto |
| `*BondClock` | `CARDNAME` | 【自】 BOND/ 绊「CARDNAME」 [将卡组上方1枚卡放到时计区] (此卡打出登场时，你可以支付… | Auto |
| `*BondDiscard` | `CARDNAME` | 【自】 BOND/ 绊「CARDNAME」 [手牌1枚卡送入控室] (此卡打出登场时，你可以支付费用。支… | Auto |
| `*Revenge` | `POWER` | 【自】你其他的角色发生倒置时，选择1个你的角色，本回合内，力量 +POWER 。 | Auto |
| `*RevengeTrait` | `POWER,TRAITLIST` | 【自】你其他的角色发生倒置时，选择1个你的 $TRAITLIST 的角色，本回合内，力量 +POWER … | Auto |
| `*PowerInMiddle` | `POWER` | 【永】如果此卡在你的前列中央位置，此卡力量 +POWER 。 | Cont |
| `*ChangeWaitingRoom` | `TARGETNAME` |  | — |
| `*DropSearch` | `TRAITLIST` | 【自】[(1) 将手牌1枚卡送入控室] 此卡从手牌登场时，你可以支付费用。支付的话，检索你的卡组，选择最… | Auto |
| `*OptionalDraw` |  |  | — |
| `*OptionalDrawDiscard` |  |  | — |
| `*ScryWhenAttacked` |  | 【自】此卡被正面攻击时，检视你卡组上方1枚卡，将那张卡放回卡组上方或送入控室。 | Auto |
| `*GivePowerOnAct` | `POWER,TIMESPERTURN` | 【自】这个能力一回合触发 TIMESPERTURN 次。你使用【起】效果时，选择1个你的角色，本回合内，… | Auto |
| `*OnActGivePower` | `POWER,TIMESPERTURN` | 【自】这个能力一回合触发 TIMESPERTURN 次。你使用【起】效果时，选择1个你的角色，本回合内，… | Auto |
| `*SearchDeckToPlaceOnStage` | `REQUIREMENT, RESTED` |  | — |
| `*PowerOnMyTurn` | `POWER` | 【永】你的回合内，此卡力量 +POWER 。 | Cont |
| `*GiveOthersPowerOnMyTurn` | `POWER` | 【永】你的回合内，你所有其他的角色力量 +POWER 。 | Cont |
| `*MoveOtherToBackstageOnReverse` |  | 【自】此卡的战斗对手发生倒置时，选择1个你其他的角色，横置并移动至后列。 | Auto |
| `*MoveOtherWithTraitToBackstageOnReverse` | `TRAITLIST` | 【自】此卡的战斗对手发生倒置时，选择1个你其他的 $TRAITLIST 角色，横置并移动至后列。 | Auto |
| `*CleanCut` | `TRAITLIST` | 【自】此卡的战斗对手发生倒置时，选择1个你其他的 $TRAITLIST 角色，横置并移动至后列。 | Auto |
| `*OptionalBlindStock` |  |  | — |
| `*DrawBrainstorm` |  |  | — |
| `*Act1RestSelfDrawBrainstorm` |  | 【起】 BRAINSTORM 集中[(1) 横置此卡] 将你卡组上方4枚卡翻入控室，其中每有1枚CX卡，… | Act |
| `*ShuffleOpponentClimax` |  |  | — |
| `*ShuffleOpponentClimax_Required` |  |  | — |
| `*Check5Add1` | `TRAITLIST` |  | — |
| `*Check4Add1` | `TRAITLIST` |  | — |
| `*Check3Add1` | `TRAITLIST` |  | — |
| `*Check2Add1` | `TRAITLIST` |  | — |
| `*Check4Add1Level1OrHigher` |  |  | — |
| `*WhenOtherAttackedSacrificeToGivePower` | `POWER, TRAITLIST` | 【自】[将此卡送入控室] 你其他的 $TRAITLIST 角色被正面攻击时，你可以支付费用。支付的话，本… | Auto |
| `*OnOtherAttackedSacrificeToGivePower` | `POWER, TRAITLIST` | 【自】[将此卡送入控室] 你其他的 $TRAITLIST 角色被正面攻击时，你可以支付费用。支付的话，本… | Auto |
| `*Saboutage` |  |  | — |
| `*GivePowerOnClimaxPlay` | `POWER` | 【自】CX卡被放到你的CX区时，选择1个你的角色，本回合内，力量 +POWER 。 | Auto |
| `*OnClimaxPlayGivePower` | `POWER` | 【自】CX卡被放到你的CX区时，选择1个你的角色，本回合内，力量 +POWER 。 | Auto |
| `*FreeRunner` |  | 【自】对方战斗阶段开始时，你可以将此卡移动至前列没有角色的位置。 | Auto |
| `*RunInFrontOfCharacter` |  | 【自】对方战斗阶段开始时，你可以将此卡移动至你前列没有角色，正对位有角色的位置。 | Auto |
| `*RunToCenter` |  | 【自】对方战斗阶段开始时，你可以将此卡移动至前列中央没有角色的位置。 | Auto |
| `*CannotSideAttack` |  | 【永】此卡不能侧面攻击。 | Cont |
| `*GainPowerForEachOther` | `POWER,TRAITLIST` | 【永】你每有1个其他的 $TRAITLIST 角色，此卡力量 +POWER 。 | Cont |
| `*Act1Rest2SearchBrainstorm` | `TRAITLIST` | 【起】 BRAINSTORM 集中[(1) 横置2个角色] 将你卡组上方4枚卡翻入控室，其中每有1枚CX… | Act |
| `*Act1RestSelfSearchBrainstorm` | `TRAITLIST` | 【起】 BRAINSTORM 集中[(1) 横置此卡] 将你卡组上方4枚卡翻入控室，其中每有1枚CX卡，… | Act |
| `*Act1SearchBrainstorm` | `TRAITLIST` | 【起】 BRAINSTORM 集中[(1)] 将你卡组上方4枚卡翻入控室，其中每有1枚CX卡，执行1次下… | Act |
| `*OnPlayMillGainPowerForEach` | `NUMBER,POWER,TRAITLIST` | 【自】此卡从手牌登场时，将卡组上方 NUMBER 枚卡送入控室，本回合内，此卡力量 +X 。 X 等于那… | Auto |
| `*Act1Rest2SalvageBrainstorm` | `TRAITLIST` | 【起】 BRAINSTORM 集中[(1) 横置2个你的角色] 将你卡组上方4枚卡翻入控室，其中每有1枚… | Act |
| `*Act1RestSelfSalvageBrainstorm` | `TRAITLIST` | 【起】 BRAINSTORM 集中[(1) 横置此卡] 将你卡组上方4枚卡翻入控室，其中每有1枚CX卡，… | Act |
| `*Give4000PowerAtStartOfOpponentsTurn` |  | 【自】对方抽牌阶段开始时，如果此卡在你的前列，选择1个你的角色，本回合内，那个角色力量 +4000 。 | Auto |
| `*OnSentDiscard1Check4` | `TRAITLIST` | 【自】[将手牌1枚卡送入控室] 此卡从舞台送入控室时，你可以支付费用。支付的话，检视你卡组上方最多4枚卡… | Auto |
| `*Act1Rest2BurnBrainstorm` |  | 【起】 BRAINSTORM 集中[(1) 横置2个你的角色] 将你卡组上方4枚卡翻入控室，给予对方 X… | Act |
| `*EarlyPlay4OrMore` | `TRAITLIST` | 【永】如果你的 $TRAITLIST 角色的数量在4个以上，手牌中的此卡等级 -1. | Cont |
| `*EarlyPlay2OrLessClimax` |  | 【永】如果你控室的CX卡数量在2枚以下，手牌中的此卡等级 -1 。 | Cont |
| `*Act1RestSelfReviveBrainstorm` |  | 【起】 BRAINSTORM 集中[(1) 横置此卡] 将你卡组上方4枚卡翻入控室，其中每有1枚CX卡，… | Act |
| `*OnPlayMill2RestIfClimax` |  | 【自】此卡从手牌登场时，将卡组上方2枚卡送入控室，如果其中有CX卡，横置此卡。 | Auto |
| `*CannotAttackHigherLevel` |  | 【永】如果此卡正对位的角色的等级比此卡高，此卡不能正面攻击。 | Cont |
| `*Level3Assist` |  | 【永】 ASSIST 应援 应援 此卡前面的你的等级在3级以上的角色，力量 +2000 。 | Cont |
| `*NoEncoreIfReversed` |  | 【自】此卡发生倒置时，本回合内，你不能使用『【自】 再演』（规则中的『【自】 再演 ［(3)］』也不能使… | Auto |
| `*GivePowerOnPlay` | `POWER, TRAITLIST` | 【自】此卡从手牌登场时，选择1个你的 $TRAITLIST 角色，本回合内，那个角色力量 +POWER | Auto |
| `*OnPlayGivePower` | `POWER, TRAITLIST` | 【自】此卡从手牌登场时，选择1个你的 $TRAITLIST 角色，本回合内，那个角色力量 +POWER | Auto |
| `*GivePowerToOtherOnPlay` | `POWER, TRAITLIST` | 【自】此卡从手牌登场时，选择1个你其他的 $TRAITLIST 角色，本回合内，那个角色力量 +POWE… | Auto |
| `*OnPlayGiveOtherPower` | `POWER, TRAITLIST` | 【自】此卡从手牌登场时，选择1个你其他的 $TRAITLIST 角色，本回合内，那个角色力量 +POWE… | Auto |
| `*OnAttackGainPowerForEachOther` | `POWER,TRAITLIST` | 【自】此卡攻击时，本回合内，此卡力量 +X 。 X 等于你其他 $TRAITLIST 角色的数量乘 PO… | Auto |
| `*OnAttackGivePowerForEachOther` | `POWER,TRAITLIST` | 【自】此卡攻击时，选择1个你其他的 $TRAITLIST 角色，本回合内，那个角色力量 +X 。 X 等… | Auto |
| `*CheckTopXOfOpponentDeckSendAny` | `NUMBER` |  | — |
| `*OnPlayTradeClimaxForCharacter` | `TRAITLIST` | 【自】[手牌1枚CX卡送入控室] 此卡从手牌登场时，你可以支付费用。支付的话，选择自己控室1个 $TRA… | Auto |
| `*SendEarlyPlayToWaitingRoom` |  |  | — |
| `*BottomDeckEarlyPlay` |  |  | — |
| `*OnPlayMill2GainPowerForEachCharacter` | `POWER,TRAITLIST` | 【自】此卡从手牌登场时，将卡组上方2枚卡送入控室，本回合内，此卡力量 +X 。 X 等于那些卡中 $TR… | Auto |
| `*OnPlayChooseMarker` | `NAME` | 【自】此卡从手牌登场时，你可以选择自己控室1个「NAME」， 将那张卡作为标识物里侧表示放在此卡的下方。 | Auto |
| `*OnPlayChooseMarker_FaceUp` | `NAME` | 【自】此卡从手牌登场时，你可以选择自己控室1个「NAME」， 将那张卡作为标识物表侧表示放在此卡的下方。 | Auto |
| `*GainPowerOnPlay` | `POWER` | 【自】此卡从手牌登场时，本回合内，此卡力量 +POWER 。 | Auto |
| `*OnPlayGainPower` | `POWER` | 【自】此卡从手牌登场时，本回合内，此卡力量 +POWER 。 | Auto |
| `*OthersCannotSideAttack` |  | 【永】此卡不能侧面攻击。 | Cont |
| `*PlayCharacterFromHand` | `REQUIREMENT` |  | — |
| `*OnAttackPay1ToDoubleTrigger` |  | 【自】[(1)] 此卡攻击时，你可以支付费用。支付的话，本次战斗，判定步骤中执行2次判定。 | Auto |
| `*OnAttackCheck2ChooseTrigger` |  | 【自】此卡攻击时，检视你卡组上方最多2枚卡，选择其中1枚卡，放回卡组上方，剩余的卡送入控室。 | Auto |
| `*OnAttackMill1PutLevel0OnField` |  | 【自】此卡攻击时，如果你其他的角色数量在1枚以下，你可以将卡组上方1枚卡送入控室，如果那张卡是等级0以下… | Auto |
| `*OnAttackMill1PutLevel0OnStage` |  | 【自】此卡攻击时，如果你其他的角色数量在1枚以下，你可以将卡组上方1枚卡送入控室，如果那张卡是等级0以下… | Auto |
| `*OnAttackMill1PutLevel0OnStageWithNoBackStage` |  | 【自】此卡攻击时，如果你后列没有角色，你可以将卡组上方1枚卡送入控室，如果那张卡是等级0以下的角色，将那… | Auto |
| `*OnPlayDraw2Discard1` |  | 【自】此卡从手牌登场时，抽最多2枚卡，选择你手牌1枚卡，送入控室。 | Auto |
| `*OnPlayCheckX` | `TRAITLIST` | 【自】此卡从手牌登场时，检视你卡组上方最多 X 枚卡，选择其中最多1枚卡，加入手牌，剩余的卡送入控室。 … | Auto |
| `*OnPlayCheck3` |  | 【自】此卡从手牌登场时，检视你卡组上方最多3枚卡，选择其中最多1枚卡，加入手牌，剩余的卡送入控室。 | Auto |
| `*RockPaperScissors` |  |  | — |
| `*Act1RestSelfClockBrainstorm` |  | 【起】 BRAINSTORM 集中[(1) 横置此卡] 将你卡组上方4枚卡翻入控室，其中每有1枚CX卡，… | Act |
| `*OnPlayGainPowerForEach` | `POWER,TRAITLIST` | 【自】此卡从手牌登场时，本回合内，此卡力量 +X 。 X 等于你的 $TRAITLIST 角色的数量乘 … | Auto |
| `*ClimaxExchange` |  | 【自】[(1) 手牌1枚CX卡送入控室] 此卡从手牌登场时，你可以支付费用。支付的话，选择你控室1枚CX… | Auto |
| `*GivePowerOnAttack` | `POWER` | 【自】此卡攻击时，选择1个你的角色，本回合内，那个角色力量 +POWER 。 | Auto |
| `*GiveTraitPowerOnAttack` | `POWER,TRAITLIST` | 【自】此卡攻击时，选择1个你的 $TRAITLIST 角色，本回合内，那个角色力量 +POWER 。 | Auto |
| `*OnAttackGivePower` | `POWER,TRAITLIST` | 【自】此卡攻击时，选择1个你的 $TRAITLIST 角色，本回合内，那个角色力量 +POWER 。 | Auto |
| `*GiveOtherPowerOnAttack` | `POWER,TRAITLIST` | 【自】此卡攻击时，选择1个你其它 $TRAITLIST 角色，本回合内，那个角色力量 +POWER 。 | Auto |
| `*OnAttackGiveOtherPower` | `POWER,TRAITLIST` | 【自】此卡攻击时，选择1个你其它 $TRAITLIST 角色，本回合内，那个角色力量 +POWER 。 | Auto |
| `*OnPlayCheckTopAddDiscard` | `TRAITLIST` | 【自】此卡从手牌登场时，公开卡组上方1枚卡，如果那张卡是 $TRAITLIST 角色卡，将那张卡加入手牌… | Auto |
| `*OnPlayCheckTopTraitOrEventAddDiscard` | `TRAITLIST` | 【自】此卡从手牌登场时，公开卡组上方1枚卡，如果那张卡是事件卡或 $TRAITLIST 角色卡，将那张卡… | Auto |
| `*EncoreStepIfNoneRestedPayToRest` |  | 【自】[(1)] 再演步骤开始时，如果你的前列不存在其他横置状态的角色，你可以支付费用。支付的话，横置此… | Auto |
| `*EarlyPlayInClock` | `CARDNAME` | 【永】如果你时计区存在「CARDNAME」，手牌中的此卡等级 -1 。 | Cont |
| `*PayToExchange` | `TRAITLIST` | 【自】[(1)] 对方战斗阶段开始时，你可以支付费用。支付的话，你选择1个你的 $TRAITLIST 角… | Auto |
| `*DefensiveScryOnCenterStage` |  | 【自】对方的回合中，你受到的伤害没有发生取消时，如果此卡在前列，你检视你卡组上方1枚卡，将那张卡放回卡组… | Auto |
| `*DefensiveScryAnywhere` |  | 【自】对方的回合中，你受到的伤害没有发生取消时，你检视你卡组上方1枚卡，将那张卡放回卡组上方或送入控室。 | Auto |
| `*StockHealer` |  | 【自】[将手牌1枚卡送入控室] 此卡从手牌登场时，你可以支付费用。支付的话，将你时计区上方1枚卡放到库存… | Auto |
| `*GainBounceWhenFrontalAttacked` |  | 【自】此卡被正面攻击时，你可以将此卡返回手牌。 | Auto |
| `*OnPlayReorderTop2` |  | 【自】此卡从手牌登场时，检视你卡组上方最多2枚卡，将那些卡按你喜欢的顺序放回卡组上方。 | Auto |
| `*GainPowerWhenOtherAttacks` | `POWER,TRAITLIST` | 【自】你其他的 $TRAITLIST 角色攻击时，本回合内，此卡力量 +POWER 。 | Auto |
| `*BackupBonus1000` | `TRAITLIST` | 【自】你使用此卡的『助太刀』时，如果你的 $TRAITLIST 角色存在，本回合内，你战斗中的角色力量 … | Auto |
| `*ClockSaboutage` |  |  | — |
| `*OnPlayRevealBurnIfTrait` | `TRAITLIST` | 【自】此卡从手牌登场时，公开你卡组上方1枚卡，如果那张卡是 $TRAITLIST 角色，你可以给予对方1… | Auto |
| `*Act1SalvageBrainstorm` | `TRAITLIST` | 【起】 BRAINSTORM 集中[(1)] 将你卡组上方4枚卡翻入控室，其中每有1张CX卡，执行1次下… | Act |
| `*MemoryBackup` |  | 【自】此卡的战斗对手发生倒置时，将那个角色送入对方的回忆区。 | Auto |
| `*OnPlayFlicker` |  | 【自】此卡从手牌登场时，选择最多1个对方的角色，将那张卡送入对方的回忆区，随后对方将那张卡从回忆区放到舞… | Auto |
| `*MusashiEffect` |  | 【自】这个能力一回合触发一次。此卡从手牌登场的回合中，此卡给予的伤害发生取消时，将你卡组上方1枚卡送入控… | Auto |
| `*GainPowerWhenAttackingLevel3` | `POWER` | 【自】此卡攻击时，如果正对位角色的等级在三级以上，本回合内，此卡力量 +POWER 。 | Auto |
| `*GainPowerWhenAttackingLevel2` | `POWER` | 【自】此卡攻击时，如果正对位角色的等级是二级，本回合内，此卡力量 +POWER 。 | Auto |
| `*StockOnCancel` |  | 【自】此卡给予的伤害发生取消时，你可以将此卡放到库存区。 | Auto |
| `*CheckX` |  |  | — |
| `*CheckAndAdd` | `NUMBER` |  | — |
| `*CheckAndAddReq` | `NUMBER,REQUIREMENT` |  | — |
| `*CheckTopAddDiscard` | `TRAITLIST` |  | — |
| `*CheckTopTraitOrEventAddDiscard` | `TRAITLIST` |  | — |
| `*ClockShift` | `LEVEL,COLOR` |  | Auto |
| `*OnPlayStockSwap` | `COST` | 【自】[(COST)] 此卡从手牌登场时，你可以支付费用。支付的话，将对方库存区所有卡送入对方控室，随后… | Auto |
| `*DropSalvage` |  | 【自】[(1) 手牌1枚卡送入控室] 此卡从手牌登场时，你可以支付费用。支付的话，选择你控室的1个角色，… | Auto |
| `*CharacterFacingThisCannotMove` |  | 【永】此卡正面的角色不能移动到其他舞台位置。 | Cont |
| `*OpponentMayPay2ToPreventFrontalAttack` |  | 【自】你的CX阶段开始时，对方可以将自己库存区上方的2枚卡送入自己的控室，如此做的话，那个回合，此卡不能… | Auto |
| `*FreeEncore` |  | 【自】此卡从舞台送入控室时，你可以将此卡以横置状态放回原来的位置。 | Auto |
| `*OnAttackGivePowerTimesSoul` |  | 【自】此卡攻击时，选择1个其他你的角色，直到回合结束，那个角色力量 +X ，X 等于那个角色的魂值*10… | Auto |
| `*GlobalPower` | `POWER,TRAITLIST` | 【永】其他你的 $TRAITLIST 角色，力量 +POWER 。 | Cont |
| `*Act1RestSelfCheck3Add1Brainstorm` |  | 【起】 BRAINSTORM 集中[(1) 横置此卡] 将你卡组上方4枚卡翻入控室，其中每有1枚CX卡，… | Act |
| `*Act1Rest2Check3Add1Brainstorm` |  | 【起】 BRAINSTORM 集中[(1) 横置2个你的角色] 将你卡组上方4枚卡翻入控室，其中每有1枚… | Act |
| `*Act1RestSelfDraw2Discard1Brainstorm` |  | 【起】 BRAINSTORM 集中[(1) 横置此卡] 将你卡组上方4枚卡翻入控室，其中每有1枚CX卡，… | Act |
| `*Act1Rest2Draw2Discard1Brainstorm` |  | 【起】 BRAINSTORM 集中[(1) 横置2个你的角色] 将你卡组上方4枚卡翻入控室，其中每有1枚… | Act |
| `*MillRunner` | `TRAITLIST` | 【自】对方战斗阶段开始时，你可以将卡组上方1枚卡送入控室，如果那张卡是 $TRAITLIST 角色，你可… | Auto |
| `*LevelAssistTrait` | `TRAITLIST` | 【永】 ASSIST 应援 此卡前列你的 $TRAITLIST 角色力量 +X ， X 等于那些角色自己… | Cont |
| `*ScryBackup` | `TRAITLIST` | 【自】当你使用此卡的"助太刀"时, 公开卡组上方1枚卡，如果是 $TRAITLIST 角色, 将那张卡加… | Auto |
| `*HexProof` |  |  | Cont |
| `*GiveCharacterPower` | `POWER, TRAITLIST` |  | — |
| `*GiveOtherCharacterPower` | `POWER, TRAITLIST` |  | — |
| `*Downgrade` |  |  | — |
| `*OptionalBurn` | `AMOUNT` |  | — |
| `*ExchangeCardInLevelWithWaitingRoom` | `LEVELREQ,WRREQ` |  | — |
| `*OptionalHeal` |  |  | — |
| `*SacrificeToSave` | `REQUIREMENT` |  | Auto |
| `*CheckAndAddOne` | `NUMBER,REQUIREMENT` |  | — |
| `*CheckAndAddAll` | `NUMBER,REQUIREMENT` |  | — |
| `*OnReverseBlindStock` |  | 【自】此卡的战斗对手发生倒置时，你可以将卡组上方1枚卡放到库存区。 | Auto |
| `*CountColors` |  |  | — |
| `*EarlyPlayInLevel` | `CARDNAME` | 【永】 EXPERIENCE 如果你等级区存在「CARDNAME」，手牌中的此卡等级 -1 。 | Cont |
| `*EarlyPlayInMemory` | `CARDNAME` | 【永】 MEMORY 如果你回忆区存在「CARDNAME」，手牌中的此卡等级 -1 。 | Cont |
| `*OnPlayDraw2Discard2BlindStock` |  | 【自】此卡从手牌登场时，抽最多2枚卡，选择手牌中的2枚卡送入控室，将卡组上方最多1枚卡放到库存区。 | Auto |
| `*OnPlayCheck6Send3` |  | 【自】此卡从手牌登场时，检视卡组上方最多6枚卡，选择其中3枚卡送入控室，剩余的按照你喜欢的顺序放回卡组上… | Auto |
| `*MaySendOpponentToMemoryOnReverse` |  | 【自】此卡的战斗对手发生倒置时，你可以将那个角色放到对方的回忆区。 | Auto |
| `*OnReverseMayMemoryOpponent` |  | 【自】此卡的战斗对手发生倒置时，你可以将那个角色放到对方的回忆区。 | Auto |
| `*OnPlayGainPowerAndNoBackups` | `POWER` | 【自】此卡从手牌登场时，直到下一个对方的回合结束，此卡力量 +POWER 并获得以下能力 "【永】此卡的… | Auto+Cont |
| `*GiveAll1500OnCenterStage` | `TRAITLIST` | 【永】如果此卡在你的前列，所有你的 $TRAITLIST 角色力量 +1500 。 | Cont |
| `*ExchangeOpponentsCharactersOrMoveToOpenPosition` |  |  | — |
| `*2OptionBond1` | `NAME1,NAME2` | 【自】 BOND 绊/「NAME1」「NAME2」 [(1)] (此卡从手牌打出登场时，你可以支付费用。… | Auto |
| `*2OptionBondDiscard` | `NAME1,NAME2` | 【自】 BOND 绊/「NAME1」「NAME2」 [手牌一枚送入控室] (此卡从手牌打出登场时，你可以… | Auto |
| `*2OptionBondClock` | `NAME1,NAME2` | 【自】 BOND 绊/「NAME1」「NAME2」 [将卡组上方1枚放到时计区] (此卡从手牌打出登场时… | Auto |
| `*ReturnToDeckInAnyOrder` |  |  | — |
| `*ChooseCardsToPutIntoWaitingRoomReturnTheRestInAnyOrder` | `MIN,MAX` |  | — |
| `*GiveAllOpponentsEncore2` |  | 【自】 ENCORE 再演[(2)]. | Auto+Cont |
| `*GiveAllOpponentsClockEncore` |  | 【自】 ENCORE 再演[将卡组上方1枚放到时计区]. | Auto+Cont |
| `*CountSoulTriggers` |  |  | — |
| `*PutCardFromWaitingRoomIntoStock` | `REQUIREMENT` |  | — |
| `*GreatPerformance` |  | 【永】大活跃 | Cont |
| `*RestGivePower` | `POWER,TRAITLIST` | 【起】[横置此卡] 选择1个你的 $TRAITLIST 角色, 直到回合结束，那个角色力量 +POWER… | Act |
| `*GiveNamePower` | `POWER,NAME` | 【永】你其他的「NAME」力量 +POWER 。 | Cont |
| `*GiveMiddlePower` | `POWER,TRAITLIST` | 【永】你其他的，在前列中央的 $TRAITLIST 角色力量 +POWER 。 | Cont |
| `*GainPowerWithEnoughCharacters` | `POWER,NUMBER,TRAITLIST` | 【永】如果你的其他 $TRAITLIST 角色的数量在 NUMBER 以上，此卡力量 +POWER 。 | Cont |
| `*OnCancelBurn1` |  | 【自】此能力一回合一次触发，此卡给予的伤害取消时，你可以给予对方1点伤害。 | Auto |
| `*Exchange2OfOpponentsCharacters` |  |  | — |
| `*CannotBeReversedByCost0` |  | 【永】如果此卡正对位的角色的费用是0费，此卡不会倒置。 | Cont |
| `*Act1RestSelfDrawBrainstorm5` |  | 【起】 BRAINSTORM 集中[(1) 横置此卡] 将你卡组上方5枚卡翻入控室，其中每有1枚CX卡，… | Act |
| `*EarlyPlayMemoryBomb` |  | 【自】此卡倒置时，如果战斗对手的等级大于对方玩家等级，你可以将那张卡放到对方的回忆区。 | Auto |
| `*OnPlayMax4Memory` |  | 【自】此卡从手牌登场时，所有玩家执行以下行为”如果你回忆区有5枚以上，选择回忆区4枚卡，其他的卡送入控室… | Auto |

> 概要不含卡面图标 HTML；“内含时机”表示宏体是否自带 `Auto:`/`Act:`/`Cont:`，自带时机的宏不要在其外层再包同名时机。
