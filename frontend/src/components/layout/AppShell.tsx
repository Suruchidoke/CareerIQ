import React, { useState } from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import {
  BarChart3,
  BookOpenCheck,
  BriefcaseBusiness,
  ChevronLeft,
  ChevronRight,
  Compass,
  FileSearch,
  GraduationCap,
  LayoutDashboard,
  LogOut,
  Menu,
  Target,
  UserCircle2,
  X,
} from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { CREATOR_CONFIG } from "../../config/creator";
import { Badge } from "../ui/Badge";
import { Button } from "../ui/Button";

interface NavGroup {
  heading: string;
  items: { to: string; label: string; icon: React.ReactNode }[];
}

const NAV_GROUPS: NavGroup[] = [
  {
    heading: "Analyze & Plan",
    items: [
      { to: "/resumes", label: "Resume Analyzer", icon: <FileSearch className="h-5 w-5" /> },
      { to: "/job-match", label: "Job Match", icon: <BriefcaseBusiness className="h-5 w-5" /> },
      { to: "/skill-gap", label: "Skill Gap", icon: <Target className="h-5 w-5" /> },
      { to: "/roadmap", label: "Learning Roadmap", icon: <GraduationCap className="h-5 w-5" /> },
    ],
  },
  {
    heading: "Explore & Practice",
    items: [
      { to: "/careers", label: "Career Explorer", icon: <Compass className="h-5 w-5" /> },
      { to: "/market", label: "Market Data", icon: <BarChart3 className="h-5 w-5" /> },
      { to: "/assessments", label: "Skill Quizzes", icon: <BookOpenCheck className="h-5 w-5" /> },
    ],
  },
  {
    heading: "My Account",
    items: [
      { to: "/dashboard", label: "Saved Dashboard", icon: <LayoutDashboard className="h-5 w-5" /> },
      { to: "/profile", label: "Profile & Privacy", icon: <UserCircle2 className="h-5 w-5" /> },
    ],
  },
];

const ROUTE_TITLES: Record<string, string> = {
  "/dashboard": "Saved Progress Dashboard",
  "/resumes": "Resume Analyzer",
  "/job-match": "Job Match Analyzer",
  "/skill-gap": "Skill Gap Analysis",
  "/roadmap": "Personalized Learning Roadmap",
  "/careers": "Career Path Explorer",
  "/market": "Job Market Intelligence",
  "/assessments": "Skill Quizzes",
  "/profile": "Profile & Data Privacy",
};

export const AppShell: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, logout } = useAuth();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();

  const currentTitle = ROUTE_TITLES[location.pathname] || "Workspace";

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  const renderNavLinks = (onClick?: () => void) => (
    <nav aria-label="Primary Sidebar" className="space-y-6 px-3 py-5">
      {NAV_GROUPS.map((group) => (
        <div key={group.heading}>
          {!collapsed && (
            <p className="px-3.5 pb-2 text-xs font-bold uppercase tracking-wider text-slate-400">
              {group.heading}
            </p>
          )}
          <div className="space-y-1">
            {group.items.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={onClick}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-base font-medium transition-colors ${
                    isActive
                      ? "bg-[#0B1324] text-white font-semibold"
                      : "text-slate-700 hover:bg-slate-100 hover:text-[#0B1324]"
                  }`
                }
                title={collapsed ? item.label : undefined}
              >
                <span className="shrink-0">{item.icon}</span>
                {!collapsed && <span className="truncate">{item.label}</span>}
              </NavLink>
            ))}
          </div>
        </div>
      ))}
    </nav>
  );

  return (
    <div className="min-h-screen bg-[#FAFBFD] text-[#0B1324] flex">
      {/* Desktop Sidebar */}
      <aside
        className={`hidden lg:flex flex-col border-r border-slate-200 bg-white transition-all duration-200 ${
          collapsed ? "w-20" : "w-72"
        }`}
      >
        <div className="flex h-16 items-center justify-between border-b border-slate-100 px-4">
          <Link to="/" className="flex items-center gap-2.5 overflow-hidden">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#0B1324] text-white font-display font-extrabold text-sm">
              IQ
            </div>
            {!collapsed && (
              <span className="font-display text-xl font-extrabold tracking-tight text-[#0B1324]">
                CareerIQ
              </span>
            )}
          </Link>
          <button
            type="button"
            onClick={() => setCollapsed((c) => !c)}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            {collapsed ? <ChevronRight className="h-5 w-5" /> : <ChevronLeft className="h-5 w-5" />}
          </button>
        </div>

        <div className="flex-1 overflow-y-auto">{renderNavLinks()}</div>

        {!collapsed && (
          <div className="border-t border-slate-100 px-5 py-4 text-xs text-slate-500">
            Built by <span className="font-semibold text-navy-900">{CREATOR_CONFIG.name}</span>
            {CREATOR_CONFIG.portfolioUrl && (
              <>
                {" · "}
                <a
                  href={CREATOR_CONFIG.portfolioUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="font-medium text-[#1D4ED8] hover:underline"
                >
                  Portfolio
                </a>
              </>
            )}
          </div>
        )}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-10 flex w-72 flex-col bg-white shadow-elevated">
            <div className="flex h-16 items-center justify-between border-b border-slate-100 px-4">
              <Link to="/" className="flex items-center gap-2.5" onClick={() => setMobileOpen(false)}>
                <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#0B1324] text-white font-display font-extrabold text-sm">
                  IQ
                </div>
                <span className="font-display text-xl font-extrabold text-[#0B1324]">CareerIQ</span>
              </Link>
              <button
                type="button"
                onClick={() => setMobileOpen(false)}
                className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100"
                aria-label="Close navigation menu"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="flex-1 overflow-y-auto">{renderNavLinks(() => setMobileOpen(false))}</div>
          </aside>
        </div>
      )}

      {/* Main Content */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-slate-200 bg-white/95 px-5 backdrop-blur-sm sm:px-8">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
              aria-label="Open navigation menu"
            >
              <Menu className="h-5 w-5" />
            </button>
            <nav aria-label="Breadcrumb" className="flex items-center gap-2 text-base min-w-0">
              <Link to="/" className="hidden sm:inline text-slate-500 hover:text-slate-800">
                CareerIQ
              </Link>
              <span className="hidden sm:inline text-slate-300">/</span>
              <span className="truncate font-semibold text-[#0B1324]">{currentTitle}</span>
            </nav>
          </div>

          <div className="flex items-center gap-3">
            {user ? (
              <>
                {user.is_demo && <Badge tone="indigo">Demo Account</Badge>}
                <Link
                  to="/profile"
                  className="hidden sm:flex items-center gap-2 rounded-xl border border-slate-200 px-3.5 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
                >
                  <UserCircle2 className="h-4 w-4 text-blue-700" />
                  <span className="max-w-[160px] truncate">{user.full_name}</span>
                </Link>
                <Button variant="ghost" size="sm" onClick={handleLogout}>
                  <LogOut className="h-4 w-4" />
                  <span className="hidden sm:inline">Sign Out</span>
                </Button>
              </>
            ) : (
              <div className="flex items-center gap-2.5">
                <Link to="/auth?demo=1">
                  <Button variant="ghost" size="sm">Try Demo</Button>
                </Link>
                <Link to="/auth">
                  <Button variant="outline" size="sm">Sign In</Button>
                </Link>
                <Link to="/auth?mode=register">
                  <Button size="sm">Save Progress</Button>
                </Link>
              </div>
            )}
          </div>
        </header>

        <main className="flex-1 px-5 py-8 sm:px-8">
          <div className="mx-auto max-w-7xl">{children}</div>
        </main>
      </div>
    </div>
  );
};
