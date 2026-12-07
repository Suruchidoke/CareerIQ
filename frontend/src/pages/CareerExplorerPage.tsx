import React, { useEffect, useState } from "react";
import { ArrowRight, Compass, GitCompareArrows } from "lucide-react";
import { Link } from "react-router-dom";
import { api, ApiError } from "../services/api";
import type { CareerRole } from "../types";
import { Alert } from "../components/ui/Alert";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card, CardBody, CardHeader } from "../components/ui/Card";
import { LoadingSkeleton } from "../components/ui/LoadingSkeleton";

export const CareerExplorerPage: React.FC = () => {
  const [roles, setRoles] = useState<CareerRole[]>([]);
  const [categoryFilter, setCategoryFilter] = useState<string>("All");
  const [selected, setSelected] = useState<CareerRole | null>(null);
  const [compareSlugs, setCompareSlugs] = useState<string[]>([]);
  const [comparison, setComparison] = useState<{
    roles: CareerRole[];
    shared_skills: string[];
    unique_skills_by_role: Record<string, string[]>;
  } | null>(null);
  const [loading, setLoading] = useState(true);
  const [comparing, setComparing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    document.title = "Career Path Explorer — CareerIQ";
    const load = async () => {
      try {
        const list = await api.listCareerRoles();
        setRoles(list);
        setSelected(list[0] || null);
      } catch (err) {
        setError(err instanceof ApiError ? err.message : "Failed to load career roles.");
      } finally {
        setLoading(false);
      }
    };
    void load();
  }, []);

  const toggleCompareSlug = (slug: string) => {
    setComparison(null);
    setCompareSlugs((prev) => {
      if (prev.includes(slug)) return prev.filter((s) => s !== slug);
      if (prev.length >= 3) return [...prev.slice(1), slug];
      return [...prev, slug];
    });
  };

  const runComparison = async () => {
    if (compareSlugs.length < 2) return;
    setComparing(true);
    setError(null);
    try {
      const res = await api.compareCareerRoles(compareSlugs);
      setComparison(res);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to compare roles.");
    } finally {
      setComparing(false);
    }
  };

  if (loading) {
    return <LoadingSkeleton lines={8} />;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-navy-900">Career Path Explorer</h1>
          <p className="mt-1.5 text-base text-slate-600">
            Explore role descriptions, prerequisites, core skills, recommended projects, and progression paths.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <span className="text-sm text-slate-600">
            Selected to compare: {compareSlugs.length}/3
          </span>
          <Button
            variant="outline"
            size="sm"
            disabled={compareSlugs.length < 2}
            loading={comparing}
            onClick={runComparison}
          >
            <GitCompareArrows className="h-4 w-4" /> Compare Selected
          </Button>
        </div>
      </div>

      {error && <Alert variant="error">{error}</Alert>}

      {/* Sector Filter Pills */}
      <div className="flex flex-wrap gap-2">
        {["All", ...Array.from(new Set(roles.map((r) => r.category)))].map((cat) => (
          <button
            key={cat}
            type="button"
            onClick={() => {
              setCategoryFilter(cat);
              const nextList = cat === "All" ? roles : roles.filter((r) => r.category === cat);
              if (nextList.length > 0 && (!selected || (cat !== "All" && selected.category !== cat))) {
                setSelected(nextList[0]);
              }
            }}
            className={`rounded-xl border px-3.5 py-1.5 text-sm font-semibold transition-colors ${
              categoryFilter === cat
                ? "border-[#0B1324] bg-[#0B1324] text-white"
                : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Comparison Panel */}
      {comparison && (
        <Card className="border-indigo-200 bg-indigo-50/20">
          <CardHeader
            title="Side-by-Side Role Comparison"
            subtitle={`Comparing ${comparison.roles.map((r) => r.title).join(" vs ")}`}
            action={
              <Button variant="ghost" size="sm" onClick={() => setComparison(null)}>
                Close Comparison
              </Button>
            }
          />
          <CardBody className="space-y-5">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-indigo-700">
                Shared Core Skills ({comparison.shared_skills.length})
              </p>
              <div className="mt-2 flex flex-wrap gap-2">
                {comparison.shared_skills.length > 0 ? (
                  comparison.shared_skills.map((s) => (
                    <Badge key={s} tone="indigo">
                      {s}
                    </Badge>
                  ))
                ) : (
                  <span className="text-sm text-slate-500">No overlapping core skills.</span>
                )}
              </div>
            </div>

            <div className="grid gap-4 md:grid-cols-3">
              {comparison.roles.map((r) => (
                <div key={r.slug} className="rounded-xl border border-slate-200 bg-white p-4">
                  <h3 className="font-semibold text-navy-900">{r.title}</h3>
                  <p className="mt-1 text-xs text-slate-500">{r.salary_note}</p>
                  <p className="mt-3 text-xs font-semibold text-slate-700">Unique Focus Skills</p>
                  <div className="mt-1.5 flex flex-wrap gap-1.5">
                    {(comparison.unique_skills_by_role[r.slug] || []).map((sk) => (
                      <Badge key={sk} tone="blue">
                        {sk}
                      </Badge>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </CardBody>
        </Card>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Role List */}
        <div className="space-y-3 lg:col-span-1">
          {(categoryFilter === "All" ? roles : roles.filter((r) => r.category === categoryFilter)).map((role) => {
            const isSelected = selected?.slug === role.slug;
            const inCompare = compareSlugs.includes(role.slug);
            return (
              <Card
                key={role.slug}
                className={isSelected ? "border-blue-500 ring-1 ring-blue-500/20" : ""}
              >
                <CardBody className="p-4">
                  <div className="flex items-start justify-between gap-2">
                    <button
                      type="button"
                      onClick={() => setSelected(role)}
                      className="flex-1 text-left"
                    >
                      <Badge tone="slate" className="mb-1.5">
                        {role.category}
                      </Badge>
                      <h3 className="text-lg font-semibold text-navy-900">{role.title}</h3>
                      <p className="mt-1 line-clamp-2 text-sm text-slate-600">{role.description}</p>
                    </button>
                  </div>
                  <div className="mt-3 flex items-center justify-between border-t border-slate-100 pt-2.5">
                    <button
                      type="button"
                      onClick={() => toggleCompareSlug(role.slug)}
                      className={`text-sm font-medium ${
                        inCompare ? "text-indigo-600" : "text-slate-600 hover:text-navy-900"
                      }`}
                    >
                      {inCompare ? "✓ Added to Compare" : "+ Compare"}
                    </button>
                    <button
                      type="button"
                      onClick={() => setSelected(role)}
                      className="text-sm font-semibold text-blue-600 hover:underline"
                    >
                      Inspect
                    </button>
                  </div>
                </CardBody>
              </Card>
            );
          })}
        </div>

        {/* Role Details */}
        {selected && (
          <Card className="lg:col-span-2 h-fit">
            <CardHeader
              title={selected.title}
              subtitle={`${selected.category} · ${selected.typical_entry_level}`}
              action={
                <div className="flex flex-wrap gap-2">
                  <Link to={`/skill-gap`}>
                    <Button variant="outline" size="sm">
                      Check Skill Gap
                    </Button>
                  </Link>
                  <Link to={`/roadmap?role=${encodeURIComponent(selected.title)}`}>
                    <Button size="sm">
                      Build Roadmap <ArrowRight className="h-4 w-4" />
                    </Button>
                  </Link>
                </div>
              }
            />
            <CardBody className="space-y-6">
              <p className="text-base leading-relaxed text-slate-700">{selected.description}</p>

              <div className="rounded-xl bg-slate-50 px-4 py-3 text-sm text-slate-700">
                <Compass className="mr-1.5 inline h-4 w-4 text-blue-600" />
                {selected.salary_note}
              </div>

              <div>
                <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Core Skills & Weights
                </h3>
                <div className="mt-2.5 flex flex-wrap gap-2">
                  {selected.core_skills.map((sk) => (
                    <Badge
                      key={sk.name}
                      tone={sk.importance === "Core" ? "blue" : "slate"}
                    >
                      {sk.name} · {sk.importance}
                    </Badge>
                  ))}
                </div>
              </div>

              <div className="grid gap-5 sm:grid-cols-2">
                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Prerequisites
                  </h3>
                  <ul className="mt-2 list-disc space-y-1.5 pl-4 text-sm text-slate-700">
                    {selected.prerequisites.map((p) => (
                      <li key={p}>{p}</li>
                    ))}
                  </ul>
                </div>

                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Progression Paths
                  </h3>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {selected.progression_next.map((next) => (
                      <Badge key={next} tone="emerald">
                        → {next}
                      </Badge>
                    ))}
                  </div>
                </div>
              </div>

              <div>
                <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Recommended Portfolio Projects
                </h3>
                <ul className="mt-2 space-y-2">
                  {selected.recommended_projects.map((proj) => (
                    <li
                      key={proj}
                      className="rounded-xl border border-slate-200 bg-slate-50/70 px-4 py-2.5 text-sm text-slate-700"
                    >
                      {proj}
                    </li>
                  ))}
                </ul>
              </div>
            </CardBody>
          </Card>
        )}
      </div>
    </div>
  );
};
