import React, { createContext, useContext, useState } from "react";
import type { GuestResumeAnalysis } from "../types";

const STORAGE_KEY = "careeriq_guest_workspace_v1";

interface GuestWorkspaceState {
  guestResume: GuestResumeAnalysis | null;
  guestSkills: string[];
  setGuestResume: (analysis: GuestResumeAnalysis | null) => void;
  setGuestSkills: (skills: string[]) => void;
}

const GuestWorkspaceContext = createContext<GuestWorkspaceState | undefined>(undefined);

function loadInitial(): { guestResume: GuestResumeAnalysis | null; guestSkills: string[] } {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      return {
        guestResume: parsed.guestResume || null,
        guestSkills: Array.isArray(parsed.guestSkills) ? parsed.guestSkills : [],
      };
    }
  } catch {
    // ignore corrupted sessionStorage
  }
  return { guestResume: null, guestSkills: [] };
}

export const GuestWorkspaceProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const initial = loadInitial();
  const [guestResume, setGuestResumeState] = useState<GuestResumeAnalysis | null>(initial.guestResume);
  const [guestSkills, setGuestSkillsState] = useState<string[]>(initial.guestSkills);

  const persist = (resume: GuestResumeAnalysis | null, skills: string[]) => {
    try {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify({ guestResume: resume, guestSkills: skills }));
    } catch {
      // ignore quota errors
    }
  };

  const setGuestResume = (analysis: GuestResumeAnalysis | null) => {
    setGuestResumeState(analysis);
    const derivedSkills = analysis
      ? analysis.extracted_skills.map((s) => s.skill_name)
      : guestSkills;
    if (analysis) {
      setGuestSkillsState(derivedSkills);
      persist(analysis, derivedSkills);
    } else {
      persist(null, guestSkills);
    }
  };

  const setGuestSkills = (skills: string[]) => {
    setGuestSkillsState(skills);
    persist(guestResume, skills);
  };

  return (
    <GuestWorkspaceContext.Provider value={{ guestResume, guestSkills, setGuestResume, setGuestSkills }}>
      {children}
    </GuestWorkspaceContext.Provider>
  );
};

export function useGuestWorkspace(): GuestWorkspaceState {
  const ctx = useContext(GuestWorkspaceContext);
  if (!ctx) {
    throw new Error("useGuestWorkspace must be used inside GuestWorkspaceProvider");
  }
  return ctx;
}
