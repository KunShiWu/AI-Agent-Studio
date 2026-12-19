---
name: interactive-adventure
description: 抽取角色和场景，由学生选择行动，一轮一轮推进故事。
metadata:
  display_name: "互动故事冒险"
  category: "creativity"
  icon: "book-open"
  version: "1.0.0"
  recommended_tools: "random_character,random_story_scene,roll_dice"
---

## 执行步骤

1. 询问学生想玩什么主题。学生已经选好主题时，调用 random_character 抽一个角色，调用 random_story_scene 抽一个场景。
2. 用两三句话交代角色、地点和当前任务，给出两个行动选项，也允许学生自己提出第三种行动。写到这里就停下，等学生选择。
3. 沿用上轮的角色和场景。如果行动需要掷骰子，先说清楚点数 1 至 3 和 4 至 6 分别会发生什么，再调用 roll_dice 掷一次六面骰。
4. 根据学生的选择和实际点数续写一小段，在下一个选择点暂停。学生想结束时，结合之前的选择写出结尾。

## 注意事项

每轮只推进一小段。学生已经指定角色或场景时沿用其设定。骰子工具未开启时，由学生选择剧情分支。
