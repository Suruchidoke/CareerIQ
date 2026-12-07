import React, { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { AlertTriangle, TrendingUp } from "lucide-react";
import { api, ApiError } from "../services/api";
import type { MarketIntelligence } from "../types";
import { Alert } from "../components/ui/Alert";
import { Badge } from "../components/ui/Badge";
import { Card, CardBody, CardHeader } from "../components/ui/Card";
import { LoadingSkeleton } from "../components/ui/LoadingSkeleton";

export const MarketIntelligencePage: React.FC = () => {
  const [data, setData] = useState<MarketIntelligence | null>(null);
  const [roleFilter, setRoleFilter] = useState<string>("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadMarket = async (role?: string) => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.getMarketIntelligence(role || undefined);
      setData(res);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load market intelligence.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    document.title = "Job Market Intelligence — CareerIQ";
    void loadMarket();
  }, []);

  if (loading && !data) {
    return <LoadingSkeleton lines={8} />;
  }

  if (error || !data) {
    return (
      <Alert variant="error" title="Market data unavailable">
        {error || "Unknown error"}
      </Alert>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="text-3xl font-bold tracking-tight text-navy-900">
              Job Market Intelligence
            </h1>
            <Badge tone="amber">
              {data.is_sample_data ? "Sample Dataset (Non-Live)" : "External Feed"}
            </Badge>
          </div>
          <p className="mt-1.5 text-base text-slate-600">
            Skill demand, growth trends, and salary benchmarks aggregated with Pandas & NumPy.
          </p>
        </div>

        <select
          aria-label="Filter Market Data by Role"
          value={roleFilter}
          onChange={(e) => {
            const val = e.target.value;
            setRoleFilter(val);
            void loadMarket(val);
          }}
          className="rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium"
        >
          <option value="">All Roles Combined</option>
          {data.available_roles.map((r) => (
            <option key={r} value={r}>
              {r}
            </option>
          ))}
        </select>
      </div>

      {/* Mandatory Transparency Disclosure */}
      <Alert variant="warning" title="Data Source, Geographic Coverage & Limitations">
        <div className="space-y-1.5 text-sm">
          <p>
            <strong>Source:</strong> {data.source_label} · <strong>Dataset Date:</strong>{" "}
            {data.dataset_date} · <strong>Region:</strong> {data.region}
          </p>
          <p>
            <strong>Limitations:</strong> {data.limitations_note}
          </p>
          <p>
            <strong>Live Job API Status:</strong>{" "}
            {data.live_api_configured
              ? "External API credentials detected."
              : "No live external job API configured (`ADZUNA_APP_ID` / `BLS_API_KEY` unset); displaying included sample benchmark dataset instead of fabricating live postings."}
          </p>
        </div>
      </Alert>

      {/* Charts */}
      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader
            title="Top Skills by Demand Index"
            subtitle={data.active_role_filter ? `Filtered to ${data.active_role_filter}` : "Across all sample roles"}
          />
          <CardBody>
            <div className="h-80 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={data.top_skills_by_demand}
                  layout="vertical"
                  margin={{ top: 8, right: 20, left: 30, bottom: 8 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 12 }} />
                  <YAxis
                    type="category"
                    dataKey="skill_name"
                    width={160}
                    tick={{ fontSize: 12, fill: "#0F172A" }}
                  />
                  <Tooltip formatter={(v: number) => [`${v}/100`, "Demand Index"]} />
                  <Bar dataKey="demand_index" fill="#2563EB" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardBody>
        </Card>

        <Card>
          <CardHeader
            title="Sample Salary Range Benchmarks (USD)"
            subtitle="Min and Max illustrative ranges across 22 multi-sector roles"
          />
          <CardBody>
            <div className="h-[480px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={data.role_salaries}
                  margin={{ top: 10, right: 20, left: 10, bottom: 110 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis
                    dataKey="role_title"
                    tick={{ fontSize: 10 }}
                    angle={-40}
                    textAnchor="end"
                    interval={0}
                  />
                  <YAxis
                    tick={{ fontSize: 12 }}
                    tickFormatter={(v: number) => `$${Math.round(v / 1000)}k`}
                  />
                  <Tooltip
                    formatter={(v: number, name: string) => [
                      `$${v.toLocaleString()}`,
                      name === "salary_min_usd" ? "Min Benchmark" : "Max Benchmark",
                    ]}
                  />
                  <Bar dataKey="salary_min_usd" fill="#93C5FD" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="salary_max_usd" fill="#4F46E5" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardBody>
        </Card>
      </div>

      {/* Fastest Growing Skills & Exploratory Role Clusters */}
      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader
            title="Fastest Growing Skills (Sample Trend %)"
            subtitle="Illustrative YoY demand change in sample dataset"
          />
          <CardBody className="space-y-2.5">
            {data.fastest_growing_skills.map((item) => (
              <div
                key={item.skill_name}
                className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50/70 px-4 py-2.5"
              >
                <div className="flex items-center gap-2.5">
                  <TrendingUp className="h-4 w-4 text-emerald-600" />
                  <span className="text-base font-semibold text-navy-900">{item.skill_name}</span>
                </div>
                <div className="flex items-center gap-2">
                  <Badge tone="emerald">+{item.trend_pct}%</Badge>
                  <Badge tone="slate">Index {item.demand_index}</Badge>
                </div>
              </div>
            ))}
          </CardBody>
        </Card>

        <Card>
          <CardHeader
            title="Exploratory Role Skill Groupings"
            subtitle="scikit-learn K-Means over role-skill vectors"
          />
          <CardBody className="space-y-4">
            <p className="flex items-start gap-2 text-sm text-slate-600">
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
              <span>{data.role_clusters.note}</span>
            </p>
            {data.role_clusters.enabled && (
              <div className="space-y-3">
                {data.role_clusters.clusters.map((cluster) => (
                  <div
                    key={cluster.cluster_id}
                    className="rounded-xl border border-slate-200 bg-slate-50/60 p-3.5"
                  >
                    <p className="text-xs font-semibold uppercase tracking-wider text-indigo-700">
                      Skill Family Group {cluster.cluster_id}
                    </p>
                    <div className="mt-2 flex flex-wrap gap-2">
                      {cluster.roles.map((r) => (
                        <Badge key={r} tone="blue">
                          {r}
                        </Badge>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardBody>
        </Card>
      </div>
    </div>
  );
};
