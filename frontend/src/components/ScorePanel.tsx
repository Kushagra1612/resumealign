import { CheckCircle2, CircleAlert, TrendingUp } from "lucide-react";

function ScoreBar({ label, value }: { label: string; value: number }) {
  return (
    <div>
      <div className="flex items-baseline justify-between">
        <span className="text-sm text-slate-600">{label}</span>
        <span className="text-lg font-bold text-slate-900">{value.toFixed(1)}%</span>
      </div>
      <div className="mt-1 h-2 overflow-hidden rounded-full bg-slate-200" role="progressbar" aria-valuenow={value} aria-valuemin={0} aria-valuemax={100} aria-label={label}>
        <div className="h-full rounded-full bg-indigo-600" style={{ width: `${Math.min(100, value)}%` }} />
      </div>
    </div>
  );
}

export default function ScorePanel({ original, customized, matching, missing, coverage }: {
  original: number; customized: number; matching: string[]; missing: string[]; coverage: number;
}) {
  const delta = customized - original;
  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-lg border border-slate-200 bg-white p-4"><ScoreBar label="Original resume" value={original} /></div>
        <div className="rounded-lg border border-indigo-200 bg-indigo-50 p-4"><ScoreBar label="Customized resume" value={customized} /></div>
        <div className="rounded-lg border border-slate-200 bg-white p-4">
          <p className="flex items-center gap-1.5 text-sm text-slate-600"><TrendingUp className="h-4 w-4 text-indigo-600" /> Change</p>
          <p className="mt-1 text-lg font-bold text-slate-900">{delta >= 0 ? "+" : ""}{delta.toFixed(1)} pts</p>
          <p className="text-xs text-slate-500">Skill coverage: {coverage.toFixed(1)}%</p>
        </div>
      </div>
      <p className="text-xs text-slate-500">
        Keyword-overlap heuristic: share of job-description keywords present in the resume.
        This is not a real employer ATS score.
      </p>
      <div className="grid gap-4 md:grid-cols-2">
        <div className="rounded-lg border border-slate-200 bg-white p-4">
          <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-900"><CheckCircle2 className="h-4 w-4 text-emerald-600" /> Matching keywords ({matching.length})</h3>
          <div className="mt-3 flex flex-wrap gap-1.5">
            {matching.length === 0 && <p className="text-sm text-slate-500">No matching keywords found.</p>}
            {matching.map((k) => <span key={k} className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-800 ring-1 ring-emerald-200">{k}</span>)}
          </div>
        </div>
        <div className="rounded-lg border border-slate-200 bg-white p-4">
          <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-900"><CircleAlert className="h-4 w-4 text-amber-600" /> Missing keywords ({missing.length})</h3>
          <p className="mt-1 text-xs text-slate-500">Shown as recommendations — these are not added to your resume.</p>
          <div className="mt-3 flex flex-wrap gap-1.5">
            {missing.length === 0 && <p className="text-sm text-slate-500">No missing keywords. Good coverage.</p>}
            {missing.map((k) => <span key={k} className="rounded-full bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-800 ring-1 ring-amber-200">{k}</span>)}
          </div>
        </div>
      </div>
    </div>
  );
}
