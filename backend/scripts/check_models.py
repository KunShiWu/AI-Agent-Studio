from sqlalchemy.orm import configure_mappers
from sqlalchemy.schema import CreateTable
from sqlalchemy.dialects import postgresql

from app.db.base import Base

import app.models


def check_models():
    configure_mappers()

    expected_tables = {
        "users",
        "agents",
        "conversations",
        "messages",
    }

    actual_tables = set(Base.metadata.tables)

    assert expected_tables.issubset(actual_tables)

    print("ORM 模型注册成功！")
    print("-" * 40)

    for table in Base.metadata.sorted_tables:
        print(f"数据表：{table.name}")

        for column in table.columns:
            print(
                f"  - {column.name}: {column.type}"
            )

        CreateTable(table).compile(
            dialect=postgresql.dialect()
        )

        print()

    print("所有数据模型检查通过！")


if __name__ == "__main__":
    check_models()