"use client";
import { useState } from "react";
import { Check, Copy, Download, Loader2, Mail } from "lucide-react";
import { generateCoverLetter } from "@/lib/api";

export default function CoverLetterPanel({ resumeText, jobDescription }: { resumeText: string; jobDescription: string }) {
  const [company, setCompany] = useState("");
  const [role, setRole] = useState("");
  const [letter, setLetter] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);

  async function generate() {
    setLoading(true); setError("");
    try {
      setLetter(await generateCoverLetter({ resumeText, jobDescription, companyName: company, roleTitle: role }));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not generate a cover letter.");
    } finally { setLoading(false); }
  }
  async function copy() {
    await navigator.clipboard.writeText(letter);
    setCopied(true); setTimeout(() => setCopied(false), 2000);
  }
  function download() {
    const blob = new Blob([letter], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a"); a.href = url; a.download = "ResumeAlign_Cover_Letter.txt";
    a.click(); URL.revokeObjectURL(url);
  }

  return (
    <div className="rounded-lg border border-slate-200 bg-white p-4 sm:p-5">
      <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-900"><Mail className="h-4 w-4 text-indigo-600" /> Cover letter (optional)</h3>
      <p className="mt-1 text-sm text-slate-600">Generated from your resume facts and the job description only. Nothing is invented.</p>
      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        <label className="block text-sm"><span className="text-slate-700">Company (optional)</span>
          <input value={company} onChange={(e) => setCompany(e.target.value)} placeholder="ThePrepLab" className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2" />
        </label>
        <label className="block text-sm"><span className="text-slate-700">Role (optional)</span>
          <input value={role} onChange={(e) => setRole(e.target.value)} placeholder="Full Stack Developer" className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2" />
        </label>
      </div>
      <button onClick={generate} disabled={loading} className="mt-4 inline-flex items-center gap-2 rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50">
        {loading && <Loader2 className="h-4 w-4 animate-spin" />} Generate cover letter
      </button>
      {error && <p role="alert" className="mt-3 rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
      {letter && (
        <div className="mt-4">
          <div className="flex gap-2">
            <button onClick={copy} className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-50">{copied ? <Check className="h-4 w-4" /> : <Copy className="h-4 w-4" />}{copied ? "Copied" : "Copy"}</button>
            <button onClick={download} className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-50"><Download className="h-4 w-4" /> Download .txt</button>
          </div>
          <pre className="mt-3 whitespace-pre-wrap rounded-md bg-slate-50 p-4 text-sm leading-relaxed text-slate-800 ring-1 ring-slate-200">{letter}</pre>
        </div>
      )}
    </div>
  );
}
