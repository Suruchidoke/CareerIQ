import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus, Trash2, X } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api, ApiError } from "../services/api";
import type { CareerRole, UserProfile } from "../types";
import { Alert } from "../components/ui/Alert";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card, CardBody, CardHeader } from "../components/ui/Card";
import { LoadingSkeleton } from "../components/ui/LoadingSkeleton";
import { ProgressBar } from "../components/ui/ProgressBar";

export const ProfilePage: React.FC = () => {
  const { logout, refreshUser } = useAuth();
  const navigate = useNavigate();

  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [roles, setRoles] = useState<CareerRole[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const [fullName, setFullName] = useState("");
  const [headline, setHeadline] = useState("");
  const [educationLevel, setEducationLevel] = useState("");
  const [institution, setInstitution] = useState("");
  const [graduationYear, setGraduationYear] = useState<string>("");
  const [yearsOfExp, setYearsOfExp] = useState<string>("0");
  const [currentRole, setCurrentRole] = useState("");
  const [targetRole, setTargetRole] = useState("");
  const [location, setLocation] = useState("");
  const [careerGoals, setCareerGoals] = useState("");
  const [interests, setInterests] = useState<string[]>([]);
  const [interestInput, setInterestInput] = useState("");
  const [skills, setSkills] = useState<string[]>([]);
  const [skillInput, setSkillInput] = useState("");

  useEffect(() => {
    document.title = "Profile & Privacy — CareerIQ";
    const load = async () => {
      try {
        const [p, r] = await Promise.all([api.getProfile(), api.listCareerRoles()]);
        setProfile(p);
        setRoles(r);
        setFullName(p.full_name);
        setHeadline(p.headline);
        setEducationLevel(p.education_level);
        setInstitution(p.institution);
        setGraduationYear(p.graduation_year ? String(p.graduation_year) : "");
        setYearsOfExp(String(p.years_of_experience));
        setCurrentRole(p.current_role);
        setTargetRole(p.target_role);
        setLocation(p.location);
        setCareerGoals(p.career_goals);
        setInterests(p.interests || []);
        setSkills(p.self_reported_skills || []);
      } catch (err) {
        setError(err instanceof ApiError ? err.message : "Failed to load profile.");
      } finally {
        setLoading(false);
      }
    };
    void load();
  }, []);

  const addInterest = () => {
    const val = interestInput.trim();
    if (val && !interests.some((i) => i.toLowerCase() === val.toLowerCase())) {
      setInterests([...interests, val]);
    }
    setInterestInput("");
  };

  const addSkill = () => {
    const val = skillInput.trim();
    if (val && !skills.some((s) => s.toLowerCase() === val.toLowerCase())) {
      setSkills([...skills, val]);
    }
    setSkillInput("");
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);

    if (fullName.trim().length < 2) {
      setError("Full name must be at least 2 characters.");
      return;
    }

    setSaving(true);
    try {
      const updated = await api.updateProfile({
        full_name: fullName.trim(),
        headline: headline.trim(),
        education_level: educationLevel.trim(),
        institution: institution.trim(),
        graduation_year: graduationYear ? Number(graduationYear) : null,
        years_of_experience: Number(yearsOfExp) || 0,
        current_role: currentRole.trim(),
        target_role: targetRole.trim(),
        location: location.trim(),
        career_goals: careerGoals.trim(),
        interests,
        self_reported_skills: skills,
      });
      setProfile(updated);
      setSkills(updated.self_reported_skills);
      await refreshUser();
      setSuccess("Profile saved and career readiness progress updated.");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not save profile.");
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteAccount = async () => {
    setDeleting(true);
    setError(null);
    try {
      await api.deleteAccount();
      await logout();
      navigate("/");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not delete account.");
      setConfirmDelete(false);
    } finally {
      setDeleting(false);
    }
  };

  if (loading) {
    return <LoadingSkeleton lines={8} />;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-navy-900">Profile & Career Goals</h1>
          <p className="mt-1 text-sm text-slate-500">
            Keep your education, skills, and target role up to date for accurate gap analysis.
          </p>
        </div>
        {profile && (
          <div className="w-56">
            <ProgressBar value={profile.completion_pct} label="Profile Completeness" tone="blue" />
          </div>
        )}
      </div>

      {error && <Alert variant="error">{error}</Alert>}
      {success && <Alert variant="success">{success}</Alert>}

      <form onSubmit={handleSave} className="space-y-6">
        <Card>
          <CardHeader title="Personal & Education Details" />
          <CardBody className="grid gap-5 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-semibold text-slate-700">Full Name</label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
                required
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700">Location</label>
              <input
                type="text"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                placeholder="e.g. Chicago, IL or Remote"
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
              />
            </div>
            <div className="sm:col-span-2">
              <label className="block text-xs font-semibold text-slate-700">Professional Headline</label>
              <input
                type="text"
                value={headline}
                onChange={(e) => setHeadline(e.target.value)}
                placeholder="e.g. CS Graduate focused on Data Analytics & SQL"
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700">Education Level / Degree</label>
              <input
                type="text"
                value={educationLevel}
                onChange={(e) => setEducationLevel(e.target.value)}
                placeholder="e.g. B.S. in Computer Science"
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700">Institution</label>
              <input
                type="text"
                value={institution}
                onChange={(e) => setInstitution(e.target.value)}
                placeholder="University or Bootcamp"
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700">Graduation Year</label>
              <input
                type="number"
                min={1960}
                max={2035}
                value={graduationYear}
                onChange={(e) => setGraduationYear(e.target.value)}
                placeholder="2026"
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700">Years of Experience</label>
              <input
                type="number"
                step="0.5"
                min={0}
                max={60}
                value={yearsOfExp}
                onChange={(e) => setYearsOfExp(e.target.value)}
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
              />
            </div>
          </CardBody>
        </Card>

        <Card>
          <CardHeader title="Career Direction, Skills & Interests" />
          <CardBody className="space-y-5">
            <div className="grid gap-5 sm:grid-cols-2">
              <div>
                <label className="block text-xs font-semibold text-slate-700">Current Role / Status</label>
                <input
                  type="text"
                  value={currentRole}
                  onChange={(e) => setCurrentRole(e.target.value)}
                  placeholder="e.g. Student, Intern, Operations Analyst"
                  className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700">Target Role</label>
                <select
                  value={targetRole}
                  onChange={(e) => setTargetRole(e.target.value)}
                  className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-sm"
                >
                  <option value="">Select a target role...</option>
                  {roles.map((r) => (
                    <option key={r.slug} value={r.title}>
                      {r.title}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700">
                Self-Reported Skills (auto-normalized via taxonomy on save)
              </label>
              <div className="mt-1.5 flex gap-2">
                <input
                  type="text"
                  value={skillInput}
                  onChange={(e) => setSkillInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault();
                      addSkill();
                    }
                  }}
                  placeholder="Add a skill (e.g. Python, SQL, ML, Power BI)"
                  className="flex-1 rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
                />
                <Button type="button" variant="outline" onClick={addSkill}>
                  <Plus className="h-4 w-4" /> Add
                </Button>
              </div>
              <div className="mt-2.5 flex flex-wrap gap-2">
                {skills.map((s) => (
                  <Badge key={s} tone="blue">
                    {s}
                    <button
                      type="button"
                      onClick={() => setSkills(skills.filter((item) => item !== s))}
                      aria-label={`Remove ${s}`}
                      className="ml-1 hover:text-blue-900"
                    >
                      <X className="h-3 w-3" />
                    </button>
                  </Badge>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700">Career Interests</label>
              <div className="mt-1.5 flex gap-2">
                <input
                  type="text"
                  value={interestInput}
                  onChange={(e) => setInterestInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault();
                      addInterest();
                    }
                  }}
                  placeholder="e.g. Product Analytics, Healthcare AI, FinTech"
                  className="flex-1 rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
                />
                <Button type="button" variant="outline" onClick={addInterest}>
                  <Plus className="h-4 w-4" /> Add
                </Button>
              </div>
              <div className="mt-2.5 flex flex-wrap gap-2">
                {interests.map((item) => (
                  <Badge key={item} tone="indigo">
                    {item}
                    <button
                      type="button"
                      onClick={() => setInterests(interests.filter((i) => i !== item))}
                      aria-label={`Remove ${item}`}
                      className="ml-1 hover:text-indigo-900"
                    >
                      <X className="h-3 w-3" />
                    </button>
                  </Badge>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700">Career Goals</label>
              <textarea
                rows={3}
                value={careerGoals}
                onChange={(e) => setCareerGoals(e.target.value)}
                placeholder="Describe what you want to achieve in the next 6-12 months..."
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
              />
            </div>

            <div className="flex justify-end">
              <Button type="submit" loading={saving}>
                Save Profile Changes
              </Button>
            </div>
          </CardBody>
        </Card>
      </form>

      {/* Privacy & Data Deletion */}
      <Card className="border-rose-200">
        <CardHeader
          title="Privacy & Data Deletion Controls"
          subtitle="Your resumes and analyses are private to your account and never exposed publicly."
        />
        <CardBody className="flex flex-wrap items-center justify-between gap-4">
          <div className="max-w-xl text-sm text-slate-600">
            You can delete individual resumes from the Resume Analyzer or permanently delete your entire
            account, uploaded files, job matches, roadmaps, and assessment history here.
          </div>
          {!confirmDelete ? (
            <Button
              variant="outline"
              onClick={() => setConfirmDelete(true)}
              disabled={profile?.is_demo}
            >
              <Trash2 className="h-4 w-4 text-rose-600" />
              {profile?.is_demo ? "Demo Account Protected" : "Delete My Account"}
            </Button>
          ) : (
            <div className="flex items-center gap-2">
              <Button variant="ghost" size="sm" onClick={() => setConfirmDelete(false)}>
                Cancel
              </Button>
              <Button variant="danger" size="sm" loading={deleting} onClick={handleDeleteAccount}>
                Confirm Permanent Deletion
              </Button>
            </div>
          )}
        </CardBody>
      </Card>
    </div>
  );
};
