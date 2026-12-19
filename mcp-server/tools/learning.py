import json

from functools import lru_cache
from pathlib import Path
from typing import Any


DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "resources"
    / "learning.json"
)


@lru_cache(maxsize=1)
def load_learning_data() -> dict[str, Any]:
    """加载并缓存本地学习知识库。"""

    with DATA_FILE.open(
        "r",
        encoding="utf-8-sig",
    ) as file:
        return json.load(file)


def search_animal(
    animal_name: str,
) -> dict[str, Any]:
    """
    查询本地动物百科，支持已收录的中文名称、
    英文名称和别名。

    Args:
        animal_name: 动物名称，例如大熊猫、
                     企鹅或dolphin。
    """

    name = animal_name.strip().casefold()

    if not 1 <= len(name) <= 50:
        raise ValueError(
            "动物名称长度必须在1至50之间"
        )

    animals = load_learning_data()["animals"]

    for animal in animals:

        names = [
            animal["name"],
            animal["english_name"],
            *animal["aliases"],
        ]

        if name in [
            item.casefold()
            for item in names
        ]:
            return {
                "found": True,
                "animal": animal,
                "source": "工作室本地动物百科",
            }

    return {
        "found": False,
        "message": "本地知识库暂未收录该动物",
        "available_animals": [
            animal["name"]
            for animal in animals
        ],
    }


def search_english_word(
    word: str,
) -> dict[str, Any]:
    """
    查询本地英语词汇库中的单词释义、
    词性、英语例句及中文翻译。

    仅支持已收录单词，不区分大小写。

    Args:
        word: 英文单词，例如apple、
              forest或robot。
    """

    word = word.strip().casefold()

    if not 1 <= len(word) <= 50:
        raise ValueError(
            "单词长度必须在1至50之间"
        )

    words = load_learning_data()["words"]

    for item in words:

        if item["word"] == word:

            return {
                "found": True,
                "entry": item,
                "source": "工作室本地英语词汇库",
            }

    return {
        "found": False,
        "message": "本地词汇库暂未收录该单词",
        "available_words": [
            item["word"]
            for item in words
        ],
    }