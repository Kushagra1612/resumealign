"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import {
  AlertTriangle, CheckCircle2, Download, FileText, FileUp, Loader2,
  RefreshCw, Sparkles, Trash2, Upload, X,
} from "lucide-react";
import { checkHealth, customizeResume, downloadExport, parseResume } from "@/lib/api";
import type { CustomizeResponse, ParseResponse, SectionKey } from "@/lib/types";
import ResumePreview from "@/components/ResumePreview";
import ScorePanel from "@/components/ScorePanel";
import ComparisonView from "@/components/ComparisonView";
import CoverLetterPanel from "@/components/CoverLetterPanel";

const MAX_FILE_MB = 5;
const MIN_JD_CHARS = 100;
const MAX_JD_CHARS = 15000;
const SECTION_LABELS: { key: SectionKey; label: string }[] = [
  { key: "summary", label: "Summary" },
  { key: "skills", label: "Skills" },
  { key: "experience", label: "Experience" },
  { key: "projects", label: "Projects" },
];
const SAMPLE_JD = `We are hiring a Full Stack Developer at ThePrepLab (Innovista Labs) to build AI-powered learning tools. You will build REST APIs with Python and FastAPI, build responsive interfaces with React, Next.js and TypeScript, work with PostgreSQL, write tests with pytest, and deploy with Docker and AWS. Strong communication, code review and ownership of features end to end are required.`;

type Status = "idle" | "parsing" | "customizing" | "done" | "error";
type Tab = "preview" | "score" | "compare" | "cover";

function resumeToPlainText(r: CustomizeResponse["customized_resume"]): string {
  const lines: string[] = [];
  if (r.contact.name) lines.push(r.contact.name);
  if (r.summary) lines.push(`\nSUMMARY\n${r.summary}`);
  if (r.skills.length) lines.push(`\nSKILLS\n${r.skills.join(", ")}`);
  for (const e of r.experience) lines.push(`\n${[e.title, e.company, e.dates].filter(Boolean).join(" — ")}\n${e.bullets.map((b) => `• ${b}`).join("\n")}`);
  for (const p of r.projects) lines.push(`\n${p.name}\n${p.description}\n${p.bullets.map((b) => `• ${b}`).join("\n")}`);
  return lines.join("\n");
}

export default function Home() {
  const [jd, setJd] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [parsed, setParsed] = useState<ParseResponse | null>(null);
  const [sections, setSections] = useState<SectionKey[]>(["summary", "skills", "experience", "projects"]);
  const [status, setStatus] = useState<Status>("idle");
  const [error, setError] = useState("");
  const [result, setResult] = useState<CustomizeResponse | null>(null);
  const [tab, setTab] = useState<Tab>("preview");
  const [dragOver, setDragOver] = useState(false);
  const [backendOk, setBackendOk] = useState<boolean | null>(null);
  const [downloading, setDownloading] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => { checkHealth().then(setBackendOk); }, []);

  const jdValid = jd.trim().length >= MIN_JD_CHARS;
  const jdError = jd.length > 0 && !jdValid ? `Job description needs at least ${MIN_JD_CHARS} characters (${jd.trim().length} now).` : "";
  const canCustomize = jdValid && parsed !== null && status !== "customizing" && status !== "parsing";

  const handleFile = useCallback(async (f: File) => {
    setError(""); setResult(null);
    const ext = f.name.toLowerCase().endsWith(".pdf") ? ".pdf" : f.name.toLowerCase().endsWith(".docx") ? ".docx" : "";
    if (!ext) { setError("Only PDF and DOCX files are supported."); return; }
    if (f.size > MAX_FILE_MB * 1024 * 1024) { setError(`File is ${(f.size / 1024 / 1024).toFixed(1)} MB — the limit is ${MAX_FILE_MB} MB.`); return; }
    setFile(f); setStatus("parsing");
    try {
      setParsed(await parseResume(f));
      setStatus("idle");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not read this resume.");
      setFile(null); setParsed(null); setStatus("error");
    }
  }, []);

  async function customize() {
    if (!parsed || !jdValid) return;
    setStatus("customizing"); setError("");
    try {
      const res = await customizeResume({ resumeText: parsed.text, jobDescription: jd, sections });
      setResult(res); setStatus("done"); setTab("preview");
      document.getElementById("results")?.scrollIntoView({ behavior: "smooth" });
    } catch (e) {
      setError(e instanceof Error ? e.message : "Customization failed. Please try again.");
      setStatus("error");
    }
  }

  async function download(fmt: "pdf" | "docx" | "txt") {
    if (!result) return;
    setDownloading(fmt);
    try { await downloadExport(result.customized_resume, fmt); }
    catch (e) { setError(e instanceof Error ? e.message : "Download failed."); }
    finally { setDownloading(null); }
  }

  function resetAll() {
    setJd(""); setFile(null); setParsed(null); setResult(null); setError(""); setStatus("idle");
  }
  function toggleSection(key: SectionKey) {
    setSections((prev) => prev.includes(key) ? prev.filter((s) => s !== key) : [...prev, key]);
  }

  return (
    <div>
      <header className="sticky top-0 z-10 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
          <div className="flex items-center gap-2.5">
            <span className="flex h-8 w-8 items-center justify-center rounded-md bg-indigo-600 text-white"><Sparkles className="h-4 w-4" /></span>
            <div>
              <p className="text-base font-bold leading-tight text-slate-900">ResumeAlign</p>
              <p className="text-xs leading-tight text-slate-500">AI Resume Customizer</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <span className={`hidden items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium sm:inline-flex ${backendOk ? "bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200" : backendOk === false ? "bg-red-50 text-red-700 ring-1 ring-red-200" : "bg-slate-100 text-slate-600"}`}>
              <span className={`h-1.5 w-1.5 rounded-full ${backendOk ? "bg-emerald-500" : backendOk === false ? "bg-red-500" : "bg-slate-400"}`} />
              {backendOk ? "API connected" : backendOk === false ? "API not reachable — start the backend on port 8000" : "Checking API…"}
            </span>
            <button onClick={resetAll} className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-50"><RefreshCw className="h-3.5 w-3.5" /> Reset</button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
        <div className="mb-5">
          <h1 className="text-xl font-bold text-slate-900 sm:text-2xl">Tailor your resume to the job</h1>
          <p className="mt-1 max-w-2xl text-sm text-slate-600">
            Paste the job description, upload your resume, and get a customized, ATS-friendly version.
            Your resume text is sent to Gemini for customization and is not stored. Missing skills are shown as recommendations, never added to your resume.
          </p>
        </div>

        {error && (
          <div role="alert" className="mb-5 flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" /><span>{error}</span>
            <button onClick={() => setError("")} aria-label="Dismiss error" className="ml-auto"><X className="h-4 w-4" /></button>
          </div>
        )}

        <div className="grid gap-5 lg:grid-cols-2">
          {/* Left: job description */}
          <section className="rounded-lg border border-slate-200 bg-white p-4 sm:p-5" aria-labelledby="jd-heading">
            <div className="flex items-center justify-between">
              <h2 id="jd-heading" className="text-sm font-semibold text-slate-900">1 · Job description</h2>
              <button onClick={() => setJd(SAMPLE_JD)} className="text-xs font-medium text-indigo-600 hover:underline">Use sample job description</button>
            </div>
            <label htmlFor="job-description" className="mt-3 block text-sm text-slate-600">Paste the full job posting here.</label>
            <textarea
              id="job-description" value={jd} maxLength={MAX_JD_CHARS}
              onChange={(e) => setJd(e.target.value)}
              placeholder="Paste the job description — responsibilities, required skills, qualifications…"
              rows={14}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm leading-relaxed placeholder:text-slate-400 focus:border-indigo-500"
            />
            <div className="mt-1.5 flex items-center justify-between text-xs">
              <span className={jdError ? "text-red-600" : "text-slate-500"}>{jdError || (jdValid ? "Ready — job description looks complete." : `Minimum ${MIN_JD_CHARS} characters.`)}</span>
              <span className="text-slate-500">{jd.length.toLocaleString()} / {MAX_JD_CHARS.toLocaleString()}</span>
            </div>
            {jd && <button onClick={() => setJd("")} className="mt-2 inline-flex items-center gap-1 text-xs text-slate-600 hover:text-slate-900"><Trash2 className="h-3.5 w-3.5" /> Clear job description</button>}
          </section>

          {/* Right: upload + settings */}
          <section className="space-y-5" aria-labelledby="resume-heading">
            <div className="rounded-lg border border-slate-200 bg-white p-4 sm:p-5">
              <h2 id="resume-heading" className="text-sm font-semibold text-slate-900">2 · Your resume</h2>
              <input ref={inputRef} type="file" accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document" className="hidden"
                onChange={(e) => { const f = e.target.files?.[0]; if (f) handleFile(f); e.target.value = ""; }} />
              {!file ? (
                <button
                  type="button"
                  onClick={() => inputRef.current?.click()}
                  onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
                  onDragLeave={() => setDragOver(false)}
                  onDrop={(e) => { e.preventDefault(); setDragOver(false); const f = e.dataTransfer.files?.[0]; if (f) handleFile(f); }}
                  className={`mt-3 flex w-full flex-col items-center justify-center rounded-lg border-2 border-dashed px-4 py-10 text-center transition ${dragOver ? "border-indigo-500 bg-indigo-50" : "border-slate-300 hover:border-slate-400"}`}
                >
                  <Upload className="h-6 w-6 text-indigo-600" />
                  <span className="mt-2 text-sm font-medium text-slate-900">Drop your resume here, or click to browse</span>
                  <span className="mt-1 text-xs text-slate-500">PDF or DOCX · max {MAX_FILE_MB} MB · text-based files only (scanned images can&apos;t be read)</span>
                </button>
              ) : (
                <div className="mt-3 rounded-lg border border-slate-200 bg-slate-50 p-3">
                  <div className="flex items-start gap-3">
                    <FileText className="mt-0.5 h-5 w-5 shrink-0 text-indigo-600" />
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-medium text-slate-900">{file.name}</p>
                      <p className="text-xs text-slate-500">{(file.size / 1024).toFixed(0)} KB{parsed ? ` · ${parsed.word_count} words extracted` : ""}</p>
                      {status === "parsing" && <p className="mt-1 flex items-center gap-1.5 text-xs text-slate-600"><Loader2 className="h-3.5 w-3.5 animate-spin" /> Reading your resume…</p>}
                      {parsed && <p className="mt-1 flex items-center gap-1.5 text-xs text-emerald-700"><CheckCircle2 className="h-3.5 w-3.5" /> Resume text extracted successfully.</p>}
                    </div>
                    <button onClick={() => { setFile(null); setParsed(null); setResult(null); }} aria-label="Remove resume" className="rounded p-1 hover:bg-slate-200"><X className="h-4 w-4 text-slate-600" /></button>
                  </div>
                  <button onClick={() => inputRef.current?.click()} className="mt-2 text-xs font-medium text-indigo-600 hover:underline">Replace file</button>
                </div>
              )}
            </div>

            <div className="rounded-lg border border-slate-200 bg-white p-4 sm:p-5">
              <h2 className="text-sm font-semibold text-slate-900">3 · What to customize</h2>
              <p className="mt-1 text-xs text-slate-500">Unselected sections stay exactly as they are in your original resume.</p>
              <fieldset className="mt-3 grid grid-cols-2 gap-2">
                <legend className="sr-only">Sections to customize</legend>
                {SECTION_LABELS.map(({ key, label }) => (
                  <label key={key} className="flex cursor-pointer items-center gap-2 rounded-md border border-slate-200 px-3 py-2 text-sm hover:border-indigo-300">
                    <input type="checkbox" checked={sections.includes(key)} onChange={() => toggleSection(key)} className="h-4 w-4 accent-indigo-600" />
                    {label}
                  </label>
                ))}
              </fieldset>
            </div>

            <button
              onClick={customize} disabled={!canCustomize}
              className="flex w-full items-center justify-center gap-2 rounded-md bg-indigo-600 px-4 py-3 text-sm font-semibold text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300"
            >
              {status === "customizing" ? <><Loader2 className="h-4 w-4 animate-spin" /> Customizing with Gemini…</> : <><Sparkles className="h-4 w-4" /> Customize resume</>}
            </button>
            {!canCustomize && status !== "customizing" && (
              <p className="text-center text-xs text-slate-500">
                {!jdValid ? "Add a job description (100+ characters) to continue." : !parsed ? "Upload your resume to continue." : ""}
              </p>
            )}
            {status === "customizing" && <p className="text-center text-xs text-slate-500">Gemini is rewriting your summary, skills and experience. This usually takes 10–30 seconds.</p>}
          </section>
        </div>

        {/* Results */}
        {result && parsed && (
          <div id="results" className="mt-8">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-lg font-bold text-slate-900">Your customized resume</h2>
              <div className="flex flex-wrap gap-2">
                {(["pdf", "docx", "txt"] as const).map((fmt) => (
                  <button key={fmt} onClick={() => download(fmt)} disabled={!!downloading} className="inline-flex items-center gap-1.5 rounded-md bg-slate-900 px-3 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50">
                    {downloading === fmt ? <Loader2 className="h-4 w-4 animate-spin" /> : <Download className="h-4 w-4" />} Download {fmt.toUpperCase()}
                  </button>
                ))}
              </div>
            </div>

            <div className="mt-4 flex gap-1 overflow-x-auto border-b border-slate-200" role="tablist" aria-label="Results">
              {([["preview", "Resume preview"], ["score", "Match score & keywords"], ["compare", "Before / after"], ["cover", "Cover letter"]] as [Tab, string][]).map(([key, label]) => (
                <button key={key} role="tab" aria-selected={tab === key} onClick={() => setTab(key)}
                  className={`whitespace-nowrap rounded-t-md px-4 py-2.5 text-sm font-medium ${tab === key ? "border-b-2 border-indigo-600 bg-white text-indigo-700" : "text-slate-600 hover:text-slate-900"}`}>
                  {label}
                </button>
              ))}
            </div>

            <div className="py-5">
              {tab === "preview" && <ResumePreview resume={result.customized_resume} />}
              {tab === "score" && (
                <ScorePanel original={result.original_score} customized={result.customized_score}
                  matching={result.matching_keywords} missing={result.missing_keywords} coverage={result.skill_coverage} />
              )}
              {tab === "compare" && (
                <ComparisonView originalText={parsed.text} customizedText={resumeToPlainText(result.customized_resume)} changes={result.changes} />
              )}
              {tab === "cover" && <CoverLetterPanel resumeText={parsed.text} jobDescription={jd} />}
            </div>
          </div>
        )}

        {!result && status === "idle" && (
          <div className="mt-8 rounded-lg border border-dashed border-slate-300 bg-white p-6 text-center">
            <FileUp className="mx-auto h-6 w-6 text-slate-400" />
            <p className="mt-2 text-sm font-medium text-slate-900">No customized resume yet</p>
            <p className="mx-auto mt-1 max-w-md text-sm text-slate-500">Add a job description and upload your resume, then choose Customize resume. Your result, score and downloads will appear here.</p>
          </div>
        )}

        <footer className="mt-10 border-t border-slate-200 pt-4 pb-6 text-xs text-slate-500">
          ResumeAlign · Built for ThePrepLab (Innovista Labs) hiring assignment. Resume content is sent to Google Gemini for customization and is not stored on the server. Scores are a keyword-overlap heuristic, not a real ATS score.
        </footer>
      </main>
    </div>
  );
}
