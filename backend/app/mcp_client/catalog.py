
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
}


ALLOWED_TOOL_NAMES = frozenset(TOOL_CATALOG.keys())
