/**
 * API client layer for VibeInvesTradingAgents SPA.
 */

// Dynamically resolve API URL to support both local Web development and Android LAN debugging
export const API_BASE_URL = 
  import.meta.env.VITE_API_BASE_URL || 
  (typeof window !== "undefined" && window.location.hostname !== "localhost"
    ? `http://${window.location.hostname}:8000`
    : "http://localhost:8000");

export interface StartAnalysisRequest {
  ticker: string;
  trade_date: string;
  analysis_type: string;
  llm_name?: string;
}

export interface StageStatus {
  name: string;
  icon: string;
  status: "pending" | "active" | "done";
  report: string;
}

export interface TaskStatusResponse {
  task_id: string;
  ticker: string;
  trade_date: string;
  analysis_type: "stock" | "fund";
  is_running: boolean;
  is_complete: boolean;
  is_paused: boolean;
  error: string | null;
  current_stage: string;
  completed_stages: string[];
  stats: {
    llm_calls: number;
    tool_calls: number;
    tokens_in: number;
    tokens_out: number;
  };
  elapsed: number;
  stages: Record<string, StageStatus>;
  signal: string;
  final_state: Record<string, any>;
}

export interface HistoryEntry {
  ticker: string;
  date: string;
  path: string;
}

export interface LLMProvider {
  name: string;
  provider_type: string;
  base_url?: string;
  api_key: string;
  deep_think_llm: string;
  quick_think_llm: string;
}

async function request<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  const response = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export const api = {
  // ─── Analysis Tasks ────────────────────────────────────────────────────────
  startAnalysis: (req: StartAnalysisRequest) => 
    request<{ status: string; task_id: string }>("/api/v1/analysis/start", {
      method: "POST",
      body: JSON.stringify(req),
    }),

  getAnalysisStatus: (taskId: string) =>
    request<TaskStatusResponse>(`/api/v1/analysis/status/${taskId}`),

  pauseAnalysis: (taskId: string) =>
    request<{ status: string; message: string }>(`/api/v1/analysis/pause/${taskId}`, {
      method: "POST",
    }),

  resumeAnalysis: (taskId: string) =>
    request<{ status: string; message: string }>(`/api/v1/analysis/resume/${taskId}`, {
      method: "POST",
    }),

  // ─── History & Reports ──────────────────────────────────────────────────────
  getHistory: () =>
    request<HistoryEntry[]>("/api/v1/history"),

  getHistoryReport: (path: string) =>
    request<Record<string, any>>(`/api/v1/history/report?path=${encodeURIComponent(path)}`),

  // ─── LLM Config & Providers ──────────────────────────────────────────────────
  getProviders: () =>
    request<LLMProvider[]>("/api/v1/config/providers"),

  createProvider: (provider: LLMProvider) =>
    request<{ status: string; message: string }>("/api/v1/config/providers", {
      method: "POST",
      body: JSON.stringify(provider),
    }),

  updateProvider: (oldName: string, provider: LLMProvider) =>
    request<{ status: string; message: string }>(`/api/v1/config/providers/${encodeURIComponent(oldName)}`, {
      method: "PUT",
      body: JSON.stringify(provider),
    }),

  deleteProvider: (name: string) =>
    request<{ status: string; message: string }>(`/api/v1/config/providers/${encodeURIComponent(name)}`, {
      method: "DELETE",
    }),
};
