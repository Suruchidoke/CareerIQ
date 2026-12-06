import React from "react";
import { BrowserRouter, Link, Navigate, Route, Routes } from "react-router-dom";
import { Lock } from "lucide-react";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { GuestWorkspaceProvider } from "./context/GuestWorkspaceContext";
import { AppShell } from "./components/layout/AppShell";
import { Button } from "./components/ui/Button";
import { Card, CardBody } from "./components/ui/Card";
import { LoadingSkeleton } from "./components/ui/LoadingSkeleton";
import { LandingPage } from "./pages/LandingPage";
import { AuthPage } from "./pages/AuthPage";
import { DashboardPage } from "./pages/DashboardPage";
import { ProfilePage } from "./pages/ProfilePage";
import { ResumeAnalyzerPage } from "./pages/ResumeAnalyzerPage";
import { JobMatchPage } from "./pages/JobMatchPage";
import { SkillGapPage } from "./pages/SkillGapPage";
import { RoadmapPage } from "./pages/RoadmapPage";
import { CareerExplorerPage } from "./pages/CareerExplorerPage";
import { MarketIntelligencePage } from "./pages/MarketIntelligencePage";
import { AssessmentsPage } from "./pages/AssessmentsPage";

const AccountRequiredShell: React.FC<{ title: string; children: React.ReactNode }> = ({
  title,
  children,
}) => {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <AppShell>
        <LoadingSkeleton lines={6} />
      </AppShell>
    );
  }
  if (!user) {
    return (
      <AppShell>
        <Card className="mx-auto max-w-xl">
          <CardBody className="py-10 text-center space-y-4">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-blue-50 text-blue-600">
              <Lock className="h-6 w-6" />
            </div>
            <h1 className="text-2xl font-bold text-navy-900">{title}</h1>
            <p className="text-base text-slate-600">
              You can use Resume Analyzer, Job Match, Skill Gap, Roadmaps, Career Explorer, Market Data,
              and Quizzes right away without logging in. Sign in or load the Demo Account to save your
              progress across sessions.
            </p>
            <div className="flex flex-wrap justify-center gap-3 pt-2">
              <Link to="/auth?demo=1">
                <Button variant="outline">Try Demo Account</Button>
              </Link>
              <Link to="/auth?mode=register">
                <Button>Create Free Account</Button>
              </Link>
              <Link to="/resumes">
                <Button variant="ghost">Use Tools Without Login</Button>
              </Link>
            </div>
          </CardBody>
        </Card>
      </AppShell>
    );
  }
  return <AppShell>{children}</AppShell>;
};

export const App: React.FC = () => {
  return (
    <AuthProvider>
      <GuestWorkspaceProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/auth" element={<AuthPage />} />
            <Route
              path="/resumes"
              element={
                <AppShell>
                  <ResumeAnalyzerPage />
                </AppShell>
              }
            />
            <Route
              path="/job-match"
              element={
                <AppShell>
                  <JobMatchPage />
                </AppShell>
              }
            />
            <Route
              path="/skill-gap"
              element={
                <AppShell>
                  <SkillGapPage />
                </AppShell>
              }
            />
            <Route
              path="/roadmap"
              element={
                <AppShell>
                  <RoadmapPage />
                </AppShell>
              }
            />
            <Route
              path="/careers"
              element={
                <AppShell>
                  <CareerExplorerPage />
                </AppShell>
              }
            />
            <Route
              path="/market"
              element={
                <AppShell>
                  <MarketIntelligencePage />
                </AppShell>
              }
            />
            <Route
              path="/assessments"
              element={
                <AppShell>
                  <AssessmentsPage />
                </AppShell>
              }
            />
            <Route
              path="/dashboard"
              element={
                <AccountRequiredShell title="Sign in to view your Saved Dashboard">
                  <DashboardPage />
                </AccountRequiredShell>
              }
            />
            <Route
              path="/profile"
              element={
                <AccountRequiredShell title="Sign in to manage your Profile & Privacy">
                  <ProfilePage />
                </AccountRequiredShell>
              }
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </GuestWorkspaceProvider>
    </AuthProvider>
  );
};

export default App;
