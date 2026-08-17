// API client for connecting to the backend API.
import type { User } from "./schema";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

class APIClient {
  private token: string | null = null;

  setToken(token: string | null) {
    this.token = token;
  }

  getToken(): string | null {
    return this.token;
  }

  private async request<T>(
    method: string,
    endpoint: string,
    body?: Record<string, unknown>
  ): Promise<T> {
    const headers: HeadersInit = {
      "Content-Type": "application/json",
    };

    if (this.token) {
      headers["Authorization"] = `Bearer ${this.token}`;
    }

    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method,
        headers,
        credentials: "omit",
        mode: "cors",
        body: body ? JSON.stringify(body) : undefined,
      });

      if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(error.detail || error.message || `API Error: ${response.status}`);
      }

      if (response.status === 204) {
        return undefined as T;
      }

      const text = await response.text();
      if (!text) {
        return undefined as T;
      }

      return JSON.parse(text) as T;
    } catch (err) {
      if (err instanceof TypeError && err.message.includes("Failed to fetch")) {
        throw new Error("Network error - check if backend is running and CORS is configured");
      }
      throw err;
    }
  }

  // Auth endpoints
  async login(email: string, password: string): Promise<{ accessToken: string; user: User }> {
    return this.request("POST", "/auth/login", { email, password });
  }

  async logout(): Promise<void> {
    await this.request("POST", "/auth/logout");
    this.setToken(null);
  }

  async forgotPassword(email: string): Promise<{ message: string }> {
    return this.request("POST", "/auth/forgot-password", { email });
  }

  async resetPassword(token: string, newPassword: string): Promise<{ message: string }> {
    return this.request("POST", "/auth/reset-password", { token, newPassword });
  }

  async getCurrentUser(): Promise<User> {
    return this.request("GET", "/auth/me");
  }

  // User endpoints
  async listUsers(params?: { page?: number; limit?: number }): Promise<{ data: User[]; total: number }> {
    const query = new URLSearchParams();
    if (params?.page) query.append("page", params.page.toString());
    if (params?.limit) query.append("limit", params.limit.toString());
    const queryStr = query.toString() ? `?${query.toString()}` : "";
    const response = await this.request<{ items?: User[]; data?: User[]; total?: number }>("GET", `/users${queryStr}`);
    return {
      data: response.items ?? response.data ?? [],
      total: response.total ?? 0,
    };
  }

  async getUser(userId: string): Promise<User> {
    return this.request("GET", `/users/${userId}`);
  }

  async createUser(data: Partial<User> & { password: string }): Promise<User> {
    return this.request("POST", "/users", data);
  }

  async updateUser(userId: string, data: Partial<User>): Promise<User> {
    return this.request("PATCH", `/users/${userId}`, data);
  }

  async deleteUser(userId: string): Promise<void> {
    await this.request("DELETE", `/users/${userId}`);
  }

  async deactivateUser(userId: string): Promise<User> {
    return this.request("PATCH", `/users/${userId}/deactivate`);
  }

  async changePassword(userId: string, currentPassword: string, newPassword: string): Promise<{ message: string }> {
    return this.request("PATCH", `/users/${userId}/password`, { currentPassword, newPassword });
  }

  // Project endpoints
  async listProjects(params?: { page?: number; limit?: number; isArchived?: boolean }): Promise<{ data: unknown[]; total: number }> {
    const query = new URLSearchParams();
    if (params?.page) query.append("page", params.page.toString());
    if (params?.limit) query.append("limit", params.limit.toString());
    if (params?.isArchived !== undefined) query.append("isArchived", String(params.isArchived));
    const queryStr = query.toString() ? `?${query.toString()}` : "";
    const response = await this.request<{ items?: unknown[]; data?: unknown[]; total?: number }>("GET", `/projects${queryStr}`);
    return {
      data: response.items ?? response.data ?? [],
      total: response.total ?? 0,
    };
  }

  async getProject(projectId: string): Promise<unknown> {
    return this.request("GET", `/projects/${projectId}`);
  }

  async createProject(data: Record<string, unknown>): Promise<unknown> {
    return this.request("POST", "/projects", data);
  }

  async updateProject(projectId: string, data: Record<string, unknown>): Promise<unknown> {
    return this.request("PATCH", `/projects/${projectId}`, data);
  }

  async archiveProject(projectId: string): Promise<unknown> {
    return this.request("PATCH", `/projects/${projectId}/archive`);
  }

  async deleteProject(projectId: string): Promise<void> {
    await this.request("DELETE", `/projects/${projectId}`);
  }

  // Standup endpoints
  async listStandups(params?: { page?: number; limit?: number; date?: string; projectId?: string; userId?: string; status?: string }): Promise<{ data: unknown[]; total: number }> {
    const query = new URLSearchParams();
    if (params?.page) query.append("page", params.page.toString());
    if (params?.limit) query.append("limit", params.limit.toString());
    if (params?.date) query.append("date", params.date);
    if (params?.projectId) query.append("projectId", params.projectId);
    if (params?.userId) query.append("userId", params.userId);
    if (params?.status) query.append("status", params.status);
    const queryStr = query.toString() ? `?${query.toString()}` : "";
    const response = await this.request<{ items?: unknown[]; data?: unknown[]; total?: number }>("GET", `/standups${queryStr}`);
    return {
      data: response.items ?? response.data ?? [],
      total: response.total ?? 0,
    };
  }

  async getStandup(standupId: string): Promise<unknown> {
    return this.request("GET", `/standups/${standupId}`);
  }

  async createStandup(data: Record<string, unknown>): Promise<unknown> {
    return this.request("POST", "/standups", data);
  }

  async updateStandup(standupId: string, data: Record<string, unknown>): Promise<unknown> {
    return this.request("PATCH", `/standups/${standupId}`, data);
  }

  async deleteStandup(standupId: string): Promise<void> {
    await this.request("DELETE", `/standups/${standupId}`);
  }

  async resolveStandupBlocker(standupId: string): Promise<unknown> {
    return this.request("PATCH", `/standups/${standupId}/resolve-blocker`);
  }

  async acknowledgeStandupBlocker(standupId: string): Promise<unknown> {
    return this.request("PATCH", `/standups/${standupId}/acknowledge-blocker`);
  }

  async addPmNote(standupId: string, content: string): Promise<unknown> {
    return this.request("POST", `/standups/${standupId}/notes`, { content });
  }

  // Notifications endpoints
  async listNotifications(): Promise<{ data: unknown[]; total: number }> {
    const response = await this.request<{ items?: unknown[]; data?: unknown[]; total?: number; unreadCount?: number }>("GET", "/notifications");
    return {
      data: response.items ?? response.data ?? [],
      total: response.total ?? 0,
    };
  }

  async listAuditLogs(params?: { page?: number; limit?: number; actorUserId?: string; action?: string; entityType?: string }): Promise<{ items: unknown[]; total: number }> {
    const query = new URLSearchParams();
    if (params?.page) query.append("page", params.page.toString());
    if (params?.limit) query.append("limit", params.limit.toString());
    if (params?.actorUserId) query.append("actorUserId", params.actorUserId);
    if (params?.action) query.append("action", params.action);
    if (params?.entityType) query.append("entityType", params.entityType);
    const queryStr = query.toString() ? `?${query.toString()}` : "";
    return this.request("GET", `/audit-logs${queryStr}`);
  }

  async getPreferences(userId: string): Promise<unknown> {
    return this.request("GET", `/users/${userId}/preferences`);
  }

  async updatePreferences(userId: string, data: Record<string, unknown>): Promise<unknown> {
    return this.request("PATCH", `/users/${userId}/preferences`, data);
  }

  async markNotificationAsRead(notificationId: string): Promise<void> {
    await this.request("PATCH", `/notifications/${notificationId}/read`);
  }

  async markAllNotificationsAsRead(): Promise<void> {
    await this.request("PATCH", "/notifications/read-all");
  }

  // Reports endpoints
  async getComplianceReport(params: { startDate: string; endDate: string; projectId?: string }): Promise<unknown> {
    const query = new URLSearchParams({ startDate: params.startDate, endDate: params.endDate });
    if (params.projectId) query.append("projectId", params.projectId);
    return this.request("GET", `/reports/compliance?${query.toString()}`);
  }

  async getBlockerFrequencyReport(params: { startDate: string; endDate: string; projectId?: string; userId?: string }): Promise<unknown> {
    const query = new URLSearchParams({ startDate: params.startDate, endDate: params.endDate });
    if (params.projectId) query.append("projectId", params.projectId);
    if (params.userId) query.append("userId", params.userId);
    return this.request("GET", `/reports/blocker-frequency?${query.toString()}`);
  }

  async getWeeklySummaryReport(params: { startDate: string; endDate: string; projectId?: string }): Promise<unknown> {
    const query = new URLSearchParams({ startDate: params.startDate, endDate: params.endDate });
    if (params.projectId) query.append("projectId", params.projectId);
    return this.request("GET", `/reports/weekly-summary?${query.toString()}`);
  }

  // Settings endpoints
  async getSettings(): Promise<unknown> {
    return this.request("GET", "/settings");
  }

  async updateSettings(data: Record<string, unknown>): Promise<unknown> {
    return this.request("PATCH", "/settings", data);
  }

  // Health check
  async health(): Promise<{ status: string; version: string; env: string }> {
    return fetch("http://localhost:3000/health").then((res) => res.json());
  }
}

// Export singleton instance
export const apiClient = new APIClient();

// Restore token from localStorage if available
if (typeof window !== "undefined") {
  const token = localStorage.getItem("auth_token");
  if (token) {
    apiClient.setToken(token);
  }
}
