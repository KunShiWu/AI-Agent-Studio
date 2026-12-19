"use client";

import {
  Suspense,
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
  useRef,
} from "react";

import type { ReactNode } from "react";

import { usePathname } from "next/navigation";

import type {
  AuthUser,
} from "@/lib/auth-types";


type AuthStatus =
  | "loading"
  | "authenticated"
  | "anonymous"
  | "error";


interface AuthContextValue {

  user: AuthUser | null;

  status: AuthStatus;

  refresh: () => Promise<void>;

  setAuthenticatedUser: (
    user: AuthUser,
  ) => void;

  logout: () => Promise<void>;
}


const AuthContext =
  createContext<AuthContextValue | null>(
    null
  );


  export function AuthProvider({ children }: { children: ReactNode }) {
    return (
      <Suspense fallback={<p role="status">正在加载工作室……</p>}>
        <AuthProviderContent>{children}</AuthProviderContent>
      </Suspense>
    );
  }
  
  function AuthProviderContent({ children }: { children: ReactNode }) {
    const pathname = usePathname();

  const [user, setUser] =
    useState<AuthUser | null>(null);

  const [status, setStatus] =
    useState<AuthStatus>("loading");

  const controllerRef =
    useRef<AbortController | null>(null);

    const requestSession = useCallback(async (): Promise<{
        user: AuthUser | null;
        status: AuthStatus;
        controller: AbortController;
      }> => {
        controllerRef.current?.abort();
      
        const controller = new AbortController();
      
        controllerRef.current = controller;
      
        try {
      
          const response = await fetch(
            "/api/auth/me",
            {
              cache: "no-store",
              signal: controller.signal,
            }
          );
      
          if (response.status === 401) {
      
            return {
              user: null,
              status: "anonymous",
              controller,
            };
          }
      
          if (!response.ok) {
            throw new Error("获取用户信息失败");
          }
      
          const data: AuthUser = await response.json();
      
          return {
            user: data,
            status: "authenticated",
            controller,
          };
      
        } catch {
      
          return {
            user: null,
            status: "error",
            controller,
          };
        }
      
      }, []);
      
      
      const refresh = useCallback(async () => {
      
        const result = await requestSession();
      
        if (result.controller.signal.aborted) {
          return;
        }
      
        setUser(result.user);
        setStatus(result.status);
      
      }, [requestSession]);


  const setAuthenticatedUser =
    useCallback((currentUser: AuthUser) => {

      controllerRef.current?.abort();

      setUser(currentUser);

      setStatus("authenticated");

    }, []);


  const logout = useCallback(async () => {

    const response = await fetch(
      "/api/auth/logout",
      {
        method: "POST",
      }
    );

    if (!response.ok) {
      throw new Error("退出登录失败");
    }

    controllerRef.current?.abort();

    setUser(null);

    setStatus("anonymous");

  }, []);


  useEffect(() => {

    void requestSession().then((result) => {
  
      if (result.controller.signal.aborted) {
        return;
      }
  
      setUser(result.user);
      setStatus(result.status);
  
    });
  
    function handleFocus() {
  
      void refresh();
  
    }
  
    window.addEventListener(
      "focus",
      handleFocus,
    );
  
    return () => {
  
      controllerRef.current?.abort();
  
      window.removeEventListener(
        "focus",
        handleFocus,
      );
  
    };
  
  }, [pathname, requestSession, refresh]);
  return (
    <AuthContext.Provider
      value={{
        user,
        status,
        refresh,
        setAuthenticatedUser,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}


export function useAuth() {

  const context = useContext(AuthContext);

  if (!context) {
    throw new Error(
      "useAuth 必须在 AuthProvider 内使用"
    );
  }

  return context;
}