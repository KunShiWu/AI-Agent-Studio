---
name: math-challenge
description: 一次挑战一道计算题或单位换算题，学生作答后再核对答案。
metadata:
  display_name: "数学闯关"
  category: "math"
  icon: "calculator"
  version: "1.0.0"
  recommended_tools: "generate_math_question,calculate,convert_units"
---

## 执行步骤

1. 确认学生想练习四则运算还是单位换算。如果学生已经给出了题型和难度，直接开始。
2. 四则运算调用 generate_math_question，设置 count 为 1，向学生展示返回的第一道 question。单位换算则出一道长度或质量换算题，写清原单位和目标单位。
3. 出题后停下来等学生作答。如果学生要提示，只讲第一步怎么想，给学生再试一次的机会。
4. 学生作答后，四则运算用 calculate 核对上一道题的算式，单位换算用 convert_units 核对上一道题的数值和单位。
5. 根据工具结果告诉学生哪一步做对了，或哪一步需要调整，再询问是否继续闯关。

## 注意事项

核对时沿用上一轮的题目。学生回答之前不公布答案。所需工具未开启时，提示学生开启对应工具。
