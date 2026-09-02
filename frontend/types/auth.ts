export type UserRole = "admin" | "manager" | "engineer" | "analyst" | "viewer";

export interface AuthUser {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  organization_id: string;
}

export interface AuthResponse {
  user: AuthUser;
}
