import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Award, CheckCircle2, Play, RotateCcw, XCircle } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api, ApiError } from "../services/api";
import type { AssessmentAttempt, AssessmentCategory, QuizQuestion } from "../types";
import { Alert } from "../components/ui/Alert";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card, CardBody, CardHeader } from "../components/ui/Card";
import { LoadingSkeleton } from "../components/ui/LoadingSkeleton";

type QuizResultView = Omit<AssessmentAttempt, "created_at"> & { created_at?: string };

export const AssessmentsPage: React.FC = () => {
  const { user } = useAuth();
  const [categories, setCategories] = useState<AssessmentCategory[]>([]);
  const [history, setHistory] = useState<AssessmentAttempt[]>([]);
  const [activeCategory, setActiveCategory] = useState<AssessmentCategory | null>(null);
  const [questions, setQuestions] = useState<QuizQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [result, setResult] = useState<QuizResultView | null>(null);

  const [loading, setLoading] = useState(true);
  const [loadingQuiz, setLoadingQuiz] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadInitial = async () => {
    setLoading(true);
    setError(null);
    try {
      const cats = await api.listAssessmentCategories();
      setCategories(cats);
      if (user) {
        const hist = await api.getAssessmentHistory();
        setHistory(hist);
      } else {
        setHistory([]);
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load assessments.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    document.title = "Skill Assessments — CareerIQ";
    void loadInitial();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  const startQuiz = async (category: AssessmentCategory) => {
    setLoadingQuiz(true);
    setError(null);
    setResult(null);
    setAnswers({});
    try {
      const qs = await api.getAssessmentQuestions(category.slug);
      setActiveCategory(category);
      setQuestions(qs);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load quiz questions.");
    } finally {
      setLoadingQuiz(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeCategory) return;
    if (Object.keys(answers).length < questions.length) {
      setError("Please answer all questions before submitting.");
      return;
    }

    setSubmitting(true);
    setError(null);
    try {
      if (user) {
        const attempt = await api.submitAssessment({
          category_slug: activeCategory.slug,
          answers,
        });
        setResult(attempt);
        const updatedHist = await api.getAssessmentHistory();
        setHistory(updatedHist);
      } else {
        const guestResult = await api.publicScoreAssessment({
          category_slug: activeCategory.slug,
          answers,
        });
        setResult(guestResult);
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to submit assessment.");
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return <LoadingSkeleton lines={8} />;
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-navy-900">Skill Assessments</h1>
        <p className="mt-1.5 text-base text-slate-600">
          Topic-wise practice quizzes with immediate explanations—open to everyone without logging in.
        </p>
      </div>

      <Alert variant="info" title="Practice Assessments vs. Professional Certifications">
        These quizzes are self-paced practice checks designed to highlight learning areas. They are{" "}
        <strong>not</strong> proctored or validated professional certifications.
        {!user && (
          <>
            {" "}
            <Link to="/auth?mode=register" className="font-semibold underline">
              Create a free account
            </Link>{" "}
            if you want to save your score history.
          </>
        )}
      </Alert>

      {error && <Alert variant="error">{error}</Alert>}

      {activeCategory && !result && (
        <Card>
          <CardHeader
            title={`${activeCategory.name} Practice Check`}
            subtitle={`${questions.length} multiple-choice questions · ${activeCategory.difficulty_level}`}
            action={
              <Button
                variant="ghost"
                size="sm"
                onClick={() => {
                  setActiveCategory(null);
                  setQuestions([]);
                }}
              >
                Cancel Quiz
              </Button>
            }
          />
          <CardBody>
            {loadingQuiz ? (
              <LoadingSkeleton lines={5} />
            ) : (
              <form onSubmit={handleSubmit} className="space-y-6">
                {questions.map((q, idx) => (
                  <div key={q.id} className="rounded-xl border border-slate-200 p-5">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-sm font-semibold uppercase text-blue-600">
                        Question {idx + 1} of {questions.length}
                      </span>
                      <Badge tone="slate">{q.difficulty}</Badge>
                    </div>
                    <p className="mt-2.5 text-base font-semibold text-navy-900">{q.prompt}</p>
                    <div className="mt-3.5 space-y-2.5">
                      {q.options.map((opt, optIdx) => {
                        const checked = answers[q.id] === optIdx;
                        return (
                          <label
                            key={optIdx}
                            className={`flex cursor-pointer items-start gap-3 rounded-xl border px-4 py-3 text-[15px] transition-colors ${
                              checked
                                ? "border-blue-500 bg-blue-50/60 text-navy-900"
                                : "border-slate-200 hover:bg-slate-50"
                            }`}
                          >
                            <input
                              type="radio"
                              name={`q-${q.id}`}
                              checked={checked}
                              onChange={() => setAnswers((prev) => ({ ...prev, [q.id]: optIdx }))}
                              className="mt-1"
                            />
                            <span>{opt}</span>
                          </label>
                        );
                      })}
                    </div>
                  </div>
                ))}

                <div className="flex items-center justify-between">
                  <span className="text-sm text-slate-600">
                    Answered {Object.keys(answers).length} / {questions.length}
                  </span>
                  <Button type="submit" size="lg" loading={submitting}>
                    Submit Practice Assessment
                  </Button>
                </div>
              </form>
            )}
          </CardBody>
        </Card>
      )}

      {result && (
        <Card className="border-blue-200">
          <CardHeader
            title={`${result.category_name} Results`}
            subtitle={result.disclaimer}
            action={
              <div className="flex items-center gap-2">
                <Badge tone={result.score_pct >= 75 ? "emerald" : "amber"}>
                  Score: {result.score_pct}% ({result.correct_count}/{result.total_questions})
                </Badge>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setResult(null);
                    setActiveCategory(null);
                  }}
                >
                  <RotateCcw className="h-4 w-4" /> Back to Topics
                </Button>
              </div>
            }
          />
          <CardBody className="space-y-4">
            {result.answers_detail.map((item, idx) => (
              <div
                key={item.question_id}
                className={`rounded-xl border p-4 ${
                  item.is_correct
                    ? "border-emerald-200 bg-emerald-50/30"
                    : "border-rose-200 bg-rose-50/30"
                }`}
              >
                <div className="flex items-start gap-3">
                  {item.is_correct ? (
                    <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" />
                  ) : (
                    <XCircle className="mt-0.5 h-5 w-5 shrink-0 text-rose-600" />
                  )}
                  <div className="space-y-1.5 text-[15px]">
                    <p className="font-semibold text-navy-900">
                      {idx + 1}. {item.prompt}
                    </p>
                    <p className="text-sm text-slate-700">
                      <strong>Your answer:</strong>{" "}
                      {item.selected_index >= 0 ? item.options[item.selected_index] : "None"} ·{" "}
                      <strong>Correct answer:</strong> {item.options[item.correct_index]}
                    </p>
                    <p className="text-sm text-slate-600">{item.explanation}</p>
                  </div>
                </div>
              </div>
            ))}
          </CardBody>
        </Card>
      )}

      {!activeCategory && (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {categories.map((cat) => (
            <Card key={cat.slug} className="flex flex-col justify-between">
              <CardBody className="space-y-3">
                <div className="flex items-center justify-between gap-2">
                  <Badge tone="indigo">{cat.question_count} Questions</Badge>
                  <span className="text-sm text-slate-500">{cat.difficulty_level}</span>
                </div>
                <h2 className="text-xl font-bold text-navy-900">{cat.name}</h2>
                <p className="text-[15px] text-slate-600">{cat.description}</p>
              </CardBody>
              <div className="border-t border-slate-100 px-6 py-4">
                <Button className="w-full" onClick={() => void startQuiz(cat)}>
                  <Play className="h-4 w-4" /> Start Practice Quiz
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      {history.length > 0 && (
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader title="Recent Assessment Scores" />
            <CardBody>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={[...history].reverse().slice(-8)}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis dataKey="category_name" tick={{ fontSize: 12 }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                    <Tooltip formatter={(v: number) => [`${v}%`, "Score"]} />
                    <Bar dataKey="score_pct" fill="#6366F1" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardBody>
          </Card>

          <Card>
            <CardHeader title="Attempt History" />
            <CardBody className="space-y-2.5">
              {history.map((att) => (
                <div
                  key={att.id}
                  className="flex items-center justify-between rounded-xl border border-slate-200 px-4 py-3"
                >
                  <div className="flex items-center gap-3">
                    <Award className="h-5 w-5 text-indigo-600" />
                    <div>
                      <p className="text-base font-semibold text-navy-900">{att.category_name}</p>
                      <p className="text-sm text-slate-500">
                        {att.correct_count}/{att.total_questions} correct ·{" "}
                        {new Date(att.created_at).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                  <Badge tone={att.score_pct >= 75 ? "emerald" : "blue"}>{att.score_pct}%</Badge>
                </div>
              ))}
            </CardBody>
          </Card>
        </div>
      )}
    </div>
  );
};
