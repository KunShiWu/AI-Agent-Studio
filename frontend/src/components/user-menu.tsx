"use client";

import { useState } from "react";

import Link from "next/link";

import { useRouter } from "next/navigation";

import {
  useAuth,
} from "@/components/auth-provider";


export function UserMenu() {

  const router = useRouter();

  const {
    user,
    status,
    logout,
    refresh,
  } = useAuth();

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");


  async function handleLogout() {

    setLoading(true);
    setError("");

    try {

      await logout();

      router.replace("/login");

      router.refresh();

    } catch {

      setError("退出登录失败，请重试");

    } finally {

      setLoading(false);

    }
  }


  if (status === "loading") {
    return (
      <span className="text-sm text-slate-500">
        正在获取用户信息...
      </span>
    );
  }


  if (status === "error") {
    return (
      <button
        onClick={() => void refresh()}
        className="text-sm text-blue-600"
      >
        认证服务异常，点击重试
      </button>
    );
  }


  if (!user) {
    return (
      <div className="flex items-center gap-3">

        <Link
          href="/login"
          className="text-sm text-blue-600"
        >
          登录
        </Link>

        <Link
          href="/register"
          className="rounded-lg bg-blue-600
                     px-4 py-2 text-sm text-white"
        >
          注册
        </Link>

      </div>
    );
  }


  return (
    <div className="flex flex-wrap items-center gap-3">

      <div className="flex h-10 w-10
                      items-center justify-center
                      rounded-full bg-blue-100
                      font-bold text-blue-700">

        {user.display_name.charAt(0)}

      </div>

      <div>

        <p className="text-sm font-medium">
          {user.display_name}
        </p>

        <p className="text-xs text-slate-500">

          {user.role === "teacher"
            ? "教师"
            : "学生"}

        </p>

      </div>

      <button
        onClick={handleLogout}
        disabled={loading}
        className="rounded-lg border px-3 py-2
                   text-sm hover:bg-slate-50
                   disabled:opacity-50"
      >

        {loading ? "正在退出..." : "退出登录"}

      </button>

      {error && (
        <p role="alert" className="text-xs text-red-600">
          {error}
        </p>
      )}

    </div>
  );
}