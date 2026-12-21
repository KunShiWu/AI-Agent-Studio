import json
import sqlite3
from contextlib import closing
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


def search_english_word(word: str) -> dict[str, Any]:
    """查询英文单词的中文释义，支持课堂词汇和课外词汇。

    优先返回工作室教学词条，其余单词查询离线英汉词典。
    """
    word = word.strip().casefold()
    if not 1 <= len(word) <= 50:
        raise ValueError("单词长度必须在1至50之间")

    # 教师整理的词条优先，保留已有的例句和翻译。
    for item in load_learning_data()["words"]:
        if item["word"].casefold() == word:
            return {
                "found": True,
                "entry": item,
                "source": "工作室本地英语词汇库",
            }

    db_path = DATA_FILE.with_name("ecdict.db")
    if not db_path.is_file():
        return {
            "found": False,
            "message": "离线词典尚未安装，请检查 mcp-server/resources/ecdict.db",
        }

    # 只读打开，避免路径配置错误时创建空数据库。
    db_uri = db_path.resolve().as_uri() + "?mode=ro"
    try:
        with closing(sqlite3.connect(db_uri, uri=True)) as conn:
            row = conn.execute(
                "SELECT word, translation, phonetic FROM stardict WHERE word = ?",
                (word,),
            ).fetchone()

            if row is None:
                # 按前缀给出至多 5 个候选，例如 telescop → telescope。
                rows = conn.execute(
                    "SELECT word FROM stardict WHERE word >= ? ORDER BY word LIMIT 5",
                    (word,),
                ).fetchall()
                suggestions = [
                    candidate for (candidate,) in rows
                    if candidate.casefold().startswith(word)
                ]
                return {
                    "found": False,
                    "message": "词典未收录该拼写，请检查单词。",
                    "suggestions": suggestions,
                }
    except sqlite3.Error as exc:
        raise RuntimeError(
            "离线词典读取失败，请确认 ecdict.db 是解压后的 ECDICT SQLite 数据库"
        ) from exc

    spelling, meaning, phonetic = row
    if not meaning or not meaning.strip():
        return {
            "found": False,
            "message": f"词典收录了 {spelling}，但该词条缺少中文释义。",
        }

    return {
        "found": True,
        "entry": {
            "word": spelling,
            "meaning": meaning.strip(),
            "phonetic": phonetic or "",
        },
        "source": "ECDICT 离线英汉词典",
    }