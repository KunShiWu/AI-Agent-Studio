
import json
import random

from functools import lru_cache
from pathlib import Path
from typing import Literal, Any


BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = BASE_DIR / "resources" / "creativity.json"


IdeaCategory = Literal[
    "story",
    "drawing",
    "invention",
    "science",
    "all",
]

CharacterCategory = Literal[
    "animal",
    "robot",
    "fantasy",
    "all",
]


IDEA_CATEGORY_NAMES = {
    "story": "故事创作",
    "drawing": "创意绘画",
    "invention": "科技发明",
    "science": "科学探索",
}


CHARACTER_CATEGORY_NAMES = {
    "animal": "动物角色",
    "robot": "机器人角色",
    "fantasy": "幻想角色",
}


@lru_cache(maxsize=1)
def load_creativity_data() -> dict:
    """加载并缓存创作素材数据。"""

    with DATA_FILE.open(
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def random_idea(
    category: IdeaCategory = "all",
    count: int = 1,
) -> dict[str, Any]:
    """
    随机获取适合儿童的创作灵感。

    Args:
        category: 创作类别。story为故事，
                  drawing为绘画，invention为发明，
                  science为科学探索，all为全部类别。
        count: 返回灵感数量，范围为1至5。
    """

    if not 1 <= count <= 5:
        raise ValueError("灵感数量必须在1至5之间")

    data = load_creativity_data()

    ideas = data["ideas"]

    if category == "all":
        candidates = [
            {
                "category": IDEA_CATEGORY_NAMES[key],
                "idea": idea,
            }
            for key, values in ideas.items()
            for idea in values
        ]

    else:
        if category not in ideas:
            raise ValueError("不支持的创作类别")

        candidates = [
            {
                "category": IDEA_CATEGORY_NAMES[category],
                "idea": idea,
            }
            for idea in ideas[category]
        ]

    if count > len(candidates):
        raise ValueError("当前类别素材数量不足")

    results = random.sample(
        candidates,
        k=count,
    )

    return {
        "category": category,
        "count": len(results),
        "ideas": results,
    }


def random_character(
    category: CharacterCategory = "all",
) -> dict[str, Any]:
    """
    随机生成一个适合儿童故事创作的角色。

    Args:
        category: 角色类别。animal为动物，
                  robot为机器人，fantasy为幻想角色，
                  all为全部类别。
    """

    data = load_creativity_data()

    characters = data["characters"]

    if category == "all":
        category = random.choice(
            list(characters.keys())
        )

    if category not in characters:
        raise ValueError("不支持的角色类别")

    return {
        "category": CHARACTER_CATEGORY_NAMES[category],
        "character": random.choice(
            characters[category]
        ),
        "personality": random.choice(
            data["personalities"]
        ),
        "ability": random.choice(
            data["abilities"]
        ),
        "goal": random.choice(
            data["goals"]
        ),
    }


def roll_dice(
    sides: int = 6,
    count: int = 1,
) -> dict[str, Any]:
    """
    模拟掷骰子，为趣味游戏生成随机结果。

    Args:
        sides: 每个骰子的面数，范围为2至100。
        count: 骰子数量，范围为1至10。
    """

    if not 2 <= sides <= 100:
        raise ValueError("骰子面数必须在2至100之间")

    if not 1 <= count <= 10:
        raise ValueError("骰子数量必须在1至10之间")

    results = [
        random.randint(1, sides)
        for _ in range(count)
    ]

    return {
        "sides": sides,
        "count": count,
        "results": results,
        "total": sum(results),
    }
def random_story_scene(
    theme: Literal[
        "nature",
        "fantasy",
        "space",
        "all",
    ] = "all",
) -> dict[str, Any]:
    """
    随机生成儿童故事创作的场景和任务目标。

    Args:
        theme: nature自然，
               fantasy奇幻，
               space太空，
               all全部。
    """

    scenes = {
        "nature": [
            (
                "森林学校",
                "帮助小动物一起完成自然观察任务",
            ),
            (
                "山间花园",
                "寻找适合不同植物生长的地方",
            ),
        ],

        "fantasy": [
            (
                "会说话的图书馆",
                "寻找一本记录友谊故事的书",
            ),
            (
                "云端城堡",
                "帮助居民准备一年一度的创意节",
            ),
        ],

        "space": [
            (
                "月球研究站",
                "设计一个帮助机器人整理物品的方案",
            ),
            (
                "星际飞船",
                "和伙伴一起规划下一次星球探索",
            ),
        ],
    }

    if theme == "all":
        theme = random.choice(
            list(scenes.keys())
        )

    if theme not in scenes:
        raise ValueError("不支持的故事主题")

    scene, goal = random.choice(
        scenes[theme]
    )

    return {
        "theme": theme,
        "scene": scene,
        "goal": goal,
    }