export interface User {
  id: number;
  email: string;
  full_name: string;
  is_demo: boolean;
  subscription_tier: string;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface UserProfile {
  user_id: number;
  email: string;
  full_name: string;
  headline: string;
  education_level: string;
  institution: string;
  graduation_year: number | null;
  years_of_experience: number;
  current_role: string;
  target_role: string;
  interests: string[];
  self_reported_skills: string[];
  career_goals: string;
  location: string;
  completion_pct: number;
  subscription_tier: string;
  is_demo: boolean;
  updated_at: string;
}

export interface ExtractedSkill {
  skill_name: string;
  category: string;
  confidence: number;
  mention_count: number;
  matched_alias: string;
}

export interface ResumeSummary {
  id: number;
  original_filename: string;
  file_type: string;
  file_size_bytes: number;
  word_count: number;
  completeness_score: number;
  detected_sections: Record<string, boolean>;
  missing_sections: string[];
  keyword_suggestions: string[];
  quality_feedback: string[];
  extracted_skills: ExtractedSkill[];
  created_at: string;
}

export interface ResumeDetail extends ResumeSummary {
  extracted_text: string;
}

export interface MatchedSkillItem {
  skill_name: string;
  category: string;
  resume_confidence: number;
  jd_mentions: number;
}

export interface MissingSkillItem {
  skill_name: string;
  category: string;
  jd_mentions: number;
  priority: string;
}

export interface JobMatch {
  id: number;
  resume_id: number;
  resume_filename: string;
  job_description_id: number;
  job_title: string;
  company: string;
  overall_score: number;
  skill_coverage_score: number;
  tfidf_similarity_score: number;
  matched_skills: MatchedSkillItem[];
  missing_skills: MissingSkillItem[];
  relevant_experience: string[];
  suggestions: string[];
  methodology_note: string;
  disclaimer: string;
  created_at: string;
}

export interface SkillGapItem {
  skill_name: string;
  category: string;
  status: "Strong" | "Developing" | "Missing";
  importance: string;
  importance_weight: number;
  user_coverage: number;
  sources: string[];
}

export interface SkillGapResponse {
  role_slug: string;
  role_title: string;
  overall_readiness_score: number;
  strong_count: number;
  developing_count: number;
  missing_count: number;
  scoring_explanation: string;
  skills: SkillGapItem[];
  category_summary: {
    category: string;
    avg_coverage: number;
    skill_count: number;
    avg_importance: number;
  }[];
}

export interface RoadmapTask {
  id: number;
  order_index: number;
  week_number: number;
  skill_name: string;
  priority: string;
  title: string;
  description: string;
  estimated_hours: number;
  practice_task: string;
  project_idea: string;
  is_completed: boolean;
  completed_at: string | null;
}

export interface LearningRoadmap {
  id: number;
  target_role: string;
  title: string;
  summary: string;
  total_weeks: number;
  total_estimated_hours: number;
  completed_tasks: number;
  total_tasks: number;
  progress_pct: number;
  tasks: RoadmapTask[];
  created_at: string;
}

export interface CareerRole {
  id: number;
  slug: string;
  title: string;
  category: string;
  description: string;
  prerequisites: string[];
  core_skills: {
    name: string;
    category: string;
    importance: string;
    weight: number;
  }[];
  recommended_projects: string[];
  progression_next: string[];
  typical_entry_level: string;
  salary_note: string;
}

export interface MarketIntelligence {
  is_sample_data: boolean;
  live_api_configured: boolean;
  source_label: string;
  dataset_date: string;
  region: string;
  limitations_note: string;
  active_role_filter: string | null;
  available_roles: string[];
  role_salaries: {
    role_title: string;
    salary_min_usd: number;
    salary_max_usd: number;
    salary_midpoint_usd: number;
    avg_demand_index: number;
    avg_trend_pct: number;
    tracked_skills: number;
  }[];
  top_skills_by_demand: {
    skill_name: string;
    demand_index: number;
    trend_pct: number;
    roles_requiring: number;
  }[];
  fastest_growing_skills: {
    skill_name: string;
    trend_pct: number;
    demand_index: number;
  }[];
  role_clusters: {
    enabled: boolean;
    note: string;
    clusters: {
      cluster_id: number;
      roles: string[];
    }[];
  };
}

export interface AssessmentCategory {
  id: number;
  slug: string;
  name: string;
  description: string;
  difficulty_level: string;
  disclaimer: string;
  question_count: number;
}

export interface QuizQuestion {
  id: number;
  prompt: string;
  options: string[];
  difficulty: string;
}

export interface AssessmentAttempt {
  id: number;
  category_slug: string;
  category_name: string;
  score_pct: number;
  correct_count: number;
  total_questions: number;
  answers_detail: {
    question_id: number;
    prompt: string;
    options: string[];
    selected_index: number;
    correct_index: number;
    is_correct: boolean;
    explanation: string;
  }[];
  disclaimer: string;
  created_at: string;
}

export interface JobListingItem {
  id: string;
  title: string;
  company: string;
  location: string;
  experience_level: string;
  salary_note: string;
  source: string;
  external_url?: string | null;
  is_sample: boolean;
  description: string;
}

export interface JobListingsResponse {
  is_sample_data: boolean;
  source_label: string;
  note: string;
  jobs: JobListingItem[];
}

export interface GuestResumeAnalysis {
  original_filename: string;
  file_type: string;
  file_size_bytes: number;
  extracted_text: string;
  word_count: number;
  completeness_score: number;
  detected_sections: Record<string, boolean>;
  missing_sections: string[];
  keyword_suggestions: string[];
  quality_feedback: string[];
  extracted_skills: ExtractedSkill[];
  persisted: boolean;
}

export interface GuestRoadmap {
  target_role: string;
  title: string;
  summary: string;
  total_weeks: number;
  total_estimated_hours: number;
  tasks: {
    order_index: number;
    week_number: number;
    skill_name: string;
    priority: string;
    title: string;
    description: string;
    estimated_hours: number;
    practice_task: string;
    project_idea: string;
  }[];
  persisted: boolean;
}

export interface DashboardOverview {
  profile_completion_pct: number;
  skills_acquired_count: number;
  resumes_count: number;
  job_matches_count: number;
  roadmap_tasks_completed: number;
  roadmap_tasks_total: number;
  roadmap_progress_pct: number;
  assessments_completed: number;
  average_assessment_score: number;
  target_role: string;
  top_skills: string[];
  recent_resumes: ResumeSummary[];
  recent_job_matches: JobMatch[];
  recent_assessments: AssessmentAttempt[];
  active_roadmap: LearningRoadmap | null;
}
