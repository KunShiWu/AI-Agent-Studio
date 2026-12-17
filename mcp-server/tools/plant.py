
import json
import random

from functools import lru_cache
from pathlib import Path
from typing import Any, Literal


BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = BASE_DIR / "resources" / "plants.json"


PlantCategory = Literal[
    "all",
    "desert",
    "flower",
    "aquatic",
    "grass",
    "tree",
]


CATEGORY_NAMES = {
    "desert": "耐旱植物",
    "flower": "观花植物",
    "aquatic": "水生植物",
    "grass": "禾本科植物",
    "tree": "树木",
}


@lru_cache(maxsize=1)
def load_plant_data() -> dict[str, Any]:
    """读取并缓存植物百科知识库。"""

    with DATA_FILE.open(
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def search_plant(
    plant_name: str,
) -> dict[str, Any]:
    """
    根据植物名称查询植物百科资料。

    支持中文名称、英文名称及已收录的别名。
    返回植物的生长环境、主要特征和趣味知识。

    Args:
        plant_name: 植物名称，例如仙人掌、荷花或Bamboo。
    """

    plant_name = plant_name.strip().casefold()

    if not plant_name:
        raise ValueError("植物名称不能为空")

    if len(plant_name) > 50:
        raise ValueError("植物名称过长")

    data = load_plant_data()

    for plant in data["plants"]:

        names = [
            plant["name"],
            plant["english_name"],
            *plant["aliases"],
        ]

        normalized_names = [
            name.casefold()
            for name in names
        ]

        if plant_name in normalized_names:

            return {
                "found": True,
                "plant": {
                    **plant,
                    "category_name": CATEGORY_NAMES[
                        plant["category"]
                    ],
                },
                "source": "工作室本地植物百科知识库",
            }

    return {
        "found": False,
        "message": "当前知识库暂未收录该植物",
        "available_plants": [
            plant["name"]
            for plant in data["plants"]
        ],
    }


def list_plants(
    category: PlantCategory = "all",
) -> dict[str, Any]:
    """
    根据类别获取知识库中的植物列表。

    Args:
        category: 植物类别。
                  all为全部，
                  desert为耐旱植物，
                  flower为观花植物，
                  aquatic为水生植物，
                  grass为禾本科植物，
                  tree为树木。
    """

    if (
        category != "all"
        and category not in CATEGORY_NAMES
    ):
        raise ValueError("不支持的植物类别")

    data = load_plant_data()

    plants = [
        plant
        for plant in data["plants"]
        if category == "all"
        or plant["category"] == category
    ]

    results = [
        {
            "name": plant["name"],
            "english_name": plant["english_name"],
            "category": CATEGORY_NAMES[
                plant["category"]
            ],
        }
        for plant in plants
    ]

    return {
        "category": category,
        "count": len(results),
        "plants": results,
    }


def get_plant_quiz(
    count: int = 1,
) -> dict[str, Any]:
    """
    从植物知识题库随机获取选择题。

    每道题包含题目、选项、正确答案和解析。
    用于引导学生完成植物知识学习。

    出题时应先向学生展示题目和选项，
    等待学生作答后再公布答案和解析。

    Args:
        count: 获取题目数量，范围为1至5。
    """

    if not 1 <= count <= 5:
        raise ValueError("题目数量必须在1至5之间")

    data = load_plant_data()

    quizzes = data["quizzes"]

    if count > len(quizzes):
        raise ValueError("当前题库数量不足")

    results = random.sample(
        quizzes,
        k=count,
    )

    return {
        "count": len(results),
        "questions": results,
    }
