import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ArrowRight, Info, Plus, Target, X } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useGuestWorkspace } from "../context/GuestWorkspaceContext";
import { api, ApiError } from "../services/api";
import type { CareerRole, SkillGapResponse } from "../types";
import { Alert } from "../components/ui/Alert";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card, CardBody, CardHeader } from "../components/ui/Card";
import { LoadingSkeleton } from "../components/ui/LoadingSkeleton";
import { ProgressBar } from "../components/ui/ProgressBar";

export const SkillGapPage: React.FC = () => {
  const { user } = useAuth();
  const { guestResume, guestSkills, setGuestSkills } = useGuestWorkspace();
  const navigate = useNavigate();

  const [roles, setRoles] = useState<CareerRole[]>([]);
  const [selectedSlug, setSelectedSlug] = useState<string>("data-analyst");
  const [skillInput, setSkillInput] = useState("");
  const [gap, setGap] = useState<SkillGapResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadGap = async (slug?: string, overrideSkills?: string[]) => {
    setLoading(true);
    setError(null);
    try {
      const roleList = roles.length ? roles : await api.listCareerRoles();
      if (!roles.length) setRoles(roleList);

      const targetSlug = slug || selectedSlug || roleList[0]?.slug || "data-analyst";
      if (user) {
        const gapData = await api.getSkillGap(targetSlug);
        setGap(gapData);
        setSelectedSlug(gapData.role_slug);
      } else {
        const skillsToUse = overrideSkills ?? guestSkills;
        const gapData = await api.publicSkillGap({
          role_slug: targetSlug,
          skills: skillsToUse,
          resume_text: guestResume?.extracted_text || "",
        });
        setGap(gapData);
        setSelectedSlug(gapData.role_slug);
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to compute skill gap analysis.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    document.title = "Skill Gap Analysis — CareerIQ";
    void loadGap();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  const addGuestSkill = () => {
    const val = skillInput.trim();
    if (!val) return;
    if (!guestSkills.some((s) => s.toLowerCase() === val.toLowerCase())) {
      const next = [...guestSkills, val];
      setGuestSkills(next);
      void loadGap(selectedSlug, next);
    }
    setSkillInput("");
  };

  const removeGuestSkill = (name: string) => {
    const next = guestSkills.filter((s) => s !== name);
    setGuestSkills(next);
    void loadGap(selectedSlug, next);
  };

  const statusTone = (status: string): "emerald" | "amber" | "rose" => {
    if (status === "Strong") return "emerald";
    if (status === "Developing") return "amber";
    return "rose";
  };

  const barColor = (status: string) => {
    if (status === "Strong") return "#10B981";
    if (status === "Developing") return "#F59E0B";
    return "#F43F5E";
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-navy-900">Skill Gap Analysis</h1>
          <p className="mt-1.5 text-base text-slate-600">
            Compare your skills against a target career path and inspect Strong, Developing, and Missing areas.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <select
            aria-label="Select Target Career Role"
            value={selectedSlug}
            onChange={(e) => {
              const slug = e.target.value;
              setSelectedSlug(slug);
              void loadGap(slug);
            }}
            className="rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold"
          >
            {roles.map((r) => (
              <option key={r.slug} value={r.slug}>
                {r.title}
              </option>
            ))}
          </select>
          {gap && (
            <Button onClick={() => navigate(`/roadmap?role=${encodeURIComponent(gap.role_title)}`)}>
              Build Roadmap for {gap.role_title}
              <ArrowRight className="h-4 w-4" />
            </Button>
          )}
        </div>
      </div>

      {!user && (
        <Card>
          <CardBody className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <p className="text-base font-semibold text-navy-900">
                Your Current Skills (Guest Session)
              </p>
              {guestResume && (
                <Badge tone="emerald">Synced from {guestResume.original_filename}</Badge>
              )}
            </div>
            <div className="flex flex-wrap gap-2">
              <input
                type="text"
                value={skillInput}
                onChange={(e) => setSkillInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") {
                    e.preventDefault();
                    addGuestSkill();
                  }
                }}
                placeholder="Add a skill you know (e.g. Python, SQL, Excel, Tableau)..."
                className="flex-1 min-w-[240px] rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
              />
              <Button type="button" variant="outline" size="sm" onClick={addGuestSkill}>
                <Plus className="h-4 w-4" /> Add Skill
              </Button>
            </div>
            {guestSkills.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {guestSkills.map((sk) => (
                  <Badge key={sk} tone="blue">
                    {sk}
                    <button
                      type="button"
                      onClick={() => removeGuestSkill(sk)}
                      aria-label={`Remove ${sk}`}
                      className="ml-1 hover:text-blue-950"
                    >
                      <X className="h-3.5 w-3.5" />
                    </button>
                  </Badge>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-500">
                Add skills above or upload a resume in Resume Analyzer to populate your baseline automatically.
              </p>
            )}
          </CardBody>
        </Card>
      )}

      {error && <Alert variant="error">{error}</Alert>}

      {loading || !gap ? (
        <LoadingSkeleton lines={8} />
      ) : (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardBody className="p-5">
                <div className="flex items-center justify-between text-sm font-medium text-slate-500">
                  <span>Role Readiness Score</span>
                  <Target className="h-5 w-5 text-blue-600" />
                </div>
                <p className="mt-2 text-3xl font-bold text-navy-900">{gap.overall_readiness_score}%</p>
                <div className="mt-3">
                  <ProgressBar value={gap.overall_readiness_score} tone="blue" />
                </div>
              </CardBody>
            </Card>
            <Card>
              <CardBody className="p-5">
                <p className="text-sm font-medium text-slate-500">Strong Skills (&ge;70%)</p>
                <p className="mt-2 text-3xl font-bold text-emerald-600">{gap.strong_count}</p>
                <p className="mt-1 text-sm text-slate-600">Well evidenced in your profile/resume</p>
              </CardBody>
            </Card>
            <Card>
              <CardBody className="p-5">
                <p className="text-sm font-medium text-slate-500">Developing (35–69%)</p>
                <p className="mt-2 text-3xl font-bold text-amber-600">{gap.developing_count}</p>
                <p className="mt-1 text-sm text-slate-600">Partial evidence; strengthen with practice</p>
              </CardBody>
            </Card>
            <Card>
              <CardBody className="p-5">
                <p className="text-sm font-medium text-slate-500">Missing (&lt;35%)</p>
                <p className="mt-2 text-3xl font-bold text-rose-600">{gap.missing_count}</p>
                <p className="mt-1 text-sm text-slate-600">Priority gaps for your roadmap</p>
              </CardBody>
            </Card>
          </div>

          <Alert variant="info" title="How Skill Coverage & Readiness Are Calculated">
            <span className="flex items-start gap-2">
              <Info className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{gap.scoring_explanation}</span>
            </span>
          </Alert>

          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader title="Skill Coverage by Competency" subtitle={`Target role: ${gap.role_title}`} />
              <CardBody>
                <div className="h-80 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={gap.skills}
                      layout="vertical"
                      margin={{ top: 8, right: 20, left: 30, bottom: 8 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                      <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 12 }} />
                      <YAxis
                        type="category"
                        dataKey="skill_name"
                        width={145}
                        tick={{ fontSize: 12, fill: "#0F172A" }}
                      />
                      <Tooltip formatter={(v: number) => [`${v}%`, "Coverage"]} />
                      <Bar dataKey="user_coverage" radius={[0, 6, 6, 0]}>
                        {gap.skills.map((entry) => (
                          <Cell key={entry.skill_name} fill={barColor(entry.status)} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </CardBody>
            </Card>

            <Card>
              <CardHeader title="Coverage by Skill Category" subtitle="Average coverage grouped via Pandas" />
              <CardBody>
                <div className="h-80 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={gap.category_summary} margin={{ top: 10, right: 20, left: 0, bottom: 35 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                      <XAxis dataKey="category" tick={{ fontSize: 12 }} angle={-18} textAnchor="end" interval={0} />
                      <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                      <Tooltip formatter={(v: number) => [`${v}%`, "Avg Coverage"]} />
                      <Bar dataKey="avg_coverage" fill="#3B82F6" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </CardBody>
            </Card>
          </div>

          <Card>
            <CardHeader title="Detailed Competency Matrix" />
            <CardBody className="overflow-x-auto p-0">
              <table className="w-full text-left text-[15px]">
                <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-600">
                  <tr>
                    <th className="px-6 py-3.5">Skill</th>
                    <th className="px-6 py-3.5">Category</th>
                    <th className="px-6 py-3.5">Importance</th>
                    <th className="px-6 py-3.5">Status</th>
                    <th className="px-6 py-3.5">Coverage</th>
                    <th className="px-6 py-3.5">Evidence Sources</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {gap.skills.map((sk) => (
                    <tr key={sk.skill_name} className="hover:bg-slate-50/70">
                      <td className="px-6 py-4 font-semibold text-navy-900">{sk.skill_name}</td>
                      <td className="px-6 py-4 text-slate-600">{sk.category}</td>
                      <td className="px-6 py-4">
                        <Badge tone="slate">
                          {sk.importance} (w={sk.importance_weight})
                        </Badge>
                      </td>
                      <td className="px-6 py-4">
                        <Badge tone={statusTone(sk.status)}>{sk.status}</Badge>
                      </td>
                      <td className="px-6 py-4 font-semibold text-navy-900">{sk.user_coverage}%</td>
                      <td className="px-6 py-4 text-sm text-slate-600">
                        {sk.sources.length > 0 ? sk.sources.join(", ") : "None detected yet"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardBody>
          </Card>
        </>
      )}
    </div>
  );
};
