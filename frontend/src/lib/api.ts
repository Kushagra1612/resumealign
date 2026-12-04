import type { CustomizeResponse, ParseResponse, SectionKey } from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function parseError(res: Response): Promise<never> {
  let message = `Request failed (${res.status})`;
  try {
    const body = await res.json();
    if (typeof body?.detail === "string") message = body.detail;
  } catch { /* keep default */ }
  throw new ApiError(res.status, message);
}

export async function parseResume(file: File): Promise<ParseResponse> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_URL}/api/resume/parse`, { method: "POST", body: form });
  if (!res.ok) await parseError(res);
  return res.json();
}

export async function customizeResume(input: {
  resumeText: string; jobDescription: string; sections: SectionKey[];
}): Promise<CustomizeResponse> {
  const res = await fetch(`${API_URL}/api/resume/customize`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      resume_text: input.resumeText,
      job_description: input.jobDescription,
      sections: input.sections,
    }),
  });
  if (!res.ok) await parseError(res);
  return res.json();
}

export async function generateCoverLetter(input: {
  resumeText: string; jobDescription: string; companyName?: string; roleTitle?: string;
}): Promise<string> {
  const res = await fetch(`${API_URL}/api/resume/cover-letter`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      resume_text: input.resumeText,
      job_description: input.jobDescription,
      company_name: input.companyName ?? "",
      role_title: input.roleTitle ?? "",
    }),
  });
  if (!res.ok) await parseError(res);
  const data = await res.json();
  return data.cover_letter as string;
}

export async function downloadExport(resume: CustomizeResponse["customized_resume"], format: "pdf" | "docx" | "txt"): Promise<void> {
  const res = await fetch(`${API_URL}/api/resume/export`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ resume, format, filename: "ResumeAlign_Resume" }),
  });
  if (!res.ok) await parseError(res);
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `ResumeAlign_Resume.${format}`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${API_URL}/health`);
    return res.ok;
  } catch {
    return false;
  }
}
