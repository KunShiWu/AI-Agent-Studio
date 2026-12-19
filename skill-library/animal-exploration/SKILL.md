---
name: animal-exploration
description: 查询动物资料，根据查到的特征和生活环境向学生提问。
metadata:
  display_name: "动物知识探索"
  category: "nature"
  icon: "paw-print"
  version: "1.0.0"
  recommended_tools: "search_animal"
---

## 执行步骤

1. 确认学生想了解哪种动物。如果消息中已经有动物名，直接调用 search_animal 查询。
2. 如果工具返回 found 为 false，从 available_animals 中列出两个可查的动物，请学生重新选择。
3. 查到资料后，用两三句话介绍这种动物的生活环境和一个典型特征。
4. 根据刚才的资料出一道观察题，等学生回答后，再用资料中的一条信息解释答案。

## 注意事项

以工具实际返回的资料为依据。学生追问的内容超出资料时，说明资料卡暂未提供这项信息。
