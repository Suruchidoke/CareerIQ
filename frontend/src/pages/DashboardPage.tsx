import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Award,
  BriefcaseBusiness,
  CheckSquare,
  FileSearch,
  GraduationCap,
  Square,
  Target,
  UserCircle2,
} from "lucide-react";
import { api, ApiError } from "../services/api";
import type { DashboardOverview } from "../types";
import { Alert } from "../components/ui/Alert";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card, CardBody, CardHeader } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { LoadingSkeleton } from "../components/ui/LoadingSkeleton";
import { ProgressBar } from "../components/ui/ProgressBar";

export const DashboardPage: React.FC = () => {
  const [data, setData] = useState<DashboardOverview | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [togglingTaskId, setTogglingTaskId] = useState<number | null>(null);

  const loadDashboard = async () => {
    setLoading(true);
    setError(null);
    try {
      const overview = await api.getDashboard();
      setData(overview);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load dashboard.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    document.title = "Dashboard — CareerIQ";
    void loadDashboard();
  }, []);

  const handleQuickToggle = async (taskId: number) => {
    setTogglingTaskId(taskId);
    try {
      await api.toggleRoadmapTask(taskId);
      await loadDashboard();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not update task status.");
    } finally {
      setTogglingTaskId(null);
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <LoadingSkeleton lines={2} />
          <LoadingSkeleton lines={2} />
          <LoadingSkeleton lines={2} />
          <LoadingSkeleton lines={2} />
        </div>
        <LoadingSkeleton lines={5} />
      </div>
    );
  }

  if (error || !data) {
    return (
      <Alert variant="error" title="Could not load dashboard">
        {error || "Unknown error"}
      </Alert>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-navy-900">Career Progress Dashboard</h1>
          <p className="mt-1 text-sm text-slate-500">
            Target Role:{" "}
            <span className="font-semibold text-navy-900">
              {data.target_role || "Not selected yet"}
            </span>
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link to="/resumes">
            <Button variant="outline" size="sm">
              <FileSearch className="h-4 w-4" /> Upload Resume
            </Button>
          </Link>
          <Link to="/job-match">
            <Button size="sm">
              <BriefcaseBusiness className="h-4 w-4" /> Match a Job
            </Button>
          </Link>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardBody className="p-5">
            <div className="flex items-center justify-between text-xs font-medium text-slate-500">
              <span>Profile Completion</span>
              <UserCircle2 className="h-4 w-4 text-blue-600" />
            </div>
            <p className="mt-2 text-2xl font-bold text-navy-900">{data.profile_completion_pct}%</p>
            <div className="mt-3">
              <ProgressBar value={data.profile_completion_pct} tone="blue" />
            </div>
          </CardBody>
        </Card>

        <Card>
          <CardBody className="p-5">
            <div className="flex items-center justify-between text-xs font-medium text-slate-500">
              <span>Detected & Profile Skills</span>
              <Target className="h-4 w-4 text-indigo-600" />
            </div>
            <p className="mt-2 text-2xl font-bold text-navy-900">{data.skills_acquired_count}</p>
            <p className="mt-2 text-xs text-slate-500">
              Across {data.resumes_count} resume{data.resumes_count === 1 ? "" : "s"} & profile
            </p>
          </CardBody>
        </Card>

        <Card>
          <CardBody className="p-5">
            <div className="flex items-center justify-between text-xs font-medium text-slate-500">
              <span>Roadmap Progress</span>
              <GraduationCap className="h-4 w-4 text-emerald-600" />
            </div>
            <p className="mt-2 text-2xl font-bold text-navy-900">{data.roadmap_progress_pct}%</p>
            <p className="mt-2 text-xs text-slate-500">
              {data.roadmap_tasks_completed} of {data.roadmap_tasks_total} milestones done
            </p>
          </CardBody>
        </Card>

        <Card>
          <CardBody className="p-5">
            <div className="flex items-center justify-between text-xs font-medium text-slate-500">
              <span>Practice Assessments</span>
              <Award className="h-4 w-4 text-amber-600" />
            </div>
            <p className="mt-2 text-2xl font-bold text-navy-900">
              {data.assessments_completed > 0 ? `${data.average_assessment_score}%` : "—"}
            </p>
            <p className="mt-2 text-xs text-slate-500">
              {data.assessments_completed} attempt{data.assessments_completed === 1 ? "" : "s"} completed
            </p>
          </CardBody>
        </Card>
      </div>

      {/* Top Skills & Active Roadmap */}
      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-1">
          <CardHeader
            title="Your Recognized Skills"
            subtitle="Normalized from resume + profile"
            action={
              <Link to="/skill-gap" className="text-xs font-semibold text-blue-600 hover:underline">
                Gap Analysis
              </Link>
            }
          />
          <CardBody>
            {data.top_skills.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {data.top_skills.map((sk) => (
                  <Badge key={sk} tone="blue">
                    {sk}
                  </Badge>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-500">
                Upload a resume or add skills in your profile to populate your skill inventory.
              </p>
            )}
          </CardBody>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader
            title={data.active_roadmap ? data.active_roadmap.title : "Learning Roadmap"}
            subtitle={
              data.active_roadmap
                ? `${data.active_roadmap.completed_tasks}/${data.active_roadmap.total_tasks} tasks completed`
                : "Generate a step-by-step plan based on your target role"
            }
            action={
              <Link to="/roadmap" className="text-xs font-semibold text-blue-600 hover:underline">
                Open Roadmap
              </Link>
            }
          />
          <CardBody>
            {data.active_roadmap && data.active_roadmap.tasks.length > 0 ? (
              <div className="space-y-2.5">
                {data.active_roadmap.tasks.slice(0, 4).map((task) => (
                  <button
                    key={task.id}
                    type="button"
                    disabled={togglingTaskId === task.id}
                    onClick={() => handleQuickToggle(task.id)}
                    className="flex w-full items-center justify-between gap-3 rounded-xl border border-slate-200 px-4 py-3 text-left hover:bg-slate-50 transition-colors"
                  >
                    <div className="flex items-center gap-3 min-w-0">
                      {task.is_completed ? (
                        <CheckSquare className="h-4 w-4 shrink-0 text-emerald-600" />
                      ) : (
                        <Square className="h-4 w-4 shrink-0 text-slate-400" />
                      )}
                      <div className="min-w-0">
                        <p
                          className={`truncate text-sm font-medium ${
                            task.is_completed ? "line-through text-slate-400" : "text-navy-900"
                          }`}
                        >
                          {task.title}
                        </p>
                        <p className="text-xs text-slate-500">
                          Week {task.week_number} · {task.estimated_hours} hrs
                        </p>
                      </div>
                    </div>
                    <Badge tone={task.is_completed ? "emerald" : "slate"}>
                      {task.is_completed ? "Done" : task.priority}
                    </Badge>
                  </button>
                ))}
              </div>
            ) : (
              <EmptyState
                icon={<GraduationCap className="h-6 w-6" />}
                title="No learning roadmap yet"
                description="Run a skill gap check or generate a roadmap tailored to your target role."
                action={
                  <Link to="/roadmap">
                    <Button size="sm">Create Roadmap</Button>
                  </Link>
                }
              />
            )}
          </CardBody>
        </Card>
      </div>

      {/* Recent Resumes, Job Matches & Assessments */}
      <div className="grid gap-6 lg:grid-cols-3">
        <Card>
          <CardHeader
            title="Recent Resumes"
            action={
              <Link to="/resumes" className="text-xs font-semibold text-blue-600 hover:underline">
                View All
              </Link>
            }
          />
          <CardBody>
            {data.recent_resumes.length > 0 ? (
              <div className="space-y-3">
                {data.recent_resumes.map((r) => (
                  <div
                    key={r.id}
                    className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50/70 px-3.5 py-2.5"
                  >
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium text-navy-900">{r.original_filename}</p>
                      <p className="text-xs text-slate-500">
                        {r.extracted_skills.length} skills · {r.word_count} words
                      </p>
                    </div>
                    <Badge tone={r.completeness_score >= 75 ? "emerald" : "amber"}>
                      {r.completeness_score}%
                    </Badge>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-500">No resumes uploaded yet.</p>
            )}
          </CardBody>
        </Card>

        <Card>
          <CardHeader
            title="Saved Job Matches"
            action={
              <Link to="/job-match" className="text-xs font-semibold text-blue-600 hover:underline">
                Analyze Job
              </Link>
            }
          />
          <CardBody>
            {data.recent_job_matches.length > 0 ? (
              <div className="space-y-3">
                {data.recent_job_matches.map((jm) => (
                  <div
                    key={jm.id}
                    className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50/70 px-3.5 py-2.5"
                  >
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium text-navy-900">{jm.job_title}</p>
                      <p className="truncate text-xs text-slate-500">
                        {jm.company || jm.resume_filename}
                      </p>
                    </div>
                    <Badge tone={jm.overall_score >= 70 ? "emerald" : "blue"}>
                      {jm.overall_score}% est.
                    </Badge>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-500">No job matches analyzed yet.</p>
            )}
          </CardBody>
        </Card>

        <Card>
          <CardHeader
            title="Assessment History"
            action={
              <Link to="/assessments" className="text-xs font-semibold text-blue-600 hover:underline">
                Take Quiz
              </Link>
            }
          />
          <CardBody>
            {data.recent_assessments.length > 0 ? (
              <div className="space-y-3">
                {data.recent_assessments.map((a) => (
                  <div
                    key={a.id}
                    className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50/70 px-3.5 py-2.5"
                  >
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium text-navy-900">{a.category_name}</p>
                      <p className="text-xs text-slate-500">
                        {a.correct_count}/{a.total_questions} correct
                      </p>
                    </div>
                    <Badge tone={a.score_pct >= 75 ? "emerald" : "indigo"}>{a.score_pct}%</Badge>
                  </div>
                ))}
              </div>
            ) : (
              <div className="space-y-3">
                <p className="text-sm text-slate-500">No practice quizzes attempted yet.</p>
                <Link to="/assessments">
                  <Button variant="outline" size="sm">
                    Start Practice Quiz <ArrowRight className="h-3.5 w-3.5" />
                  </Button>
                </Link>
              </div>
            )}
          </CardBody>
        </Card>
      </div>
    </div>
  );
};
