import type {
  AssessmentAttempt,
  AssessmentCategory,
  AuthResponse,
  CareerRole,
  DashboardOverview,
  GuestResumeAnalysis,
  GuestRoadmap,
  JobListingsResponse,
  JobMatch,
  LearningRoadmap,
  MarketIntelligence,
  QuizQuestion,
  ResumeDetail,
  ResumeSummary,
  RoadmapTask,
  SkillGapResponse,
  User,
  UserProfile,
} from "../types";

const API_BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, "") || "";
const TOKEN_KEY = "careeriq_token";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});
  if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (typeof data?.detail === "string") {
        detail = data.detail;
      } else if (Array.isArray(data?.detail)) {
        detail = data.detail.map((e: { msg?: string }) => e.msg || "Validation error").join("; ");
      }
    } catch {
      // keep fallback message
    }
    throw new ApiError(detail, res.status);
  }

  if (res.status === 204) {
    return undefined as T;
  }
  return (await res.json()) as T;
}

export const api = {
  // Auth
  register: (payload: { email: string; full_name: string; password: string }) =>
    request<AuthResponse>("/api/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload: { email: string; password: string }) =>
    request<AuthResponse>("/api/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  logout: () => request<{ message: string }>("/api/auth/logout", { method: "POST" }),
  me: () => request<User>("/api/auth/me"),

  // Profile
  getProfile: () => request<UserProfile>("/api/profile"),
  updateProfile: (payload: Partial<UserProfile> & { full_name?: string }) =>
    request<UserProfile>("/api/profile", { method: "PUT", body: JSON.stringify(payload) }),
  deleteAccount: () => request<{ message: string }>("/api/profile/account", { method: "DELETE" }),

  // Dashboard
  getDashboard: () => request<DashboardOverview>("/api/dashboard/overview"),

  // Resumes
  uploadResume: (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    return request<ResumeDetail>("/api/resumes/upload", { method: "POST", body: formData });
  },
  listResumes: () => request<ResumeSummary[]>("/api/resumes"),
  getResume: (id: number) => request<ResumeDetail>(`/api/resumes/${id}`),
  deleteResume: (id: number) => request<{ message: string }>(`/api/resumes/${id}`, { method: "DELETE" }),

  // Job Match
  analyzeJob: (payload: { resume_id: number; title: string; company: string; job_description: string }) =>
    request<JobMatch>("/api/jobs/analyze", { method: "POST", body: JSON.stringify(payload) }),
  listJobMatches: () => request<JobMatch[]>("/api/jobs"),
  deleteJobMatch: (id: number) => request<{ message: string }>(`/api/jobs/${id}`, { method: "DELETE" }),

  // Skill Gap
  getSkillGap: (roleSlug?: string) =>
    request<SkillGapResponse>(
      roleSlug ? `/api/skills/gap-analysis?role_slug=${encodeURIComponent(roleSlug)}` : "/api/skills/gap-analysis"
    ),

  // Roadmaps
  generateRoadmap: (payload: { target_role: string; weekly_hours: number }) =>
    request<LearningRoadmap>("/api/roadmaps/generate", { method: "POST", body: JSON.stringify(payload) }),
  listRoadmaps: () => request<LearningRoadmap[]>("/api/roadmaps"),
  toggleRoadmapTask: (taskId: number) =>
    request<RoadmapTask>(`/api/roadmaps/tasks/${taskId}/toggle`, { method: "PATCH" }),
  deleteRoadmap: (id: number) => request<{ message: string }>(`/api/roadmaps/${id}`, { method: "DELETE" }),

  // Careers
  listCareerRoles: () => request<CareerRole[]>("/api/careers/roles"),
  compareCareerRoles: (slugs: string[]) =>
    request<{
      roles: CareerRole[];
      shared_skills: string[];
      unique_skills_by_role: Record<string, string[]>;
    }>(`/api/careers/compare?slugs=${encodeURIComponent(slugs.join(","))}`),

  // Market Intelligence
  getMarketIntelligence: (role?: string) =>
    request<MarketIntelligence>(
      role ? `/api/market/intelligence?role=${encodeURIComponent(role)}` : "/api/market/intelligence"
    ),

  // Assessments
  listAssessmentCategories: () => request<AssessmentCategory[]>("/api/assessments/categories"),
  getAssessmentQuestions: (slug: string) => request<QuizQuestion[]>(`/api/assessments/${slug}/questions`),
  submitAssessment: (payload: { category_slug: string; answers: Record<number, number> }) =>
    request<AssessmentAttempt>("/api/assessments/submit", { method: "POST", body: JSON.stringify(payload) }),
  getAssessmentHistory: () => request<AssessmentAttempt[]>("/api/assessments/history"),

  // Plans
  getPlans: () =>
    request<{
      billing_enabled: boolean;
      ads_enabled: boolean;
      note: string;
      tiers: { id: string; name: string; price_label: string; status: string; features: string[] }[];
    }>("/api/plans"),

  // Guest / Public Tools (No Login Required)
  listJobListings: (query?: string, source: "auto" | "live" | "sample" = "auto") => {
    const params = new URLSearchParams();
    if (query) params.set("q", query);
    if (source) params.set("source", source);
    return request<JobListingsResponse>(`/api/public/jobs/listings?${params.toString()}`);
  },
  listSampleResumes: () =>
    request<{ id: string; label: string; target_role: string; text: string }[]>("/api/public/sample-resumes"),
  publicResumeAnalyzeText: (payload: { resume_text: string; filename?: string; target_role?: string }) =>
    request<GuestResumeAnalysis>("/api/public/resume-analyze-text", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  publicResumeAnalyze: (file: File, targetRole?: string) => {
    const formData = new FormData();
    formData.append("file", file);
    const qs = targetRole ? `?target_role=${encodeURIComponent(targetRole)}` : "";
    return request<GuestResumeAnalysis>(`/api/public/resume-analyze${qs}`, {
      method: "POST",
      body: formData,
    });
  },
  publicJobMatch: (payload: {
    resume_text: string;
    title: string;
    company: string;
    job_description: string;
  }) =>
    request<Omit<JobMatch, "id" | "resume_id" | "resume_filename" | "job_description_id" | "created_at"> & { persisted: boolean }>(
      "/api/public/job-match",
      { method: "POST", body: JSON.stringify(payload) }
    ),
  publicSkillGap: (payload: { role_slug: string; skills: string[]; resume_text: string }) =>
    request<SkillGapResponse>("/api/public/skill-gap", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  publicRoadmap: (payload: {
    target_role: string;
    weekly_hours: number;
    skills: string[];
    resume_text: string;
  }) =>
    request<GuestRoadmap>("/api/public/roadmap", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  publicScoreAssessment: (payload: { category_slug: string; answers: Record<number, number> }) =>
    request<Omit<AssessmentAttempt, "created_at"> & { persisted: boolean }>(
      "/api/public/assessments/score",
      { method: "POST", body: JSON.stringify(payload) }
    ),
};
