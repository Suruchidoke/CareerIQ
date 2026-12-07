import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { BriefcaseBusiness, CheckCircle2, ExternalLink, Info, Search, Sparkles, Trash2 } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useGuestWorkspace } from "../context/GuestWorkspaceContext";
import { api, ApiError } from "../services/api";
import type { JobListingItem, JobListingsResponse, JobMatch, ResumeSummary } from "../types";
import { Alert } from "../components/ui/Alert";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card, CardBody, CardHeader } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { LoadingSkeleton } from "../components/ui/LoadingSkeleton";
import { ProgressBar } from "../components/ui/ProgressBar";

type MatchResultView = {
  id?: number;
  job_title: string;
  company: string;
  resume_filename?: string;
  overall_score: number;
  skill_coverage_score: number;
  tfidf_similarity_score: number;
  matched_skills: { skill_name: string; category: string; resume_confidence: number; jd_mentions: number }[];
  missing_skills: { skill_name: string; category: string; jd_mentions: number; priority: string }[];
  relevant_experience: string[];
  suggestions: string[];
  methodology_note: string;
  disclaimer: string;
};

export const JobMatchPage: React.FC = () => {
  const { user } = useAuth();
  const { guestResume } = useGuestWorkspace();

  const [listingsData, setListingsData] = useState<JobListingsResponse | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [jobSource, setJobSource] = useState<"sample" | "live">("sample");
  const [searchingJobs, setSearchingJobs] = useState(false);

  const [resumes, setResumes] = useState<ResumeSummary[]>([]);
  const [savedMatches, setSavedMatches] = useState<JobMatch[]>([]);
  const [activeMatch, setActiveMatch] = useState<MatchResultView | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [resumeId, setResumeId] = useState<number>(0);
  const [guestResumeText, setGuestResumeText] = useState<string>(guestResume?.extracted_text || "");
  const [title, setTitle] = useState("");
  const [company, setCompany] = useState("");
  const [jdText, setJdText] = useState("");

  const loadListings = async (q?: string, sourceOverride?: "sample" | "live") => {
    const src = sourceOverride || jobSource;
    setSearchingJobs(true);
    try {
      const feed = await api.listJobListings(q, src);
      setListingsData(feed);
    } catch {
      // Keep page functional even if feed fails
    } finally {
      setSearchingJobs(false);
    }
  };

  const loadInitial = async (selectMatchId?: number) => {
    setLoading(true);
    setError(null);
    try {
      const feedPromise = api.listJobListings();
      if (user) {
        const [feed, rList, mList] = await Promise.all([
          feedPromise,
          api.listResumes(),
          api.listJobMatches(),
        ]);
        setListingsData(feed);
        setResumes(rList);
        setSavedMatches(mList);
        if (rList.length > 0 && resumeId === 0) {
          setResumeId(rList[0].id);
        }
        if (selectMatchId) {
          setActiveMatch(mList.find((m) => m.id === selectMatchId) || mList[0] || null);
        } else if (mList.length > 0) {
          setActiveMatch(mList[0]);
        }
      } else {
        const feed = await feedPromise;
        setListingsData(feed);
        if (guestResume?.extracted_text && !guestResumeText) {
          setGuestResumeText(guestResume.extracted_text);
        }
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load job match data.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    document.title = "Job Match Analyzer — CareerIQ";
    void loadInitial();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  const applyJobToForm = (job: JobListingItem) => {
    setTitle(job.title);
    setCompany(job.company);
    setJdText(job.description);
  };

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (title.trim().length < 2) {
      setError("Please enter or select a job title.");
      return;
    }
    if (jdText.trim().length < 40) {
      setError("Please select a job from the list or paste a job description (at least 40 characters).");
      return;
    }

    setSubmitting(true);
    try {
      if (user && resumeId > 0) {
        const created = await api.analyzeJob({
          resume_id: resumeId,
          title: title.trim(),
          company: company.trim(),
          job_description: jdText.trim(),
        });
        await loadInitial(created.id);
      } else {
        if (guestResumeText.trim().length < 40) {
          setError(
            "Please upload a resume in Resume Analyzer first or paste your resume text (at least 40 characters) below."
          );
          setSubmitting(false);
          return;
        }
        const res = await api.publicJobMatch({
          resume_text: guestResumeText.trim(),
          title: title.trim(),
          company: company.trim(),
          job_description: jdText.trim(),
        });
        setActiveMatch({
          ...res,
          resume_filename: guestResume?.original_filename || "Pasted Resume Text",
        });
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to analyze job match.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await api.deleteJobMatch(id);
      await loadInitial();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not delete saved match.");
    }
  };

  if (loading) {
    return <LoadingSkeleton lines={7} />;
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-navy-900">Job Match Analyzer</h1>
        <p className="mt-1.5 text-base text-slate-600">
          Pick a job posting below (or paste any real posting from LinkedIn/Indeed) to calculate skill overlap and TF-IDF similarity.
        </p>
      </div>

      {/* Where Jobs Come From Disclosure */}
      <Alert variant="info" title={listingsData?.source_label || "Job Postings & Match Methodology"}>
        <p>{listingsData?.note}</p>
        <p className="mt-1.5 text-sm opacity-90">
          Note: Match scores are transparent estimates (65% weighted skill overlap + 35% TF-IDF cosine similarity), not an actual employer ATS decision.
        </p>
      </Alert>

      {error && <Alert variant="error">{error}</Alert>}

      {/* Job Postings Browser */}
      {listingsData && (
        <Card>
          <CardHeader
            title="Browse Job Postings"
            subtitle={
              listingsData.is_sample_data
                ? "Click 'Load into Matcher' on any sample posting, or paste your own real job description below"
                : "Live postings from Adzuna Jobs API"
            }
            action={
              <div className="flex flex-wrap items-center gap-2.5">
                <div className="inline-flex rounded-xl border border-slate-200 bg-slate-100 p-1">
                  <button
                    type="button"
                    onClick={() => {
                      setJobSource("sample");
                      void loadListings(searchQuery, "sample");
                    }}
                    className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors ${
                      jobSource === "sample" ? "bg-white text-navy-900 shadow-sm" : "text-slate-600"
                    }`}
                  >
                    Sample Library (23)
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setJobSource("live");
                      void loadListings(searchQuery, "live");
                    }}
                    className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors ${
                      jobSource === "live" ? "bg-white text-navy-900 shadow-sm" : "text-slate-600"
                    }`}
                  >
                    Live Public Jobs
                  </button>
                </div>
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    void loadListings(searchQuery);
                  }}
                  className="flex items-center gap-2"
                >
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="Filter jobs (e.g. Python, SQL, ML)..."
                    className="w-56 rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
                  />
                  <Button type="submit" variant="outline" size="sm" loading={searchingJobs}>
                    <Search className="h-4 w-4" /> Search
                  </Button>
                </form>
              </div>
            }
          />
          <CardBody>
            {listingsData.jobs.length === 0 ? (
              <p className="text-base text-slate-500">
                No matching job postings found for "{searchQuery}". Clear the search or paste any job description manually below.
              </p>
            ) : (
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {listingsData.jobs.map((job) => (
                  <div
                    key={job.id}
                    className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-slate-50/60 p-4 transition-colors hover:border-blue-300"
                  >
                    <div>
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <Badge tone={job.is_sample ? "amber" : "emerald"}>
                          {job.is_sample ? "Sample Posting" : "Live API"}
                        </Badge>
                        <span className="text-xs font-medium text-slate-500">{job.location}</span>
                      </div>
                      <h3 className="mt-2.5 text-base font-bold text-navy-900">{job.title}</h3>
                      <p className="text-sm font-medium text-slate-600">{job.company}</p>
                      <p className="mt-1 text-xs text-slate-500">{job.salary_note}</p>
                      <p className="mt-2.5 line-clamp-3 text-sm text-slate-600">{job.description}</p>
                    </div>
                    <div className="mt-4 flex items-center justify-between gap-2 border-t border-slate-200/70 pt-3">
                      <Button size="sm" onClick={() => applyJobToForm(job)}>
                        Load into Matcher
                      </Button>
                      {job.external_url && (
                        <a
                          href={job.external_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 text-sm font-medium text-blue-600 hover:underline"
                        >
                          View <ExternalLink className="h-3.5 w-3.5" />
                        </a>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardBody>
        </Card>
      )}

      {/* Matcher Form + Results */}
      <div className="grid gap-6 lg:grid-cols-5">
        <Card className="lg:col-span-2 h-fit">
          <CardHeader
            title="Compare Resume & Job"
            action={
              !user && (
                <Link to="/resumes" className="text-sm font-semibold text-blue-600 hover:underline">
                  Upload PDF/DOCX
                </Link>
              )
            }
          />
          <CardBody>
            <form onSubmit={handleAnalyze} className="space-y-4">
              {user && resumes.length > 0 ? (
                <div>
                  <label className="block text-sm font-semibold text-slate-700">Select Saved Resume</label>
                  <select
                    value={resumeId}
                    onChange={(e) => setResumeId(Number(e.target.value))}
                    className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm"
                  >
                    {resumes.map((r) => (
                      <option key={r.id} value={r.id}>
                        {r.original_filename} ({r.extracted_skills.length} skills)
                      </option>
                    ))}
                  </select>
                </div>
              ) : (
                <div>
                  <div className="flex items-center justify-between">
                    <label className="block text-sm font-semibold text-slate-700">
                      Your Resume Text
                    </label>
                    {guestResume && (
                      <Badge tone="emerald">Loaded: {guestResume.original_filename}</Badge>
                    )}
                  </div>
                  <textarea
                    rows={5}
                    value={guestResumeText}
                    onChange={(e) => setGuestResumeText(e.target.value)}
                    placeholder="Paste your resume text here, or upload a PDF/DOCX in Resume Analyzer to auto-fill..."
                    className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
                  />
                </div>
              )}

              <div>
                <label className="block text-sm font-semibold text-slate-700">Job Title</label>
                <input
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g. Junior Data Analyst"
                  className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-slate-700">Company (Optional)</label>
                <input
                  type="text"
                  value={company}
                  onChange={(e) => setCompany(e.target.value)}
                  placeholder="e.g. Acme Analytics"
                  className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
                />
              </div>

              <div>
                <div className="flex items-center justify-between">
                  <label className="block text-sm font-semibold text-slate-700">
                    Job Description
                  </label>
                  {listingsData?.jobs[0] && (
                    <button
                      type="button"
                      onClick={() => applyJobToForm(listingsData.jobs[0])}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-blue-600 hover:underline"
                    >
                      <Sparkles className="h-3.5 w-3.5" /> Fill First Sample
                    </button>
                  )}
                </div>
                <textarea
                  rows={6}
                  value={jdText}
                  onChange={(e) => setJdText(e.target.value)}
                  placeholder="Click 'Load into Matcher' on a job above or paste any real job description here..."
                  className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
                  required
                />
              </div>

              <Button type="submit" size="lg" className="w-full" loading={submitting}>
                Calculate Match Estimate
              </Button>
            </form>
          </CardBody>
        </Card>

        <div className="space-y-6 lg:col-span-3">
          {activeMatch ? (
            <Card>
              <CardHeader
                title={activeMatch.job_title}
                subtitle={`${activeMatch.company ? `${activeMatch.company} · ` : ""}Compared with ${activeMatch.resume_filename || "Resume"}`}
                action={
                  <Badge tone={activeMatch.overall_score >= 70 ? "emerald" : "blue"}>
                    {activeMatch.overall_score}% Est. Match
                  </Badge>
                }
              />
              <CardBody className="space-y-6">
                <div className="grid gap-4 sm:grid-cols-3">
                  <div className="rounded-xl bg-slate-50 p-4">
                    <ProgressBar value={activeMatch.overall_score} label="Overall Estimate" tone="blue" />
                  </div>
                  <div className="rounded-xl bg-slate-50 p-4">
                    <ProgressBar value={activeMatch.skill_coverage_score} label="Skill Coverage" tone="emerald" />
                  </div>
                  <div className="rounded-xl bg-slate-50 p-4">
                    <ProgressBar value={activeMatch.tfidf_similarity_score} label="TF-IDF Similarity" tone="indigo" />
                  </div>
                </div>

                <p className="flex items-start gap-2.5 rounded-xl bg-blue-50/70 px-4 py-3 text-sm text-slate-700">
                  <Info className="mt-0.5 h-5 w-5 shrink-0 text-blue-600" />
                  <span>{activeMatch.methodology_note}</span>
                </p>

                <div className="grid gap-5 sm:grid-cols-2">
                  <div>
                    <h3 className="text-sm font-semibold uppercase tracking-wider text-emerald-700">
                      Matched Skills ({activeMatch.matched_skills.length})
                    </h3>
                    <div className="mt-3 flex flex-wrap gap-2">
                      {activeMatch.matched_skills.length > 0 ? (
                        activeMatch.matched_skills.map((m) => (
                          <Badge key={m.skill_name} tone="emerald">
                            <CheckCircle2 className="h-3.5 w-3.5" /> {m.skill_name}
                          </Badge>
                        ))
                      ) : (
                        <span className="text-sm text-slate-500">None detected from taxonomy.</span>
                      )}
                    </div>
                  </div>

                  <div>
                    <h3 className="text-sm font-semibold uppercase tracking-wider text-amber-800">
                      Missing Skills ({activeMatch.missing_skills.length})
                    </h3>
                    <div className="mt-3 flex flex-wrap gap-2">
                      {activeMatch.missing_skills.length > 0 ? (
                        activeMatch.missing_skills.map((m) => (
                          <Badge key={m.skill_name} tone="amber">
                            {m.skill_name} ({m.priority})
                          </Badge>
                        ))
                      ) : (
                        <span className="text-sm text-emerald-700">No missing taxonomy skills!</span>
                      )}
                    </div>
                  </div>
                </div>

                {activeMatch.relevant_experience.length > 0 && (
                  <div>
                    <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-500">
                      Relevant Resume Evidence
                    </h3>
                    <ul className="mt-2.5 space-y-2">
                      {activeMatch.relevant_experience.map((snippet, idx) => (
                        <li
                          key={idx}
                          className="rounded-xl border border-slate-200 bg-slate-50/60 px-4 py-2.5 text-sm text-slate-700"
                        >
                          “{snippet}”
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                <div>
                  <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-500">
                    Improvement Suggestions
                  </h3>
                  <ul className="mt-2.5 space-y-2">
                    {activeMatch.suggestions.map((s, idx) => (
                      <li
                        key={idx}
                        className="rounded-xl border border-slate-200 px-4 py-3 text-[15px] text-slate-700"
                      >
                        {s}
                      </li>
                    ))}
                  </ul>
                </div>

                <p className="text-xs text-slate-500">{activeMatch.disclaimer}</p>
              </CardBody>
            </Card>
          ) : (
            <EmptyState
              icon={<BriefcaseBusiness className="h-6 w-6" />}
              title="Ready to compare"
              description="Click 'Load into Matcher' on any job posting above (or paste one from LinkedIn/Indeed), make sure your resume text or file is loaded, and click Calculate Match Estimate."
            />
          )}

          {user && savedMatches.length > 0 && (
            <Card>
              <CardHeader title="Saved Job Matches" subtitle={`${savedMatches.length} saved`} />
              <CardBody className="space-y-2.5 p-4">
                {savedMatches.map((m) => (
                  <div
                    key={m.id}
                    className={`flex items-center justify-between gap-3 rounded-xl border px-4 py-3 ${
                      activeMatch?.id === m.id ? "border-blue-500 bg-blue-50/40" : "border-slate-200"
                    }`}
                  >
                    <button
                      type="button"
                      onClick={() => setActiveMatch(m)}
                      className="min-w-0 flex-1 text-left"
                    >
                      <p className="truncate text-base font-semibold text-navy-900">{m.job_title}</p>
                      <p className="truncate text-sm text-slate-500">
                        {m.company || "No company"} · {m.overall_score}% estimate
                      </p>
                    </button>
                    <button
                      type="button"
                      onClick={() => void handleDelete(m.id)}
                      className="rounded-lg p-2 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                      aria-label={`Delete match ${m.job_title}`}
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                ))}
              </CardBody>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
};
