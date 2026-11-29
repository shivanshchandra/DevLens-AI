import { Card, CardContent } from "@/components/ui/card"
import { StatusPill } from "@/components/dashboard/status-pill"

type SummaryItem = {
  label: string
  value: string | number
  tone?: "neutral" | "success" | "warning" | "danger" | "info"
}

const ACCENT_STYLES = [
  "border-t-emerald-400/70 from-emerald-500/12 to-slate-900/40",
  "border-t-cyan-400/70 from-cyan-500/12 to-slate-900/40",
  "border-t-amber-400/70 from-amber-500/12 to-slate-900/40",
  "border-t-rose-400/70 from-rose-500/12 to-slate-900/40",
  "border-t-indigo-400/70 from-indigo-500/12 to-slate-900/40",
  "border-t-violet-400/70 from-violet-500/12 to-slate-900/40",
]

export function ScanSummaryBar({
  items,
}: {
  items: SummaryItem[]
}) {
  return (
    <Card className="rounded-[24px] border-slate-700/60 bg-slate-900/50">
      <CardContent className="grid gap-3 p-4 sm:grid-cols-2 xl:grid-cols-6">
        {items.map((item, idx) => (
          <div
            key={item.label}
            className={`space-y-2 rounded-[18px] border border-slate-700/60 border-t-2 bg-gradient-to-b p-3.5 ${
              ACCENT_STYLES[idx % ACCENT_STYLES.length]
            }`}
          >
            <div className="text-[11px] font-medium uppercase tracking-[0.14em] text-slate-400">
              {item.label}
            </div>
            <div className="flex items-center justify-between gap-2">
              <div className="text-lg font-semibold text-white">{item.value}</div>
              <StatusPill label={String(item.value)} tone={item.tone ?? "neutral"} />
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
