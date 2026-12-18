import asyncio
from uuid import uuid4

from sqlalchemy import delete

from app.db.session import AsyncSessionLocal, engine
from app.models import User

from app.schemas.agent import AgentConfig
from app.schemas.skill import SkillSelection
from app.schemas.agent_work import AgentWorkSaveRequest

from app.services.agent_work_service import (
    AgentWorkService,
    AgentWorkNotFoundError,
    AgentWorkValidationError,
)


async def assert_access_denied(operation):

    try:
        await operation

    except AgentWorkNotFoundError:
        return

    raise AssertionError("跨用户访问没有被拦截")


async def test_agent_work():

    student_a_id = uuid4()
    student_b_id = uuid4()

    users_created = False

    payload = AgentWorkSaveRequest(
        config=AgentConfig(
            name="数学学习助手",
            role="小学生数学老师",
            system_prompt="逐步讲解数学问题",
            tool_names=["calculate"],
            skills=[
                SkillSelection(
                    skill_id="math-solving",
                    custom_steps=[
                        "理解题目",
                        "使用计算工具",
                        "讲解计算过程",
                    ],
                )
            ],
        ),
        creation_mode="advanced",
    )

    try:

        # 1. 创建测试用户及智能体

        async with AsyncSessionLocal.begin() as session:

            session.add_all([
                User(
                    id=student_a_id,
                    username=f"test_{student_a_id.hex}",
                    display_name="测试学生A",
                    password_hash="!test-only-no-login",
                    role="student",
                ),
                User(
                    id=student_b_id,
                    username=f"test_{student_b_id.hex}",
                    display_name="测试学生B",
                    password_hash="!test-only-no-login",
                    role="student",
                ),
            ])

            await session.flush()

            service = AgentWorkService(session)

            created = await service.create(
                student_a_id,
                payload,
            )

            agent_id = created.id

        users_created = True

        print("1. 创建智能体成功")


        # 2. 使用新的数据库会话查询

        async with AsyncSessionLocal.begin() as session:

            service = AgentWorkService(session)

            work = await service.get(
                student_a_id,
                agent_id,
            )

            assert work.config == payload.config

            works = await service.list_for_owner(
                student_a_id
            )

            assert len(works) == 1

            print("2. 智能体持久化查询成功")


            # 3. 测试用户数据隔离

            other_works = await service.list_for_owner(
                student_b_id
            )

            assert len(other_works) == 0

            await assert_access_denied(
                service.get(
                    student_b_id,
                    agent_id,
                )
            )

            await assert_access_denied(
                service.update(
                    student_b_id,
                    agent_id,
                    payload,
                )
            )

            await assert_access_denied(
                service.delete(
                    student_b_id,
                    agent_id,
                )
            )

            print("3. 用户数据隔离测试通过")


            # 4. 更新智能体

            updated_payload = AgentWorkSaveRequest(
                config=payload.config.model_copy(
                    update={
                        "name": "数学学习助手2.0",
                        "system_prompt": (
                            "先引导学生思考，"
                            "再讲解解题过程"
                        ),
                    }
                ),
                creation_mode="advanced",
            )

            updated = await service.update(
                student_a_id,
                agent_id,
                updated_payload,
            )

            assert (
                updated.config.name
                == "数学学习助手2.0"
            )

            print("4. 修改智能体成功")


            # 5. 测试未授权工具

            invalid_payload = AgentWorkSaveRequest(
                config=payload.config.model_copy(
                    update={
                        "tool_names": [
                            "get_server_info"
                        ],
                    }
                )
            )

            try:

                await service.create(
                    student_a_id,
                    invalid_payload,
                )

            except AgentWorkValidationError:
                print("5. 未授权工具已成功拦截")

            else:
                raise AssertionError(
                    "未授权工具校验失败"
                )


        # 6. 验证修改已持久化并删除智能体

        async with AsyncSessionLocal.begin() as session:

            service = AgentWorkService(session)

            work = await service.get(
                student_a_id,
                agent_id,
            )

            assert (
                work.config.name
                == "数学学习助手2.0"
            )

            await service.delete(
                student_a_id,
                agent_id,
            )

        async with AsyncSessionLocal.begin() as session:

            service = AgentWorkService(session)

            works = await service.list_for_owner(
                student_a_id
            )

            assert len(works) == 0

        print("6. 删除智能体成功")

        print("-" * 40)
        print("智能体持久化测试全部通过！")

    finally:

        try:

            if users_created:

                async with AsyncSessionLocal.begin() as session:

                    await session.execute(
                        delete(User).where(
                            User.id.in_([
                                student_a_id,
                                student_b_id,
                            ])
                        )
                    )

                print("测试数据已清理")

        finally:
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test_agent_work())