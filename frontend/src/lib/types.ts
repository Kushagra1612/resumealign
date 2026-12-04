export interface ContactInfo {
  name: string; email: string; phone: string; location: string; linkedin: string; website: string;
}
export interface ExperienceItem { title: string; company: string; location: string; dates: string; bullets: string[]; }
export interface ProjectItem { name: string; description: string; technologies: string[]; bullets: string[]; }
export interface EducationItem { degree: string; institution: string; dates: string; details: string; }
export interface CustomizedResume {
  contact: ContactInfo; summary: string; skills: string[];
  experience: ExperienceItem[]; projects: ProjectItem[];
  education: EducationItem[]; certifications: string[];
}
export interface ChangeItem { section: string; change_type: string; text: string; }
export interface CustomizeResponse {
  customized_resume: CustomizedResume;
  original_score: number; customized_score: number;
  matching_keywords: string[]; missing_keywords: string[]; skill_coverage: number;
  changes: ChangeItem[];
}
export interface ParseResponse { filename: string; text: string; char_count: number; word_count: number; sections: Record<string, string>; }
export type SectionKey = "summary" | "skills" | "experience" | "projects";
