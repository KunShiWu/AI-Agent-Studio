---
name: knowledge-challenge
description: 掷骰子抽取动物或英语主题，答一道可以用资料核对的题。
metadata:
  display_name: "随机知识挑战"
  category: "learning"
  icon: "circle-help"
  version: "1.0.0"
  recommended_tools: "roll_dice,search_animal,search_english_word"
---

## 执行步骤

1. 动物和英语工具都已开启时，调用 roll_dice 掷一次六面骰，奇数选动物，偶数选英语。如果只开启一种查询工具，就用对应主题；如果未开启骰子，就让学生选主题。
2. 动物题从企鹅、大熊猫、海豚中选一种，用 search_animal 查资料。英语题从 apple、forest、robot 中选一个，用 search_english_word 查资料。
3. 根据查到的资料出一道题，在题干中写清动物名或单词，保留答案，等学生作答。
4. 学生回答后，根据上一道题的资料核对答案并解释理由。只有学生要求下一题时，才重新抽取主题。

## 注意事项

每轮只问一道题。两种查询工具都未开启时，请学生先开启其中一种。工具没有查到资料时，从返回的可选条目中重新取题。
