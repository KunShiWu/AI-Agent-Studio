"use client";
import {
    useAuth,
  } from "@/components/auth-provider";
import { useState } from "react";
import type { FormEvent } from "react";

import Link from "next/link";

import { useRouter } from "next/navigation";


interface AuthFormProps {
  mode: "login" | "register";
}


export function AuthForm({
  mode,
}: AuthFormProps) {

  const router = useRouter();
  const { setAuthenticatedUser } = useAuth();
  const isRegister = mode === "register";

  const [username, setUsername] =
    useState("");

  const [displayName, setDisplayName] =
    useState("");

  const [password, setPassword] =
    useState("");

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");


  async function handleSubmit(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (loading) return;

    setLoading(true);
    setError("");

    try {

      const payload = isRegister
        ? {
            username,
            display_name: displayName,
            password,
          }

        : {
            username,
            password,
          };

      const endpoint = isRegister
        ? "/api/auth/register"
        : "/api/auth/login";

      const response = await fetch(
        endpoint,
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json",
          },

          body: JSON.stringify(payload),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "操作失败，请稍后重试"
        );
      }

      setPassword("");

      if (isRegister) {

        router.replace("/login");

    } else {

        setAuthenticatedUser(data.user);
      
        router.replace("/studio");
      
        router.refresh();
      }

    } catch (err) {

      setError(
        err instanceof Error
          ? err.message
          : "请求失败，请稍后重试"
      );

    } finally {

      setLoading(false);
    }
  }


  return (
    <div className="flex min-h-screen items-center
                    justify-center bg-slate-100 p-6">

      <div className="w-full max-w-md rounded-3xl
                      border bg-white p-8 shadow-lg">

        <div className="mb-8 text-center">

          <div className="mx-auto mb-4 flex h-16 w-16
                          items-center justify-center
                          rounded-2xl bg-blue-100
                          text-2xl font-black text-blue-700">
            AI
          </div>

          <h1 className="text-2xl font-bold text-slate-900">
            AI 智能体创作工作室
          </h1>

          <p className="mt-3 text-sm text-slate-500">
            {isRegister
              ? "创建账号，开启你的智能体探索之旅"
              : "登录后开始创造自己的智能体"}
          </p>

        </div>

        <form
          onSubmit={handleSubmit}
          className="space-y-5"
        >

          {isRegister && (
            <div>
              <label
                htmlFor="displayName"
                className="mb-2 block text-sm font-medium"
              >
                昵称
              </label>

              <input
                id="displayName"
                type="text"
                value={displayName}
                onChange={(e) =>
                  setDisplayName(e.target.value)
                }
                placeholder="请输入你的昵称"
                required
                maxLength={50}
                className="w-full rounded-xl border
                           px-4 py-3 outline-none
                           focus:border-blue-500"
              />
            </div>
          )}

          <div>
            <label
              htmlFor="username"
              className="mb-2 block text-sm font-medium"
            >
              学生账号
            </label>

            <input
              id="username"
              type="text"
              value={username}
              onChange={(e) =>
                setUsername(e.target.value)
              }
              autoComplete="username"
              placeholder="请输入账号"
              required
              minLength={3}
              maxLength={50}
              pattern="[A-Za-z0-9_]+"
              className="w-full rounded-xl border
                         px-4 py-3 outline-none
                         focus:border-blue-500"
            />
          </div>

          <div>
            <label
              htmlFor="password"
              className="mb-2 block text-sm font-medium"
            >
              密码
            </label>

            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) =>
                setPassword(e.target.value)
              }
              autoComplete={
                isRegister
                  ? "new-password"
                  : "current-password"
              }
              placeholder="请输入密码"
              required
              minLength={isRegister ? 12 : 1}
              maxLength={128}
              className="w-full rounded-xl border
                         px-4 py-3 outline-none
                         focus:border-blue-500"
            />

            {isRegister && (
              <p className="mt-2 text-xs text-slate-500">
                密码至少需要12个字符
              </p>
            )}
          </div>

          {error && (

            <div
              role="alert"
              className="rounded-xl bg-red-50
                         p-3 text-sm text-red-600"
            >
              {error}
            </div>

          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-blue-600
                       py-3 font-medium text-white
                       hover:bg-blue-700
                       disabled:opacity-50"
          >

            {loading
              ? "正在处理..."
              : isRegister
                ? "创建账号"
                : "登录工作室"}

          </button>

        </form>

        <div className="mt-6 text-center text-sm
                        text-slate-500">

          {isRegister
            ? "已经拥有账号？"
            : "还没有账号？"}

          <Link
            href={isRegister ? "/login" : "/register"}
            className="ml-2 font-medium text-blue-600
                       hover:underline"
          >

            {isRegister ? "立即登录" : "注册账号"}

          </Link>

        </div>

      </div>
    </div>
  );
}