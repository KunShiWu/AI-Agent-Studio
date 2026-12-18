import {
    Suspense,
  } from "react";
  
  import type {
    ReactNode,
  } from "react";
  
  import {
    redirect,
  } from "next/navigation";
  
  import {
    getSessionUser,
  } from "@/lib/server/session";
  
  
  async function VerifiedPage({
    children,
  }: {
    children: ReactNode;
  }) {
  
    const session = await getSessionUser();
  
    if (session.status === "anonymous") {
  
      redirect("/login");
  
    }
  
    if (session.status === "error") {
  
      return (
        <div className="p-10 text-center">
  
          <h2 className="text-lg font-semibold">
            暂时无法验证登录状态
          </h2>
  
          <p className="mt-3 text-sm text-slate-500">
            请检查后端是否正常运行，
            然后刷新页面重试。
          </p>
  
        </div>
      );
    }
  
    return <>{children}</>;
  }
  
  
  export function ProtectedPage({
    children,
  }: {
    children: ReactNode;
  }) {
  
    return (
      <Suspense
        fallback={
          <div className="p-10 text-center
                          text-slate-500">
            正在验证登录身份...
          </div>
        }
      >
  
        <VerifiedPage>
          {children}
        </VerifiedPage>
  
      </Suspense>
    );
  }