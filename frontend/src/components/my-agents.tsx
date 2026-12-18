"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import type {
    AgentWorkResponse,
} from "@/lib/agent-types";


const PAGE_SIZE = 10;


export default function MyAgents() {

    const router = useRouter();

    const [works, setWorks] =
        useState<AgentWorkResponse[]>([]);

    const [loading, setLoading] =
        useState(true);

    const [error, setError] =
        useState("");

    const [page, setPage] =
        useState(0);

    const [hasNext, setHasNext] =
        useState(false);

    const [reloadCount, setReloadCount] =
        useState(0);
    const [deletingId, setDeletingId] =
        useState<string | null>(null);
    
    const [deleteError, setDeleteError] =
        useState("");

    // 1. 获取智能体作品列表

    useEffect(() => {

        const controller = new AbortController();

        async function loadWorks() {

            try {

                const offset = page * PAGE_SIZE;

                const response = await fetch(
                    `/api/agents?offset=${offset}&limit=${PAGE_SIZE + 1}`,
                    {
                        cache: "no-store",

                        signal: controller.signal,
                    }
                );

                if (controller.signal.aborted) {
                    return;
                }

                if (response.status === 401) {

                    router.replace("/login");

                    return;
                }

                const data = await response.json();

                if (!response.ok) {

                    throw new Error(
                        typeof data.detail === "string"
                            ? data.detail
                            : "获取智能体作品失败"
                    );
                }

                if (!Array.isArray(data)) {

                    throw new Error(
                        "作品列表格式不正确"
                    );
                }

                if (!controller.signal.aborted) {

                    setWorks(
                        data.slice(0, PAGE_SIZE)
                    );

                    setHasNext(
                        data.length > PAGE_SIZE
                    );

                    setError("");
                }

            } catch (err) {

                if (!controller.signal.aborted) {

                    setWorks([]);

                    setHasNext(false);

                    setError(
                        err instanceof Error
                            ? err.message
                            : "获取智能体作品失败"
                    );
                }

            } finally {

                if (!controller.signal.aborted) {

                    setLoading(false);
                }
            }
        }

        void loadWorks();

        return () => controller.abort();

    }, [page, reloadCount, router]);


    // 2. 切换页码

    function changePage(nextPage: number) {

        setLoading(true);

        setError("");

        setPage(nextPage);
        setDeleteError("");
    }


    // 3. 重新加载作品

    function reloadWorks() {

        setLoading(true);

        setError("");

        setReloadCount(
            (previous) => previous + 1
        );
        setDeleteError("");
    }

    async function handleDelete(
        work: AgentWorkResponse
    ) {
    
        if (deletingId || loading) {
            return;
        }
    
        const confirmed = window.confirm(
            `确定删除“${work.config.name}”吗？删除后无法恢复。`
        );
    
        if (!confirmed) {
            return;
        }
    
        setDeletingId(work.id);
    
        setDeleteError("");
    
        try {
    
            const response = await fetch(
                `/api/agents/${work.id}`,
                {
                    method: "DELETE",
                }
            );
    
            if (response.status === 401) {
    
                router.replace("/login");
    
                return;
            }
    
            if (!response.ok) {
    
                const data = await response
                    .json()
                    .catch(() => null);
    
                throw new Error(
                    typeof data?.detail === "string"
                        ? data.detail
                        : "删除智能体失败"
                );
            }
    
            // 删除最后一条作品时返回上一页
    
            if (works.length === 1 && page > 0) {
    
                changePage(page - 1);
    
            } else {
    
                reloadWorks();
            }
    
        } catch (err) {
    
            setDeleteError(
                err instanceof Error
                    ? err.message
                    : "删除失败，请重试"
            );
    
        } finally {
    
            setDeletingId(null);
        }
    }
    // 4. 页面渲染

    return (

        <div>

            {/* 页面标题和操作按钮 */}

            <header className="mb-6 flex flex-wrap
                               items-center justify-between
                               gap-4">

                <div>

                    <h1 className="text-3xl font-bold
                                   text-slate-800">
                        我的智能体
                    </h1>

                    <p className="mt-2 text-sm
                                  text-slate-500">
                        查看你已经创建的智能体作品。
                    </p>

                </div>

                <div className="flex flex-wrap gap-3">

                    <button
                        type="button"
                        disabled={loading|| deletingId !== null}
                        onClick={reloadWorks}
                        className="rounded-xl border
                                   bg-white px-4 py-2
                                   text-sm hover:bg-slate-100
                                   disabled:opacity-50"
                    >
                        重新加载
                    </button>

                    <Link
                        href="/studio"
                        className="rounded-xl bg-violet-600
                                   px-4 py-2 text-sm
                                   text-white hover:bg-violet-700"
                    >
                        + 创建智能体
                    </Link>

                </div>

            </header>


            {/* 加载状态 */}
            {deleteError && (

                <p
                    role="alert"
                    className="mb-4 rounded-xl bg-red-50
                            p-4 text-red-700"
                >

                    {deleteError}

                </p>

                )}
            {loading ? (

                <p
                    role="status"
                    className="py-16 text-center
                               text-slate-500"
                >
                    正在加载智能体作品……
                </p>

            ) : error ? (

                /* 错误状态 */

                <div
                    role="alert"
                    className="rounded-xl border
                               border-red-200 bg-red-50
                               p-5 text-red-700"
                >

                    {error}

                    <button
                        type="button"
                        onClick={reloadWorks}
                        className="ml-4 underline"
                    >
                        点击重试
                    </button>

                </div>

            ) : works.length === 0 ? (

                /* 空列表状态 */

                <div className="rounded-2xl border
                                bg-white p-12 text-center">

                    <p className="font-medium
                                  text-slate-800">

                        {page === 0
                            ? "还没有智能体作品"
                            : "这一页没有作品"}

                    </p>

                    <Link
                        href="/studio"
                        className="mt-4 inline-block
                                   text-violet-600"
                    >
                        开始创作智能体
                    </Link>

                </div>

            ) : (

                /* 智能体作品卡片列表 */

                <div className="grid gap-4 sm:grid-cols-2
                                lg:grid-cols-3">

                    {works.map((work) => (

                        <article
                            key={work.id}
                            className="min-w-0 rounded-2xl
                                       border border-slate-200
                                       bg-white p-5 shadow-sm"
                        >

                            <div className="mb-4 flex
                                            items-center
                                            justify-between
                                            gap-2">

                                <span
                                    className="text-3xl"
                                    aria-hidden="true"
                                >
                                    🤖
                                </span>

                                <span className="rounded-full
                                                 bg-violet-50
                                                 px-3 py-1
                                                 text-xs
                                                 text-violet-700">

                                    {work.creation_mode === "advanced"
                                        ? "进阶模式"
                                        : "基础模式"}

                                </span>

                            </div>


                            {/* 智能体名称 */}

                            <h2 className="break-words
                                           text-lg font-bold
                                           text-slate-800">

                                {work.config.name}

                            </h2>


                            {/* 智能体角色 */}

                            <p className="mt-2 break-words
                                          text-sm text-slate-500">

                                {work.config.role}

                            </p>


                            {/* 技能和工具数量 */}

                            <div className="mt-5 flex flex-wrap
                                            gap-3 text-xs
                                            text-slate-600">

                                <span className="rounded-lg
                                                 bg-slate-100
                                                 px-3 py-2">

                                    {work.config.skills.length}
                                    {" 个技能"}

                                </span>

                                <span className="rounded-lg
                                                 bg-slate-100
                                                 px-3 py-2">

                                    {work.config.tool_names.length}
                                    {" 个工具"}

                                </span>

                            </div>


                            {/* 最后修改时间 */}

                            <p className="mt-4 border-t pt-3
                                          text-xs text-slate-500">

                                更新于{" "}
                                {new Date(
                                    work.updated_at
                                ).toLocaleString("zh-CN")}

                            </p>
                            <div className="mt-4 flex gap-2">

                            <Link
                                href={`/studio/${work.id}`}
                                className="flex-1 rounded-lg bg-violet-600
                                        px-3 py-2 text-center
                                        text-sm text-white"
                            >
                                继续编辑
                            </Link>

                            <button
                                type="button"
                                disabled={deletingId !== null || loading}
                                onClick={() => void handleDelete(work)}
                                className="rounded-lg border border-red-200
                                        px-3 py-2 text-sm text-red-600
                                        disabled:opacity-50"
                            >

                                {deletingId === work.id
                                    ? "正在删除..."
                                    : "删除"}

                            </button>

                            </div>
                        </article>

                    ))}

                </div>

            )}


            {/* 分页按钮 */}

            {(page > 0 || hasNext) && (

                <div className="mt-6 flex items-center
                                justify-center gap-4">

                    <button
                        type="button"
                        disabled={loading || page === 0|| deletingId !== null}
                        onClick={() => changePage(page - 1)}
                        className="rounded-lg border
                                   bg-white px-4 py-2
                                   text-sm disabled:opacity-50"
                    >
                        上一页
                    </button>

                    <span className="text-sm text-slate-500">

                        第 {page + 1} 页

                    </span>

                    <button
                        type="button"
                        disabled={
                            loading ||
                            !!error ||
                            !hasNext|| 
                            deletingId !== null
                        }
                        onClick={() => changePage(page + 1)}
                        className="rounded-lg border
                                   bg-white px-4 py-2
                                   text-sm disabled:opacity-50"
                    >
                        下一页
                    </button>

                </div>

            )}

        </div>

    );
}