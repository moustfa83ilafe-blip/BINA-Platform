const API_URL = import.meta.env.VITE_API_URL ?? "/api/v1";

async function request<T>(path: string, token: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
      ...(init.headers ?? {}),
    },
  });
  if (!response.ok) {
    let message = "تعذر تنفيذ الطلب";
    try {
      const body = await response.json();
      const detail = body?.detail;
      if (typeof detail === "string") {
        message = detail;
      } else if (Array.isArray(detail)) {
        message = detail.map((item: unknown) => {
          if (typeof item === "string") return item;
          if (item && typeof item === "object") {
            const error = item as { loc?: unknown[]; msg?: unknown };
            const location = Array.isArray(error.loc) ? error.loc.filter(part => part !== "body").join(".") : "";
            const description = typeof error.msg === "string" ? error.msg : "Invalid value";
            return location ? `${location}: ${description}` : description;
          }
          return String(item);
        }).join("؛ ");
      }
    } catch { /* use fallback */ }
    throw new Error(message);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export type Profile = {
  id: string;
  organization_id: string;
  full_name_ar: string;
  full_name_en?: string | null;
  email: string;
  role: string;
};

export type ModuleKey =
  | "buildings" | "spaces" | "assets" | "maintenance"
  | "work-orders" | "inventory" | "contracts" | "users" | "work-order-materials" | "audit-logs";

const modulePaths: Record<ModuleKey, string> = {
  buildings: "/buildings/",
  spaces: "/spaces/",
  assets: "/assets/",
  maintenance: "/maintenance/",
  "work-orders": "/work-orders/",
  inventory: "/inventory/",
  contracts: "/contracts/",
  users: "/users/",
  "work-order-materials": "/work-order-materials/",
  "audit-logs": "/audit-logs/",
};

export async function login(organizationCode: string, email: string, password: string) {
  return request<{ access_token: string; user: Profile }>("/auth/login", "", {
    method: "POST",
    headers: {},
    body: JSON.stringify({ organization_code: organizationCode, username: email, password }),
  });
}

export function getProfile(token: string) {
  return request<Profile>("/auth/me", token);
}

export async function getModuleData(token: string, organizationId: string, module: ModuleKey) {
  const needsOrg = !["contracts", "users", "audit-logs"].includes(module);
  const query = needsOrg ? `?organization_id=${encodeURIComponent(organizationId)}` : "";
  return request<Record<string, unknown>[]>(modulePaths[module] + query, token);
}

export function createModule(token: string, organizationId: string, module: ModuleKey, data: Record<string, unknown>) {
  const query = module === "spaces" ? `?organization_id=${encodeURIComponent(organizationId)}` : "";
  return request(modulePaths[module] + query, token, { method: "POST", body: JSON.stringify(data) });
}

export function createUser(token: string, data: Record<string, unknown>) {
  return request("/users/", token, { method: "POST", body: JSON.stringify(data) });
}

export function createContract(token: string, data: Record<string, unknown>) {
  return request("/contracts/", token, { method: "POST", body: JSON.stringify(data) });
}

export function deleteContract(token: string, id: string) {
  return request<void>(`/contracts/${id}`, token, { method: "DELETE" });
}

export function updateModule(token: string, module: ModuleKey, id: string, data: Record<string, unknown>) {
  return request(`/records/${module}/${id}`, token, { method: "PUT", body: JSON.stringify(data) });
}

export function deleteModule(token: string, module: ModuleKey, id: string) {
  return request<void>(`/records/${module}/${id}`, token, { method: "DELETE" });
}

export function updateUser(token: string, id: string, data: Record<string, unknown>) {
  return request(`/users/${id}`, token, { method: "PATCH", body: JSON.stringify(data) });
}

export function updateContract(token: string, id: string, data: Record<string, unknown>) {
  return request(`/contracts/${id}`, token, { method: "PATCH", body: JSON.stringify(data) });
}

export type DashboardSummary = {
  buildings: number;
  spaces: number;
  assets: number;
  users: number;
  open_maintenance: number;
  active_work_orders: number;
  low_stock_items: number;
  contracts_expiring: number;
};

export function getDashboardSummary(token: string) {
  return request<DashboardSummary>("/dashboard/summary", token);
}


export type NotificationItem = {
  id: string;
  title_ar: string | null;
  title_en: string | null;
  title_fr: string | null;
  message: string | null;
  message_en: string | null;
  message_fr: string | null;
  notification_type: string | null;
  is_read: boolean;
  created_at: string;
};

export function getNotifications(token: string) {
  return request<NotificationItem[]>("/notifications/?limit=30", token);
}

export function getUnreadNotificationCount(token: string) {
  return request<{ unread_count: number }>("/notifications/unread-count", token);
}

export function markNotificationRead(token: string, id: string) {
  return request<NotificationItem>(`/notifications/${id}/read`, token, { method: "PATCH" });
}

export function markAllNotificationsRead(token: string) {
  return request<{ updated: number }>("/notifications/read-all", token, { method: "POST" });
}


export type AttachmentItem = {
  id: string;
  uploaded_by: string;
  entity_type: string;
  entity_id: string;
  original_filename: string;
  content_type: string;
  file_size: number;
  created_at: string;
};

export function getAttachments(token: string, entityType: string, entityId: string) {
  const query = `?entity_type=${encodeURIComponent(entityType)}&entity_id=${encodeURIComponent(entityId)}`;
  return request<AttachmentItem[]>(`/attachments/${query}`, token);
}

export async function uploadAttachment(token: string, entityType: string, entityId: string, file: File) {
  const form = new FormData();
  form.append("file", file);
  const query = `?entity_type=${encodeURIComponent(entityType)}&entity_id=${encodeURIComponent(entityId)}`;
  const response = await fetch(`${API_URL}/attachments/${query}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: form,
  });
  if (!response.ok) {
    let message = "تعذر رفع الملف";
    try { const body = await response.json(); message = body.detail ?? message; } catch { /* fallback */ }
    throw new Error(message);
  }
  return response.json() as Promise<AttachmentItem>;
}

export async function downloadAttachment(token: string, id: string) {
  const response = await fetch(`${API_URL}/attachments/${encodeURIComponent(id)}/download`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!response.ok) throw new Error("تعذر تنزيل المرفق");
  return response.blob();
}

export function deleteAttachment(token: string, id: string) {
  return request<void>(`/attachments/${encodeURIComponent(id)}`, token, { method: "DELETE" });
}


export async function exportModuleCsv(token: string, resource: string) {
  const response = await fetch(`${API_URL}/reports/export/${encodeURIComponent(resource)}`, {
    headers: { Authorization: `Bearer ${token}`, Accept: "text/csv" },
  });
  if (!response.ok) {
    let message = "تعذر تصدير التقرير";
    try { const body = await response.json(); message = body.detail ?? message; } catch { /* fallback */ }
    throw new Error(message);
  }
  return response.blob();
}
