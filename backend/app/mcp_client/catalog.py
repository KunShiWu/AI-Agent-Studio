
TOOL_CATALOG = {
    "calculate": {
        "display_name": "数学计算器",
        "category": "math",
        "icon": "calculator",
        "summary": "帮助智能体进行准确的数学计算。",
    },
    "random_idea": {
        "display_name": "随机创作灵感",
        "category": "creativity",
        "icon": "lightbulb",
        "summary": "获取故事、绘画、发明和科学探索主题。",
    },
    "random_character": {
        "display_name": "随机故事角色",
        "category": "creativity",
        "icon": "user-round",
        "summary": "生成有趣的故事角色及人物设定。",
    },
    "roll_dice": {
        "display_name": "随机骰子",
        "category": "creativity",
        "icon": "dice-5",
        "summary": "为趣味游戏提供随机数。",
    },
    "search_plant": {
        "display_name": "植物百科查询",
        "category": "nature",
        "icon": "search",
        "summary": "查询植物的生长环境、特征和趣味知识。",
    },
    "list_plants": {
        "display_name": "植物图鉴",
        "category": "nature",
        "icon": "leaf",
        "summary": "根据类别获取不同的植物列表。",
    },
    "get_plant_quiz": {
        "display_name": "植物知识问答",
        "category": "nature",
        "icon": "circle-help",
        "summary": "获取有趣的植物知识练习题。",
    },
    "convert_units": {
    "display_name": "单位换算",
    "category": "math",
    "icon": "ruler",
    "summary": "换算同类别的长度和质量单位。",
},

"generate_math_question": {
    "display_name": "随机数学出题",
    "category": "math",
    "icon": "circle-help",
    "summary": "按难度生成整数四则运算练习题。",
},

"search_animal": {
    "display_name": "动物百科查询",
    "category": "nature",
    "icon": "paw-print",
    "summary": "查询常见动物的分类、栖息地和知识。",
},

"search_english_word": {
    "display_name": "英语单词查询",
    "category": "language",
    "icon": "book-open",
    "summary": "查询本地英语词汇库中的释义和例句。",
},

"random_story_scene": {
    "display_name": "随机故事场景",
    "category": "creativity",
    "icon": "wand-sparkles",
    "summary": "随机生成自然、奇幻或太空故事场景。",
},
}


ALLOWED_TOOL_NAMES = frozenset(TOOL_CATALOG.keys())
