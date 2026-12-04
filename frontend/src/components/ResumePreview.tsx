import type { CustomizedResume } from "@/lib/types";

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="mt-5">
      <h3 className="border-b border-slate-200 pb-1 text-xs font-semibold uppercase tracking-wider text-slate-500">{title}</h3>
      <div className="mt-2 text-sm leading-relaxed text-slate-800">{children}</div>
    </section>
  );
}

export default function ResumePreview({ resume }: { resume: CustomizedResume }) {
  const c = resume.contact;
  const contact = [c.email, c.phone, c.location, c.linkedin, c.website].filter(Boolean).join("  ·  ");
  return (
    <article className="mx-auto max-w-3xl bg-white px-6 py-8 shadow-sm ring-1 ring-slate-200 sm:px-10" aria-label="Customized resume preview">
      <header className="text-center">
        <h2 className="text-2xl font-bold text-slate-900">{c.name || "Your Name"}</h2>
        {contact && <p className="mt-1 text-xs text-slate-600">{contact}</p>}
      </header>
      {resume.summary && <Section title="Professional Summary"><p>{resume.summary}</p></Section>}
      {resume.skills.length > 0 && (
        <Section title="Technical Skills"><p>{resume.skills.join(", ")}</p></Section>
      )}
      {resume.experience.length > 0 && (
        <Section title="Experience">
          {resume.experience.map((e, i) => (
            <div key={i} className="mb-3">
              <p className="font-semibold text-slate-900">
                {e.title}{e.company ? ` — ${e.company}` : ""}{e.dates ? ` · ${e.dates}` : ""}
              </p>
              <ul className="mt-1 list-disc space-y-1 pl-5">
                {e.bullets.map((b, j) => <li key={j}>{b}</li>)}
              </ul>
            </div>
          ))}
        </Section>
      )}
      {resume.projects.length > 0 && (
        <Section title="Projects">
          {resume.projects.map((p, i) => (
            <div key={i} className="mb-3">
              <p className="font-semibold text-slate-900">{p.name}</p>
              {p.description && <p>{p.description}</p>}
              {p.technologies.length > 0 && <p className="text-xs text-slate-600">{p.technologies.join(", ")}</p>}
              <ul className="mt-1 list-disc space-y-1 pl-5">{p.bullets.map((b, j) => <li key={j}>{b}</li>)}</ul>
            </div>
          ))}
        </Section>
      )}
      {resume.education.length > 0 && (
        <Section title="Education">
          {resume.education.map((e, i) => (
            <p key={i} className="mb-1">{[e.degree, e.institution, e.dates].filter(Boolean).join(" — ")}{e.details ? ` — ${e.details}` : ""}</p>
          ))}
        </Section>
      )}
      {resume.certifications.length > 0 && (
        <Section title="Certifications"><p>{resume.certifications.join(", ")}</p></Section>
      )}
    </article>
  );
}
