import React, { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, CheckCircle2, FileText, Trash2, UploadCloud, XCircle } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useGuestWorkspace } from "../context/GuestWorkspaceContext";
import { api, ApiError } from "../services/api";
import type { GuestResumeAnalysis, ResumeDetail, ResumeSummary } from "../types";
import { Alert } from "../components/ui/Alert";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card, CardBody, CardHeader } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { LoadingSkeleton } from "../components/ui/LoadingSkeleton";
import { ProgressBar } from "../components/ui/ProgressBar";

const MAX_BYTES = 5 * 1024 * 1024;

export const ResumeAnalyzerPage: React.FC = () => {
  const { user } = useAuth();
  const { guestResume, setGuestResume } = useGuestWorkspace();

  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const [resumes, setResumes] = useState<ResumeSummary[]>([]);
  const [selected, setSelected] = useState<ResumeDetail | GuestResumeAnalysis | null>(null);
  const [loading, setLoading] = useState<boolean>(!!user);
  const [uploading, setUploading] = useState(false);
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [showRawText, setShowRawText] = useState(false);
  const [inputMode, setInputMode] = useState<"file" | "text">("file");
  const [pastedText, setPastedText] = useState("");
  const [pastedLabel, setPastedLabel] = useState("Pasted Resume");
  const [sampleResumes, setSampleResumes] = useState<
    { id: string; label: string; target_role: string; text: string }[]
  >([]);

  const loadAccountResumes = async (selectId?: number) => {
    if (!user) {
      setLoading(false);
      setSelected(guestResume);
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const list = await api.listResumes();
      setResumes(list);
      const targetId = selectId ?? list[0]?.id;
      if (targetId) {
        const detail = await api.getResume(targetId);
        setSelected(detail);
      } else {
        setSelected(null);
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load resumes.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    document.title = "Resume Analyzer — CareerIQ";
    void loadAccountResumes();
    void api
      .listSampleResumes()
      .then((list) => setSampleResumes(list))
      .catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  const handleAnalyzeText = async (textOverride?: string, labelOverride?: string, targetRole?: string) => {
    const content = (textOverride ?? pastedText).trim();
    if (content.length < 40) {
      setError("Please paste at least 40 characters of resume text (or choose a sample resume).");
      return;
    }
    setError(null);
    setSuccess(null);
    setUploading(true);
    try {
      const result = await api.publicResumeAnalyzeText({
        resume_text: content,
        filename: labelOverride || pastedLabel || "pasted_resume.txt",
        target_role: targetRole,
      });
      setGuestResume(result);
      setSelected(result);
      setSuccess(
        `Analyzed "${result.original_filename}". Extracted ${result.extracted_skills.length} normalized skills ready for Job Match and Skill Gap.`
      );
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not analyze resume text.");
    } finally {
      setUploading(false);
    }
  };

  const handleFile = async (file: File | undefined) => {
    if (!file) return;
    setError(null);
    setSuccess(null);

    const ext = file.name.split(".").pop()?.toLowerCase() || "";
    if (!["pdf", "docx"].includes(ext)) {
      setError("Invalid file type. Please upload a .pdf or .docx file.");
      return;
    }
    if (file.size > MAX_BYTES) {
      setError("File size exceeds 5 MB. Please upload a smaller resume file.");
      return;
    }
    if (file.size < 32) {
      setError("The selected file appears to be empty.");
      return;
    }

    setUploading(true);
    try {
      if (user) {
        const created = await api.uploadResume(file);
        setSuccess(`Analyzed and saved "${created.original_filename}" to your private account.`);
        await loadAccountResumes(created.id);
      } else {
        const guestResult = await api.publicResumeAnalyze(file);
        setGuestResume(guestResult);
        setSelected(guestResult);
        setSuccess(
          `Analyzed "${guestResult.original_filename}" in memory (not stored on server). Your skills are ready to use in Job Match and Skill Gap.`
        );
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Resume analysis failed.");
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  const handleSelectResume = async (id: number) => {
    setError(null);
    setShowRawText(false);
    try {
      const detail = await api.getResume(id);
      setSelected(detail);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not load resume details.");
    }
  };

  const handleDeleteResume = async (id: number) => {
    setDeletingId(id);
    setError(null);
    setSuccess(null);
    try {
      await api.deleteResume(id);
      setSuccess("Resume and stored file deleted permanently.");
      await loadAccountResumes();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to delete resume.");
    } finally {
      setDeletingId(null);
    }
  };

  const activeAccountId = selected && "id" in selected ? selected.id : null;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-navy-900">Resume Analyzer</h1>
        <p className="mt-1.5 text-base text-slate-600">
          Upload a PDF or DOCX resume (max 5 MB) to extract normalized skills, check missing sections, and get quality feedback.
        </p>
      </div>

      {!user && (
        <Alert variant="info" title="Guest Mode — No Login Required">
          Your file is parsed in memory and never saved to the server. Extracted skills stay available in your browser tab so you can immediately run{" "}
          <Link to="/job-match" className="font-semibold underline">Job Match</Link> or{" "}
          <Link to="/skill-gap" className="font-semibold underline">Skill Gap</Link>.{" "}
          <Link to="/auth?mode=register" className="font-semibold underline">Create a free account</Link> if you want to save resumes permanently.
        </Alert>
      )}

      {error && <Alert variant="error">{error}</Alert>}
      {success && <Alert variant="success">{success}</Alert>}

      {/* Upload Dropzone or Text/Sample Tab */}
      <Card>
        <CardHeader
          title="Analyze a Resume"
          subtitle="Upload a PDF/DOCX file, paste resume text, or load a sample profile"
          action={
            <div className="inline-flex rounded-xl border border-slate-200 bg-slate-100 p-1">
              <button
                type="button"
                onClick={() => setInputMode("file")}
                className={`rounded-lg px-3.5 py-1.5 text-sm font-semibold transition-colors ${
                  inputMode === "file" ? "bg-white text-navy-900 shadow-sm" : "text-slate-600"
                }`}
              >
                Upload PDF / DOCX
              </button>
              <button
                type="button"
                onClick={() => setInputMode("text")}
                className={`rounded-lg px-3.5 py-1.5 text-sm font-semibold transition-colors ${
                  inputMode === "text" ? "bg-white text-navy-900 shadow-sm" : "text-slate-600"
                }`}
              >
                Paste Text or Sample
              </button>
            </div>
          }
        />
        <CardBody>
          {inputMode === "file" ? (
            <div
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                void handleFile(e.dataTransfer.files?.[0]);
              }}
              className="flex flex-col items-center justify-center rounded-2xl border-2 border-dashed border-slate-300 bg-slate-50/70 px-6 py-10 text-center transition-colors hover:border-blue-400"
            >
              <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-blue-50 text-blue-600">
                <UploadCloud className="h-6 w-6" />
              </div>
              <p className="text-base font-semibold text-navy-900">
                Drag & drop your PDF or DOCX resume here
              </p>
              <p className="mt-1 text-sm text-slate-500">
                Max size 5 MB · Scanned image-only PDFs without selectable text are not supported
              </p>
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                className="hidden"
                onChange={(e) => void handleFile(e.target.files?.[0])}
              />
              <Button
                className="mt-5"
                size="lg"
                loading={uploading}
                onClick={() => fileInputRef.current?.click()}
              >
                Choose PDF or DOCX File
              </Button>
            </div>
          ) : (
            <div className="space-y-4">
              {sampleResumes.length > 0 && (
                <div className="flex flex-wrap items-center gap-2.5">
                  <span className="text-sm font-semibold text-slate-700">Try a sample resume:</span>
                  {sampleResumes.map((sr) => (
                    <Button
                      key={sr.id}
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => {
                        setPastedText(sr.text);
                        setPastedLabel(sr.label);
                        void handleAnalyzeText(sr.text, sr.label, sr.target_role);
                      }}
                    >
                      {sr.label}
                    </Button>
                  ))}
                </div>
              )}
              <textarea
                rows={7}
                value={pastedText}
                onChange={(e) => setPastedText(e.target.value)}
                placeholder="Paste your resume sections (Summary, Education, Experience, Projects, Skills) here..."
                className="w-full rounded-xl border border-slate-300 px-4 py-3 text-sm"
              />
              <div className="flex justify-end">
                <Button
                  size="lg"
                  loading={uploading}
                  onClick={() => void handleAnalyzeText()}
                >
                  Analyze Pasted Resume
                </Button>
              </div>
            </div>
          )}
        </CardBody>
      </Card>

      {loading ? (
        <LoadingSkeleton lines={6} />
      ) : !selected && resumes.length === 0 ? (
        <EmptyState
          icon={<FileText className="h-6 w-6" />}
          title="No resume analyzed yet"
          description="Upload a PDF or DOCX resume above to inspect your completeness score, detected skills, and suggestions."
        />
      ) : (
        <div className={`grid gap-6 ${user && resumes.length > 0 ? "lg:grid-cols-3" : ""}`}>
          {/* Saved Resumes List (Signed-in Users) */}
          {user && resumes.length > 0 && (
            <Card className="lg:col-span-1 h-fit">
              <CardHeader title="Your Saved Resumes" subtitle={`${resumes.length} stored privately`} />
              <CardBody className="space-y-2.5 p-4">
                {resumes.map((r) => {
                  const isActive = activeAccountId === r.id;
                  return (
                    <div
                      key={r.id}
                      className={`flex items-center justify-between gap-2 rounded-xl border p-3.5 transition-colors ${
                        isActive ? "border-blue-500 bg-blue-50/50" : "border-slate-200 hover:bg-slate-50"
                      }`}
                    >
                      <button
                        type="button"
                        onClick={() => void handleSelectResume(r.id)}
                        className="min-w-0 flex-1 text-left"
                      >
                        <p className="truncate text-base font-semibold text-navy-900">
                          {r.original_filename}
                        </p>
                        <p className="mt-0.5 text-sm text-slate-500">
                          {r.file_type.toUpperCase()} · {r.word_count} words · {r.completeness_score}%
                        </p>
                      </button>
                      <button
                        type="button"
                        disabled={deletingId === r.id}
                        onClick={() => void handleDeleteResume(r.id)}
                        className="rounded-lg p-2 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                        aria-label={`Delete ${r.original_filename}`}
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  );
                })}
              </CardBody>
            </Card>
          )}

          {/* Selected Analysis */}
          {selected && (
            <div className={`space-y-6 ${user && resumes.length > 0 ? "lg:col-span-2" : ""}`}>
              <Card>
                <CardHeader
                  title={selected.original_filename}
                  subtitle={`${selected.word_count} words · ${(selected.file_size_bytes / 1024).toFixed(1)} KB`}
                  action={
                    <div className="flex flex-wrap items-center gap-2">
                      <Badge tone={selected.completeness_score >= 75 ? "emerald" : "amber"}>
                        Completeness: {selected.completeness_score}/100
                      </Badge>
                      <Link to="/job-match">
                        <Button size="sm">
                          Match Against Jobs <ArrowRight className="h-4 w-4" />
                        </Button>
                      </Link>
                    </div>
                  }
                />
                <CardBody className="space-y-6">
                  <ProgressBar
                    value={selected.completeness_score}
                    label="Resume Completeness & Quality Score"
                    tone={selected.completeness_score >= 75 ? "emerald" : "blue"}
                  />

                  {/* Sections */}
                  <div>
                    <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-500">
                      Section Detection
                    </h3>
                    <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-3">
                      {Object.entries(selected.detected_sections).map(([sec, found]) => (
                        <div
                          key={sec}
                          className={`flex items-center gap-2.5 rounded-xl border px-3.5 py-2.5 text-sm font-medium ${
                            found
                              ? "border-emerald-200 bg-emerald-50/50 text-emerald-900"
                              : "border-slate-200 bg-slate-50 text-slate-500"
                          }`}
                        >
                          {found ? (
                            <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                          ) : (
                            <XCircle className="h-4 w-4 text-slate-400" />
                          )}
                          <span className="capitalize">{sec}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Extracted Skills */}
                  <div>
                    <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-500">
                      Identified & Normalized Skills ({selected.extracted_skills.length})
                    </h3>
                    {selected.extracted_skills.length > 0 ? (
                      <div className="mt-3 flex flex-wrap gap-2">
                        {selected.extracted_skills.map((sk) => (
                          <Badge key={sk.skill_name} tone="blue">
                            {sk.skill_name}
                            <span className="opacity-75">· {Math.round(sk.confidence * 100)}%</span>
                          </Badge>
                        ))}
                      </div>
                    ) : (
                      <p className="mt-2 text-base text-slate-500">
                        No taxonomy skills matched. Ensure your skills are written in selectable text.
                      </p>
                    )}
                  </div>

                  {/* Keyword Suggestions */}
                  {selected.keyword_suggestions.length > 0 && (
                    <div>
                      <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-500">
                        Suggested Keywords to Consider (If Applicable)
                      </h3>
                      <div className="mt-3 flex flex-wrap gap-2">
                        {selected.keyword_suggestions.map((kw) => (
                          <Badge key={kw} tone="indigo">
                            + {kw}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Quality Feedback */}
                  <div>
                    <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-500">
                      Actionable Improvements
                    </h3>
                    <ul className="mt-3 space-y-2.5">
                      {selected.quality_feedback.map((tip, idx) => (
                        <li
                          key={idx}
                          className="rounded-xl border border-slate-200 bg-slate-50/70 px-4 py-3 text-[15px] text-slate-700"
                        >
                          {tip}
                        </li>
                      ))}
                    </ul>
                  </div>

                  {/* Next Actions + Raw Text Toggle */}
                  <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-4">
                    <Button variant="outline" size="sm" onClick={() => setShowRawText((s) => !s)}>
                      {showRawText ? "Hide Extracted Text" : "Preview Extracted Text"}
                    </Button>
                    <div className="flex flex-wrap gap-2">
                      <Link to="/skill-gap">
                        <Button variant="outline" size="sm">
                          Check Skill Gaps <ArrowRight className="h-4 w-4" />
                        </Button>
                      </Link>
                      <Link to="/roadmap">
                        <Button size="sm">
                          Build Learning Roadmap <ArrowRight className="h-4 w-4" />
                        </Button>
                      </Link>
                    </div>
                  </div>

                  {showRawText && (
                    <pre className="max-h-72 overflow-auto whitespace-pre-wrap rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">
                      {selected.extracted_text}
                    </pre>
                  )}
                </CardBody>
              </Card>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
