export type UserRole = "student" | "teacher";

export interface AuthUser {
    id: string;
    username: string;
    display_name: string;
    role: UserRole;
    is_active: boolean;
}

export interface LoginRequest {
    username: string;
    password: string;
}

export interface RegisterRequest extends LoginRequest {
    display_name: string;
}

export interface BackendTokenResponse {
    access_token: string;
    token_type: string;
    expires_in: number;
    user: AuthUser;
}