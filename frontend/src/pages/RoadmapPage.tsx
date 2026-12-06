import React, { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { CheckSquare, Clock, GraduationCap, Square, Trash2 } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useGuestWorkspace } from "../context/GuestWorkspaceContext";
import { api, ApiError } from "../services/api";
import type { CareerRole, GuestRoadmap, LearningRoadmap } from "../types";
import { Alert } from "../components/ui/Alert";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card, CardBody, CardHeader } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { LoadingSkeleton } from "../components/ui/LoadingSkeleton";
import { ProgressBar } from "../components/ui/ProgressBar";

export const RoadmapPage: React.FC = () => {
  const { user } = useAuth();
  const { guestResume, guestSkills } = useGuestWorkspace();
  const [searchParams] = useSearchParams();
  const queryRole = searchParams.get("role") || "";

  const [roles, setRoles] = useState<CareerRole[]>([]);
  const [roadmaps, setRoadmaps] = useState<LearningRoadmap[]>([]);
  const [activeSaved, setActiveSaved] = useState<LearningRoadmap | null>(null);
  const [guestRoadmap, setGuestRoadmap] = useState<GuestRoadmap | null>(null);
  const [guestCompleted, setGuestCompleted] = useState<Record<number, boolean>>({});

  const [targetRole, setTargetRole] = useState(queryRole || "Data Analyst");
  const [weeklyHours, setWeeklyHours] = useState(8);

  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [togglingId, setTogglingId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadData = async (selectId?: number) => {
    setLoading(true);
    setError(null);
    try {
      const rList = await api.listCareerRoles();
      setRoles(rList);
      if (queryRole && rList.some((r) => r.title.toLowerCase() === queryRole.toLowerCase())) {
        setTargetRole(queryRole);
      } else if (rList.length > 0 && !targetRole) {
        setTargetRole(rList[0].title);
      }

      if (user) {
        const rmList = await api.listRoadmaps();
        setRoadmaps(rmList);
        if (selectId) {
          setActiveSaved(rmList.find((r) => r.id === selectId) || rmList[0] || null);
        } else {
          setActiveSaved(rmList[0] || null);
        }
      } else if (!guestRoadmap) {
        // Generate an immediate preview roadmap for guests
        const preview = await api.publicRoadmap({
          target_role: queryRole || rList[0]?.title || "Data Analyst",
          weekly_hours: weeklyHours,
          skills: guestSkills,
          resume_text: guestResume?.extracted_text || "",
        });
        setGuestRoadmap(preview);
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load learning roadmaps.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    document.title = "Learning Roadmap — CareerIQ";
    void loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setGenerating(true);
    setError(null);
    try {
      if (user) {
        const created = await api.generateRoadmap({
          target_role: targetRole,
          weekly_hours: weeklyHours,
        });
        await loadData(created.id);
      } else {
        const created = await api.publicRoadmap({
          target_role: targetRole,
          weekly_hours: weeklyHours,
          skills: guestSkills,
          resume_text: guestResume?.extracted_text || "",
        });
        setGuestRoadmap(created);
        setGuestCompleted({});
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not generate roadmap.");
    } finally {
      setGenerating(false);
    }
  };

  const handleToggleTask = async (taskId: number) => {
    if (!user) {
      setGuestCompleted((prev) => ({ ...prev, [taskId]: !prev[taskId] }));
      return;
    }
    setTogglingId(taskId);
    try {
      await api.toggleRoadmapTask(taskId);
      await loadData(activeSaved?.id);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to update task.");
    } finally {
      setTogglingId(null);
    }
  };

  const handleDeleteRoadmap = async (id: number) => {
    try {
      await api.deleteRoadmap(id);
      await loadData();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to delete roadmap.");
    }
  };

  const displayRoadmap = user ? activeSaved : guestRoadmap;
  const completedCount = user
    ? activeSaved?.completed_tasks || 0
    : (guestRoadmap?.tasks.filter((t) => guestCompleted[t.order_index]).length || 0);
  const totalCount = displayRoadmap?.tasks.length || 0;
  const progressPct = totalCount > 0 ? Math.round((completedCount / totalCount) * 100) : 0;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-navy-900">
          Personalized Learning Roadmap
        </h1>
        <p className="mt-1.5 text-base text-slate-600">
          Ordered weekly milestones tailored to your skill gaps, with effort hours, practice tasks, and project ideas.
        </p>
      </div>

      {!user && (
        <Alert variant="info" title="Guest Roadmap Preview">
          You can generate and test roadmaps right away.{" "}
          <Link to="/auth?mode=register" className="font-semibold underline">Create a free account</Link> to save your milestone checkboxes across devices.
        </Alert>
      )}

      {error && <Alert variant="error">{error}</Alert>}

      <Card>
        <CardBody>
          <form onSubmit={handleGenerate} className="flex flex-wrap items-end gap-4">
            <div className="min-w-[220px] flex-1">
              <label className="block text-sm font-semibold text-slate-700">Target Role</label>
              <select
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
                className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm"
              >
                {roles.map((r) => (
                  <option key={r.slug} value={r.title}>
                    {r.title}
                  </option>
                ))}
              </select>
            </div>
            <div className="w-56">
              <label className="block text-sm font-semibold text-slate-700">
                Weekly Study Budget (hrs/week)
              </label>
              <input
                type="number"
                min={2}
                max={40}
                value={weeklyHours}
                onChange={(e) => setWeeklyHours(Number(e.target.value) || 8)}
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
              />
            </div>
            <Button type="submit" size="lg" loading={generating}>
              Generate Personalized Roadmap
            </Button>
          </form>
        </CardBody>
      </Card>

      {loading ? (
        <LoadingSkeleton lines={6} />
      ) : !displayRoadmap ? (
        <EmptyState
          icon={<GraduationCap className="h-6 w-6" />}
          title="No learning roadmap yet"
          description="Choose a target role and study budget above to generate your weekly roadmap."
        />
      ) : (
        <div className={`grid gap-6 ${user && roadmaps.length > 0 ? "lg:grid-cols-4" : ""}`}>
          {user && roadmaps.length > 0 && (
            <Card className="lg:col-span-1 h-fit">
              <CardHeader title="Your Saved Roadmaps" />
              <CardBody className="space-y-2.5 p-4">
                {roadmaps.map((rm) => (
                  <div
                    key={rm.id}
                    className={`flex items-center justify-between gap-2 rounded-xl border p-3.5 ${
                      activeSaved?.id === rm.id ? "border-blue-500 bg-blue-50/50" : "border-slate-200"
                    }`}
                  >
                    <button
                      type="button"
                      onClick={() => setActiveSaved(rm)}
                      className="min-w-0 flex-1 text-left"
                    >
                      <p className="truncate text-base font-semibold text-navy-900">{rm.target_role}</p>
                      <p className="text-sm text-slate-500">
                        {rm.completed_tasks}/{rm.total_tasks} done · {rm.total_weeks}w
                      </p>
                    </button>
                    <button
                      type="button"
                      onClick={() => void handleDeleteRoadmap(rm.id)}
                      className="rounded-lg p-2 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                      aria-label={`Delete roadmap ${rm.title}`}
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                ))}
              </CardBody>
            </Card>
          )}

          <div className={`space-y-4 ${user && roadmaps.length > 0 ? "lg:col-span-3" : ""}`}>
            <Card>
              <CardHeader
                title={displayRoadmap.title}
                subtitle={displayRoadmap.summary}
                action={
                  <Badge tone="blue">
                    {displayRoadmap.total_weeks} Weeks · {displayRoadmap.total_estimated_hours} hrs
                  </Badge>
                }
              />
              <CardBody>
                <ProgressBar
                  value={progressPct}
                  label={`Overall Milestone Completion (${completedCount} of ${totalCount})`}
                  tone="emerald"
                />
              </CardBody>
            </Card>

            <div className="space-y-4">
              {displayRoadmap.tasks.map((task) => {
                const taskId = "id" in task ? task.id : task.order_index;
                const isCompleted = "is_completed" in task ? task.is_completed : !!guestCompleted[task.order_index];
                return (
                  <Card
                    key={taskId}
                    className={isCompleted ? "border-emerald-200 bg-emerald-50/20" : ""}
                  >
                    <CardBody className="p-6">
                      <div className="flex items-start gap-4">
                        <button
                          type="button"
                          disabled={togglingId === taskId}
                          onClick={() => void handleToggleTask(taskId)}
                          className="mt-0.5 text-slate-500 hover:text-blue-600"
                          aria-label={`Mark ${task.title} as ${isCompleted ? "incomplete" : "complete"}`}
                        >
                          {isCompleted ? (
                            <CheckSquare className="h-6 w-6 text-emerald-600" />
                          ) : (
                            <Square className="h-6 w-6" />
                          )}
                        </button>
                        <div className="min-w-0 flex-1">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <h3
                              className={`text-lg font-semibold ${
                                isCompleted ? "line-through text-slate-400" : "text-navy-900"
                              }`}
                            >
                              {task.title}
                            </h3>
                            <div className="flex flex-wrap items-center gap-2">
                              <Badge tone="indigo">Week {task.week_number}</Badge>
                              <Badge tone="slate">
                                <Clock className="h-3.5 w-3.5" /> {task.estimated_hours} hrs
                              </Badge>
                              <Badge
                                tone={
                                  task.priority === "Critical"
                                    ? "rose"
                                    : task.priority === "High"
                                    ? "amber"
                                    : "blue"
                                }
                              >
                                {task.priority}
                              </Badge>
                            </div>
                          </div>
                          <p className="mt-1.5 text-[15px] text-slate-600">{task.description}</p>
                          <div className="mt-4 grid gap-4 sm:grid-cols-2">
                            <div className="rounded-xl bg-slate-50 p-4 text-sm">
                              <p className="font-semibold text-navy-900">Practice Task</p>
                              <p className="mt-1 text-slate-700 leading-relaxed">{task.practice_task}</p>
                            </div>
                            <div className="rounded-xl bg-blue-50/60 p-4 text-sm">
                              <p className="font-semibold text-blue-900">Suggested Portfolio Project</p>
                              <p className="mt-1 text-slate-700 leading-relaxed">{task.project_idea}</p>
                            </div>
                          </div>
                        </div>
                      </div>
                    </CardBody>
                  </Card>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
