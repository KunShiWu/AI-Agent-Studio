import asyncio

from sqlalchemy import text

from app.db.session import engine


async def check_database():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(
                text("SELECT 1")
            )

            print("查询结果：", result.scalar_one())

            result = await connection.execute(
                text("SELECT current_database()")
            )

            print("当前数据库：", result.scalar_one())

            result = await connection.execute(
                text("SELECT current_user")
            )

            print("当前用户：", result.scalar_one())

            print("PostgreSQL 数据库连接成功！")

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(check_database())