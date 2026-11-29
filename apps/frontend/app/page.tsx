import Link from "next/link"
import { AppShell } from "@/components/layout/app-shell"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import {
  ArrowRight,
  MessageSquareText,
  ShieldCheck,
  Sparkles,
  Wand2,
} from "lucide-react"

const features = [
  {
    title: "Code Health Score",
    description:
      "See overall repository health (0–100) across Code Quality, Security, and Maintainability.",
    icon: ShieldCheck,
    accent: "border-emerald-400/25 from-emerald-500/15 via-slate-900/60 to-slate-950/60",
    iconBox: "border-emerald-400/30 bg-emerald-500/15 text-emerald-300",
  },
  {
    title: "Interactive Codebase Q&A",
    description:
      "Ask questions about what the project does, which files have issues, and exact steps to fix them.",
    icon: MessageSquareText,
    accent: "border-cyan-400/25 from-cyan-500/15 via-slate-900/60 to-slate-950/60",
    iconBox: "border-cyan-400/30 bg-cyan-500/15 text-cyan-300",
  },
  {
    title: "Automated Code Fixes",
    description:
      "Inspect exact line numbers for every bug or security risk and generate Before & After code patches.",
    icon: Wand2,
    accent: "border-violet-400/25 from-violet-500/15 via-slate-900/60 to-slate-950/60",
    iconBox: "border-violet-400/30 bg-violet-500/15 text-violet-300",
  },
]

export default function HomePage() {
  return (
    <AppShell>
      <div className="mx-auto max-w-6xl space-y-8">
        <section className="relative overflow-hidden rounded-[28px] border border-indigo-400/25 bg-premium-grid bg-[radial-gradient(circle_at_top_left,rgba(99,102,241,0.22),transparent_42%),radial-gradient(circle_at_bottom_right,rgba(16,185,129,0.18),transparent_42%),linear-gradient(180deg,rgba(17,24,48,0.9),rgba(11,16,33,0.9))] px-6 py-10 shadow-[0_30px_80px_rgba(2,6,23,0.5)] md:px-10 md:py-12">
          <div className="relative max-w-3xl">
            <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-cyan-400/30 bg-cyan-500/10 px-3 py-1.5 text-xs font-medium text-cyan-200">
              <Sparkles className="h-3.5 w-3.5 text-cyan-300" />
              AI Code Intelligence & Security Audit
            </div>

            <h1 className="text-gradient-premium text-4xl font-semibold tracking-tight sm:text-5xl md:text-6xl">
              Understand &amp; fix your codebase faster.
            </h1>

            <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-300 sm:text-base">
              Paste a GitHub link or upload a ZIP folder. DevLens automatically checks for bugs,
              leaked keys, vulnerable packages, and complex code — then gives clear fixes and
              answers your questions.
            </p>

            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Button
                size="xl"
                asChild
                className="bg-gradient-to-r from-indigo-500 via-cyan-500 to-emerald-500 text-slate-950 font-semibold border-0 shadow-[0_12px_32px_rgba(56,189,248,0.28)] hover:opacity-95"
              >
                <Link href="/analyze">
                  Scan a GitHub Repo
                  <ArrowRight className="h-4 w-4" />
                </Link>
              </Button>

              <Button
                variant="outline"
                size="xl"
                asChild
                className="border-emerald-400/30 bg-emerald-500/10 text-emerald-100 hover:bg-emerald-500/20"
              >
                <Link href="/dashboard/8ccd5f79-a0cf-4fcc-91a2-4b91b7cf5a85">
                  <Sparkles className="h-4 w-4 text-emerald-300 mr-2" />
                  View Sample Report
                </Link>
              </Button>

              <Button variant="ghost" size="xl" asChild className="text-slate-300 hover:bg-white/10 hover:text-white">
                <Link href="/history">Past Scans</Link>
              </Button>
            </div>

            <div className="mt-8 flex flex-wrap items-center gap-2.5 text-xs">
              <span className="font-semibold text-slate-300">Works with:</span>
              <div className="rounded-full border border-indigo-400/25 bg-indigo-500/10 px-3 py-1.5 text-indigo-200">
                GitHub Repos, Pull Requests &amp; ZIPs
              </div>
              <div className="rounded-full border border-cyan-400/25 bg-cyan-500/10 px-3 py-1.5 text-cyan-200">
                Python, JS, TypeScript &amp; more
              </div>
              <div className="rounded-full border border-emerald-400/25 bg-emerald-500/10 px-3 py-1.5 text-emerald-200">
                Smart Fix Patches &amp; Q&amp;A
              </div>
            </div>
          </div>
        </section>

        <section className="grid gap-4 md:grid-cols-3">
          {features.map((feature) => {
            const Icon = feature.icon

            return (
              <Card
                key={feature.title}
                className={`group rounded-[24px] border bg-gradient-to-br transition-all duration-300 hover:-translate-y-1 hover:shadow-[0_20px_50px_rgba(2,6,23,0.45)] ${feature.accent}`}
              >
                <CardHeader className="space-y-4">
                  <div className={`flex h-12 w-12 items-center justify-center rounded-2xl border ${feature.iconBox}`}>
                    <Icon className="h-5 w-5" />
                  </div>
                  <CardTitle className="text-lg text-white">{feature.title}</CardTitle>
                </CardHeader>

                <CardContent className="text-sm leading-6 text-slate-300">
                  {feature.description}
                </CardContent>
              </Card>
            )
          })}
        </section>

        <section className="grid gap-4 lg:grid-cols-3">
          <div className="rounded-[24px] border border-slate-700/60 bg-slate-900/55 p-6 lg:col-span-2">
            <div className="mb-3 text-sm font-medium text-white">How it works</div>
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
              {[
                { title: "1. Add your code", desc: "Paste a GitHub link or upload a ZIP.", tone: "border-indigo-400/25 bg-indigo-500/10" },
                { title: "2. Automatic scan", desc: "Checks bugs, secrets, & structure.", tone: "border-cyan-400/25 bg-cyan-500/10" },
                { title: "3. Read clear report", desc: "Inspect scores tab by tab.", tone: "border-emerald-400/25 bg-emerald-500/10" },
                { title: "4. Ask AI & fix", desc: "Get step-by-step code patches.", tone: "border-violet-400/25 bg-violet-500/10" },
              ].map((step) => (
                <div
                  key={step.title}
                  className={`rounded-2xl border p-4 ${step.tone}`}
                >
                  <div className="text-sm font-medium text-white">{step.title}</div>
                  <div className="mt-1 text-xs leading-5 text-slate-300">{step.desc}</div>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-[24px] border border-cyan-400/25 bg-gradient-to-br from-indigo-500/15 via-cyan-500/10 to-slate-900/70 p-6">
            <div className="mb-2 text-sm font-medium text-white">Ready to try?</div>
            <p className="mb-5 text-sm leading-6 text-slate-300">
              Scan any public GitHub project in under a minute, or compare two scans side-by-side
              to track improvements.
            </p>
            <Button
              className="w-full bg-gradient-to-r from-indigo-500 to-cyan-500 text-slate-950 font-semibold border-0 hover:opacity-95"
              asChild
            >
              <Link href="/analyze">Start a New Scan</Link>
            </Button>
          </div>
        </section>
      </div>
    </AppShell>
  )
}
