import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  BarChart3,
  BookOpenCheck,
  BriefcaseBusiness,
  Check,
  ChevronDown,
  Compass,
  FileSearch,
  GraduationCap,
  ShieldCheck,
  Target,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { CREATOR_CONFIG } from "../config/creator";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { ProgressBar } from "../components/ui/ProgressBar";

const FAQS = [
  {
    q: "Do I have to create an account before trying CareerIQ?",
    a: "No. Resume Analyzer, Job Match, Skill Gap Analysis, Learning Roadmaps, Career Explorer, Market Benchmarks, and Practice Quizzes all run immediately without logging in. Sign in only when you want to save history across sessions.",
  },
  {
    q: "Where do the job postings in Job Match come from?",
    a: "You can paste any real job posting from LinkedIn, Indeed, or a company career page, pick from our 6 clearly labelled sample postings, or connect optional Adzuna API credentials in backend/.env for live job search.",
  },
  {
    q: "Is the Job Match score an employer ATS score?",
    a: "No. CareerIQ calculates an explainable estimate from normalized skill overlap (65%) and scikit-learn TF-IDF cosine similarity (35%) so you can inspect every matched and missing requirement.",
  },
  {
    q: "How is my resume handled?",
    a: "In guest mode, your file is parsed in memory and never stored on the server. When logged in, uploaded files are stored privately for your account, excluded from logs, and can be deleted permanently at any time.",
  },
];

export const LandingPage: React.FC = () => {
  const { user } = useAuth();
  const [previewMode, setPreviewMode] = useState<"match" | "gap">("match");
  const [openFaq, setOpenFaq] = useState<number | null>(0);

  useEffect(() => {
    document.title = "CareerIQ — Career Intelligence, Resume Analysis & Learning Roadmaps";
  }, []);

  return (
    <div className="min-h-screen bg-[#FAFBFD] text-[#0B1324]">
      {/* Header */}
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur-sm">
        <div className="mx-auto flex h-20 max-w-7xl items-center justify-between px-5 sm:px-8">
          <Link to="/" className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#0B1324] text-white font-display font-extrabold text-lg">
              IQ
            </div>
            <span className="font-display text-xl font-extrabold tracking-tight text-[#0B1324]">
              CareerIQ
            </span>
          </Link>

          <nav className="hidden lg:flex items-center gap-7 text-[15px] font-medium text-slate-700">
            <Link to="/resumes" className="hover:text-[#0B1324]">Resume Check</Link>
            <Link to="/job-match" className="hover:text-[#0B1324]">Job Match</Link>
            <Link to="/skill-gap" className="hover:text-[#0B1324]">Skill Gap</Link>
            <Link to="/roadmap" className="hover:text-[#0B1324]">Roadmap</Link>
            <Link to="/careers" className="hover:text-[#0B1324]">Careers</Link>
            <Link to="/market" className="hover:text-[#0B1324]">Market Data</Link>
          </nav>

          <div className="flex items-center gap-3">
            {user ? (
              <Link to="/dashboard">
                <Button size="md">
                  Open Dashboard <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
            ) : (
              <>
                <Link to="/auth">
                  <Button variant="ghost" size="md">Sign In</Button>
                </Link>
                <Link to="/resumes">
                  <Button size="md">Open Workbench</Button>
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Split Editorial Hero */}
      <section className="border-b border-slate-200 bg-white py-16 sm:py-24">
        <div className="mx-auto grid max-w-7xl items-center gap-12 px-5 sm:px-8 lg:grid-cols-12">
          <div className="lg:col-span-7">
            <p className="text-sm font-bold uppercase tracking-widest text-[#1D4ED8]">
              Career Intelligence Workbench
            </p>
            <h1 className="mt-4 font-display text-4xl font-extrabold tracking-tight text-[#0B1324] sm:text-5xl lg:text-[3.5rem] lg:leading-[1.08]">
              Know exactly what a role requires—and where your resume stands.
            </h1>
            <p className="mt-6 max-w-2xl text-lg sm:text-xl leading-relaxed text-slate-600">
              Upload your PDF or DOCX resume, compare it against real or sample job descriptions
              using transparent skill matching and TF-IDF similarity, and get a focused weekly
              learning plan—without creating an account first.
            </p>

            <div className="mt-9 flex flex-wrap items-center gap-4">
              <Link to="/resumes">
                <Button size="lg" variant="primary">
                  Analyze My Resume <ArrowRight className="h-5 w-5" />
                </Button>
              </Link>
              <Link to="/job-match">
                <Button size="lg" variant="outline">
                  Compare With Jobs
                </Button>
              </Link>
              <Link to={user ? "/dashboard" : "/auth?demo=1"}>
                <Button size="lg" variant="ghost">
                  {user ? "Saved Dashboard" : "Load Demo Profile"}
                </Button>
              </Link>
            </div>

            <div className="mt-8 flex flex-wrap gap-x-8 gap-y-3 border-t border-slate-100 pt-6 text-sm font-medium text-slate-600">
              <span className="inline-flex items-center gap-2">
                <Check className="h-4 w-4 text-emerald-600" /> Works without login
              </span>
              <span className="inline-flex items-center gap-2">
                <ShieldCheck className="h-4 w-4 text-blue-700" /> Guest files never saved on server
              </span>
              <span className="inline-flex items-center gap-2">
                <Check className="h-4 w-4 text-emerald-600" /> Explainable scoring, zero ads
              </span>
            </div>
          </div>

          {/* Interactive Workbench Snapshot */}
          <div className="lg:col-span-5">
            <div className="rounded-2xl border border-slate-200 bg-[#FAFBFD] p-2 shadow-elevated">
              <div className="rounded-xl border border-slate-200 bg-white">
                <div className="flex items-center justify-between border-b border-slate-100 px-5 py-3.5">
                  <span className="text-sm font-semibold text-navy-900">
                    Sample Output · Data Analyst
                  </span>
                  <div className="inline-flex rounded-lg bg-slate-100 p-1">
                    <button
                      type="button"
                      onClick={() => setPreviewMode("match")}
                      className={`rounded-md px-3 py-1 text-xs font-semibold transition-colors ${
                        previewMode === "match" ? "bg-white text-navy-900 shadow-sm" : "text-slate-600"
                      }`}
                    >
                      Job Match
                    </button>
                    <button
                      type="button"
                      onClick={() => setPreviewMode("gap")}
                      className={`rounded-md px-3 py-1 text-xs font-semibold transition-colors ${
                        previewMode === "gap" ? "bg-white text-navy-900 shadow-sm" : "text-slate-600"
                      }`}
                    >
                      Skill Gap
                    </button>
                  </div>
                </div>

                <div className="p-6 space-y-5">
                  {previewMode === "match" ? (
                    <>
                      <div className="flex items-baseline justify-between">
                        <div>
                          <p className="text-sm font-medium text-slate-500">Estimated Alignment</p>
                          <p className="text-3xl font-extrabold text-[#0B1324]">76%</p>
                        </div>
                        <Badge tone="blue">65% Skills + 35% TF-IDF</Badge>
                      </div>
                      <div className="space-y-3">
                        <ProgressBar value={82} label="Normalized Skill Coverage" tone="emerald" />
                        <ProgressBar value={65} label="TF-IDF Text Similarity" tone="blue" />
                      </div>
                      <div className="grid grid-cols-2 gap-3 pt-1">
                        <div className="rounded-xl bg-emerald-50/70 p-3.5">
                          <p className="text-xs font-bold uppercase text-emerald-800">Matched</p>
                          <p className="mt-1 text-sm font-medium text-emerald-950">
                            SQL, Python, Pandas, Tableau
                          </p>
                        </div>
                        <div className="rounded-xl bg-amber-50/70 p-3.5">
                          <p className="text-xs font-bold uppercase text-amber-800">Missing</p>
                          <p className="mt-1 text-sm font-medium text-amber-950">
                            Power BI, A/B Testing
                          </p>
                        </div>
                      </div>
                    </>
                  ) : (
                    <>
                      <div className="flex items-baseline justify-between">
                        <div>
                          <p className="text-sm font-medium text-slate-500">Role Readiness</p>
                          <p className="text-3xl font-extrabold text-[#0B1324]">71%</p>
                        </div>
                        <Badge tone="emerald">4 Strong · 2 Developing</Badge>
                      </div>
                      <div className="space-y-2.5 text-sm">
                        <div className="flex items-center justify-between rounded-lg bg-slate-50 px-3.5 py-2.5">
                          <span className="font-semibold text-navy-900">SQL & PostgreSQL</span>
                          <Badge tone="emerald">Strong (85%)</Badge>
                        </div>
                        <div className="flex items-center justify-between rounded-lg bg-slate-50 px-3.5 py-2.5">
                          <span className="font-semibold text-navy-900">Statistics</span>
                          <Badge tone="amber">Developing (55%)</Badge>
                        </div>
                        <div className="flex items-center justify-between rounded-lg bg-slate-50 px-3.5 py-2.5">
                          <span className="font-semibold text-navy-900">Power BI</span>
                          <Badge tone="rose">Missing (0%)</Badge>
                        </div>
                      </div>
                    </>
                  )}

                  <Link to="/job-match" className="block">
                    <Button variant="outline" className="w-full">
                      Try With Your Own Resume <ArrowRight className="h-4 w-4" />
                    </Button>
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Bento Modules Section */}
      <section className="mx-auto max-w-7xl px-5 py-16 sm:px-8 sm:py-20">
        <div className="max-w-2xl">
          <p className="text-sm font-bold uppercase tracking-widest text-[#1D4ED8]">
            Inside the Platform
          </p>
          <h2 className="mt-2 font-display text-3xl sm:text-4xl font-extrabold text-[#0B1324]">
            Built around real job-search workflows
          </h2>
          <p className="mt-3 text-lg text-slate-600">
            Start with your resume or jump directly into any tool. Your extracted skills carry across the workspace automatically.
          </p>
        </div>

        {/* Two Featured Large Panels */}
        <div className="mt-10 grid gap-6 lg:grid-cols-2">
          <div className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-8 shadow-card">
            <div>
              <div className="flex items-center gap-3">
                <FileSearch className="h-6 w-6 text-[#1D4ED8]" />
                <BriefcaseBusiness className="h-6 w-6 text-slate-700" />
              </div>
              <h3 className="mt-5 font-display text-2xl font-bold text-[#0B1324]">
                Resume & Job Match Studio
              </h3>
              <p className="mt-3 text-base leading-relaxed text-slate-600">
                Upload a PDF or DOCX to check structural completeness, normalized skills, and
                missing sections. Then compare directly against curated sample postings, optional
                Adzuna live jobs, or any job description you paste from LinkedIn or Indeed.
              </p>
            </div>
            <div className="mt-7 flex flex-wrap gap-3">
              <Link to="/resumes">
                <Button>Open Resume Analyzer</Button>
              </Link>
              <Link to="/job-match">
                <Button variant="outline">Open Job Match</Button>
              </Link>
            </div>
          </div>

          <div className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-8 shadow-card">
            <div>
              <div className="flex items-center gap-3">
                <Target className="h-6 w-6 text-[#1D4ED8]" />
                <GraduationCap className="h-6 w-6 text-slate-700" />
              </div>
              <h3 className="mt-5 font-display text-2xl font-bold text-[#0B1324]">
                Skill Gap & Weekly Roadmap
              </h3>
              <p className="mt-3 text-base leading-relaxed text-slate-600">
                Benchmark your skills against roles like Data Analyst, ML Engineer, or Software
                Developer. See Strong, Developing, and Missing skills on clear charts, then turn
                priorities into weekly study milestones and portfolio project ideas.
              </p>
            </div>
            <div className="mt-7 flex flex-wrap gap-3">
              <Link to="/skill-gap">
                <Button>Analyze Skill Gaps</Button>
              </Link>
              <Link to="/roadmap">
                <Button variant="outline">Generate Roadmap</Button>
              </Link>
            </div>
          </div>
        </div>

        {/* Three Secondary Tools */}
        <div className="mt-6 grid gap-6 md:grid-cols-3">
          {[
            {
              to: "/careers",
              icon: <Compass className="h-6 w-6 text-[#1D4ED8]" />,
              title: "Career Path Explorer",
              desc: "Compare 2–3 roles side by side to inspect shared skills, prerequisites, projects, and career progression.",
              cta: "Explore Roles",
            },
            {
              to: "/market",
              icon: <BarChart3 className="h-6 w-6 text-[#1D4ED8]" />,
              title: "Market Intelligence",
              desc: "Inspect skill demand, growth trends, and salary benchmarks with explicit source, date, and limitation labels.",
              cta: "View Benchmarks",
            },
            {
              to: "/assessments",
              icon: <BookOpenCheck className="h-6 w-6 text-[#1D4ED8]" />,
              title: "Practice Quizzes",
              desc: "Test Python, SQL, Statistics, Analytics, and Machine Learning fundamentals with instant explanations.",
              cta: "Take a Quiz",
            },
          ].map((item) => (
            <div
              key={item.title}
              className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-7 shadow-card"
            >
              <div>
                {item.icon}
                <h3 className="mt-4 font-display text-xl font-bold text-[#0B1324]">{item.title}</h3>
                <p className="mt-2 text-[15px] leading-relaxed text-slate-600">{item.desc}</p>
              </div>
              <div className="mt-6">
                <Link
                  to={item.to}
                  className="inline-flex items-center gap-1.5 text-[15px] font-semibold text-[#1D4ED8] hover:underline"
                >
                  {item.cta} <ArrowRight className="h-4 w-4" />
                </Link>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* About & Methodology */}
      <section className="border-t border-slate-200 bg-[#FAFBFD] py-16">
        <div className="mx-auto max-w-7xl px-5 sm:px-8">
          <div className="grid gap-8 lg:grid-cols-12 items-start">
            <div className="lg:col-span-7">
              <p className="text-sm font-bold uppercase tracking-widest text-[#1D4ED8]">
                About & Engineering
              </p>
              <h2 className="mt-2 font-display text-3xl font-extrabold text-[#0B1324]">
                Transparent career analytics—no black-box claims
              </h2>
              <p className="mt-3 text-base leading-relaxed text-slate-600">
                CareerIQ combines FastAPI, PostgreSQL/SQLite, Pandas, NumPy, scikit-learn TF-IDF
                cosine similarity, and a curated multi-sector skill taxonomy to show exactly how
                your resume aligns with target roles across Tech, Finance, Marketing, Product, HR,
                Operations, and Engineering.
              </p>
            </div>
            <div className="lg:col-span-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-card">
              <p className="text-xs font-bold uppercase tracking-wider text-slate-400">
                Created By
              </p>
              <h3 className="mt-1 font-display text-xl font-bold text-[#0B1324]">
                {CREATOR_CONFIG.name}
              </h3>
              <p className="mt-1 text-sm text-slate-600">{CREATOR_CONFIG.role}</p>
              <div className="mt-4 flex flex-wrap gap-3 text-sm font-semibold">
                {CREATOR_CONFIG.portfolioUrl && (
                  <a
                    href={CREATOR_CONFIG.portfolioUrl}
                    target="_blank"
                    rel="noreferrer"
                    className="text-[#1D4ED8] hover:underline"
                  >
                    Portfolio →
                  </a>
                )}
                {CREATOR_CONFIG.githubUrl && (
                  <a
                    href={CREATOR_CONFIG.githubUrl}
                    target="_blank"
                    rel="noreferrer"
                    className="text-slate-700 hover:underline"
                  >
                    GitHub →
                  </a>
                )}
                {CREATOR_CONFIG.linkedinUrl && (
                  <a
                    href={CREATOR_CONFIG.linkedinUrl}
                    target="_blank"
                    rel="noreferrer"
                    className="text-slate-700 hover:underline"
                  >
                    LinkedIn →
                  </a>
                )}
                <Link to="/resumes" className="text-[#0B1324] hover:underline">
                  Launch Workbench →
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* FAQ */}
      <section className="border-t border-slate-200 bg-white py-16 sm:py-20">
        <div className="mx-auto max-w-3xl px-5 sm:px-8">
          <h2 className="font-display text-3xl font-extrabold text-[#0B1324]">
            Common Questions
          </h2>
          <div className="mt-8 divide-y divide-slate-200 border-y border-slate-200">
            {FAQS.map((item, idx) => {
              const isOpen = openFaq === idx;
              return (
                <div key={item.q}>
                  <button
                    type="button"
                    onClick={() => setOpenFaq(isOpen ? null : idx)}
                    className="flex w-full items-center justify-between py-5 text-left text-lg font-semibold text-[#0B1324]"
                    aria-expanded={isOpen}
                  >
                    <span>{item.q}</span>
                    <ChevronDown
                      className={`h-5 w-5 shrink-0 text-slate-500 transition-transform ${
                        isOpen ? "rotate-180" : ""
                      }`}
                    />
                  </button>
                  {isOpen && (
                    <div className="pb-5 text-base leading-relaxed text-slate-600">{item.a}</div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-[#FAFBFD] py-10">
        <div className="mx-auto flex max-w-7xl flex-col items-start justify-between gap-6 px-5 sm:flex-row sm:items-center sm:px-8">
          <div>
            <span className="font-display text-lg font-extrabold text-[#0B1324]">CareerIQ</span>
            <p className="mt-1 text-sm text-slate-600">
              Built by <strong className="font-semibold text-[#0B1324]">{CREATOR_CONFIG.name}</strong> · Free career readiness workbench · Privacy-first resume parsing.
            </p>
          </div>
          <div className="flex flex-wrap gap-6 text-sm font-medium text-slate-700">
            {CREATOR_CONFIG.portfolioUrl && (
              <a
                href={CREATOR_CONFIG.portfolioUrl}
                target="_blank"
                rel="noreferrer"
                className="text-[#1D4ED8] hover:underline"
              >
                Portfolio
              </a>
            )}
            <Link to="/resumes" className="hover:text-[#0B1324]">Resume Check</Link>
            <Link to="/job-match" className="hover:text-[#0B1324]">Job Match</Link>
            <Link to="/careers" className="hover:text-[#0B1324]">Careers</Link>
            <Link to="/market" className="hover:text-[#0B1324]">Market Data</Link>
            <Link to="/auth" className="hover:text-[#0B1324]">Sign In</Link>
          </div>
        </div>
      </footer>
    </div>
  );
};
