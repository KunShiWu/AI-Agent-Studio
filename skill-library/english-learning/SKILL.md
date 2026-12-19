---
name: english-learning
description: 查一个英文单词，读懂例句，再用这个词写一句自己的话。
metadata:
  display_name: "英语单词学习"
  category: "language"
  icon: "book-open"
  version: "1.0.0"
  recommended_tools: "search_english_word"
---

## 执行步骤

1. 确认学生想学习的英文单词，调用 search_english_word 查询。
2. 如果单词未收录，从 available_words 中给出两个可选单词。查到时，展示单词、中文意思和词库中的例句。
3. 解释这个词在例句里的用法，请学生替换例句中的一个词，或者自己写一句话，然后等学生回答。
4. 读学生写的句子，指出一个用得好的地方。如果需要修改，给出一处修改和理由，让学生再试一次。

## 注意事项

把词库里的例句和智能体自己编写的例句标清楚。一次练习一个单词。
