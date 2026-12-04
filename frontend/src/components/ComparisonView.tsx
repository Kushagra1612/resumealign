import type { ChangeItem } from "@/lib/types";

export default function ComparisonView({ originalText, customizedText, changes }: {
  originalText: string; customizedText: string; changes: ChangeItem[];
}) {
  return (
    <div className="space-y-4">
      {changes.length > 0 && (
        <div className="rounded-lg border border-slate-200 bg-white p-4">
          <h3 className="text-sm font-semibold text-slate-900">What changed</h3>
          <ul className="mt-2 space-y-1.5">
            {changes.slice(0, 8).map((c, i) => (
              <li key={i} className="text-sm text-slate-700">
                <span className="mr-2 rounded bg-indigo-50 px-1.5 py-0.5 text-xs font-medium capitalize text-indigo-700">{c.section}</span>
                {c.text}
              </li>
            ))}
          </ul>
        </div>
      )}
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="rounded-lg border border-slate-200 bg-white">
          <h3 className="border-b border-slate-200 px-4 py-2.5 text-sm font-semibold text-slate-900">Original resume</h3>
          <pre className="max-h-[480px] overflow-auto whitespace-pre-wrap p-4 text-xs leading-relaxed text-slate-700">{originalText}</pre>
        </div>
        <div className="rounded-lg border border-indigo-200 bg-white">
          <h3 className="border-b border-indigo-100 bg-indigo-50 px-4 py-2.5 text-sm font-semibold text-indigo-900">Customized resume</h3>
          <pre className="max-h-[480px] overflow-auto whitespace-pre-wrap p-4 text-xs leading-relaxed text-slate-700">{customizedText}</pre>
        </div>
      </div>
      <p className="text-xs text-slate-500">On mobile the two versions stack vertically. Scroll each panel independently.</p>
    </div>
  );
}
