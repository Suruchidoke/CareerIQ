import React, { useEffect, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { ApiError } from "../services/api";
import { Alert } from "../components/ui/Alert";
import { Button } from "../components/ui/Button";
import { Card, CardBody } from "../components/ui/Card";

export const AuthPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const initialMode = searchParams.get("mode") === "register" ? "register" : "login";
  const isDemoHint = searchParams.get("demo") === "1";

  const [mode, setMode] = useState<"login" | "register">(initialMode);
  const [email, setEmail] = useState(isDemoHint ? "demo@careeriq.local" : "");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState(isDemoHint ? "DemoCareerIQ2026!" : "");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const { user, login, register } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    document.title = mode === "login" ? "Sign In — CareerIQ" : "Create Account — CareerIQ";
  }, [mode]);

  useEffect(() => {
    if (user) {
      navigate("/dashboard", { replace: true });
    }
  }, [user, navigate]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!email.trim() || !email.includes("@")) {
      setError("Please enter a valid email address.");
      return;
    }
    if (mode === "register" && fullName.trim().length < 2) {
      setError("Please enter your full name (at least 2 characters).");
      return;
    }
    if (password.length < 8 && mode === "register") {
      setError("Password must be at least 8 characters long.");
      return;
    }

    setSubmitting(true);
    try {
      if (mode === "login") {
        await login(email.trim(), password);
      } else {
        await register(email.trim(), fullName.trim(), password);
      }
      navigate("/dashboard");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Authentication failed. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleDemoFill = async () => {
    setError(null);
    setSubmitting(true);
    try {
      await login("demo@careeriq.local", "DemoCareerIQ2026!");
      navigate("/dashboard");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not sign into demo account.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col justify-center px-4 py-12 sm:px-6">
      <div className="mx-auto w-full max-w-md">
        <Link
          to="/"
          className="mb-6 inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-navy-900"
        >
          <ArrowLeft className="h-4 w-4" /> Back to CareerIQ home
        </Link>

        <Card className="shadow-elevated">
          <CardBody className="p-6 sm:p-8">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#0B1324] text-white font-display font-extrabold text-sm">
                IQ
              </div>
              <div>
                <h1 className="text-xl font-bold text-navy-900">
                  {mode === "login" ? "Sign in to CareerIQ" : "Create your free account"}
                </h1>
                <p className="text-sm text-slate-500">Save resumes, roadmaps, and quiz scores</p>
              </div>
            </div>

            <div className="mt-6 grid grid-cols-2 rounded-xl bg-slate-100 p-1">
              <button
                type="button"
                onClick={() => {
                  setMode("login");
                  setError(null);
                }}
                className={`rounded-lg py-2.5 text-sm font-semibold transition-colors ${
                  mode === "login" ? "bg-white text-navy-900 shadow-sm" : "text-slate-600"
                }`}
              >
                Sign In
              </button>
              <button
                type="button"
                onClick={() => {
                  setMode("register");
                  setError(null);
                }}
                className={`rounded-lg py-2.5 text-sm font-semibold transition-colors ${
                  mode === "register" ? "bg-white text-navy-900 shadow-sm" : "text-slate-600"
                }`}
              >
                Register
              </button>
            </div>

            {error && (
              <Alert variant="error" className="mt-4">
                {error}
              </Alert>
            )}

            <form onSubmit={handleSubmit} className="mt-5 space-y-4" noValidate>
              {mode === "register" && (
                <div>
                  <label htmlFor="fullName" className="block text-sm font-semibold text-slate-700">
                    Full Name
                  </label>
                  <input
                    id="fullName"
                    type="text"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    placeholder="Alex Rivera"
                    required
                    className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-base text-navy-900 placeholder-slate-400 focus:border-blue-600"
                  />
                </div>
              )}

              <div>
                <label htmlFor="email" className="block text-sm font-semibold text-slate-700">
                  Email Address
                </label>
                <input
                  id="email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@example.com"
                  required
                  className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-base text-navy-900 placeholder-slate-400 focus:border-blue-600"
                />
              </div>

              <div>
                <label htmlFor="password" className="block text-sm font-semibold text-slate-700">
                  Password
                </label>
                <input
                  id="password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder={mode === "register" ? "Minimum 8 characters" : "Enter your password"}
                  required
                  className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-base text-navy-900 placeholder-slate-400 focus:border-blue-600"
                />
              </div>

              <Button type="submit" size="lg" className="w-full" loading={submitting}>
                {mode === "login" ? "Sign In" : "Create Account"}
              </Button>
            </form>

            <div className="mt-6 border-t border-slate-100 pt-5">
              <p className="text-sm text-slate-600 text-center">
                Want to inspect a populated workspace first?
              </p>
              <Button
                type="button"
                variant="outline"
                size="lg"
                className="mt-3 w-full"
                onClick={handleDemoFill}
                disabled={submitting}
              >
                Sign In with Sample Demo Account
              </Button>
              <p className="mt-2.5 text-xs text-center text-slate-500">
                Demo account (`demo@careeriq.local`) contains clearly labelled sample data.
              </p>
            </div>
          </CardBody>
        </Card>
      </div>
    </div>
  );
};
