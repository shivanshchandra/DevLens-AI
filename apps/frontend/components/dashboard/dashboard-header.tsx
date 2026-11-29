"use client"

import Link from "next/link"
import { ArrowRightLeft, Copy, History, Plus } from "lucide-react"

import { Button } from "@/components/ui/button"
import { StatusPill } from "@/components/dashboard/status-pill"

type DashboardHeaderProps = {
  title: string
  description: string
  scanId: string
  isPublic?: boolean
  onShare?: () => void
}

export function DashboardHeader({
  title,
  description,
  scanId,
  isPublic,
  onShare,
}: DashboardHeaderProps) {
  return (
    <div className="rounded-[26px] border border-indigo-400/20 bg-[radial-gradient(circle_at_top_left,rgba(99,102,241,0.22),transparent_42%),radial-gradient(circle_at_top_right,rgba(6,182,212,0.18),transparent_38%),linear-gradient(180deg,rgba(22,32,58,0.85),rgba(13,20,38,0.85))] p-5 md:p-6">
      <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
        <div className="space-y-2.5">
          <div className="flex flex-wrap items-center gap-2">
            <StatusPill
              label={isPublic ? "Public report" : "Scan complete"}
              tone="info"
            />
            <StatusPill label={`ID ${scanId.slice(0, 8)}`} tone="neutral" />
          </div>

          <div>
            <h1 className="text-gradient-premium text-2xl font-semibold tracking-tight md:text-3xl">
              {title}
            </h1>
            <p className="mt-1 max-w-2xl text-sm leading-6 text-slate-300">
              {description}
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          {!isPublic ? (
            <>
              <Button
                asChild
                className="bg-gradient-to-r from-indigo-500 via-cyan-500 to-emerald-500 text-slate-950 font-semibold hover:opacity-95 border-0 shadow-[0_8px_24px_rgba(56,189,248,0.25)]"
              >
                <Link href="/analyze">
                  <Plus className="h-4 w-4" />
                  New scan
                </Link>
              </Button>

              <Button
                variant="outline"
                asChild
                className="border-indigo-400/25 bg-indigo-500/10 text-indigo-100 hover:bg-indigo-500/20"
              >
                <Link href="/compare">
                  <ArrowRightLeft className="h-4 w-4" />
                  Compare
                </Link>
              </Button>

              <Button
                variant="outline"
                asChild
                className="border-slate-700/80 bg-slate-800/60 text-slate-200 hover:bg-slate-700/70"
              >
                <Link href="/history">
                  <History className="h-4 w-4" />
                  History
                </Link>
              </Button>
            </>
          ) : null}

          {!isPublic && onShare ? (
            <Button
              variant="outline"
              onClick={onShare}
              className="border-cyan-400/25 bg-cyan-500/10 text-cyan-100 hover:bg-cyan-500/20"
            >
              <Copy className="h-4 w-4" />
              Share
            </Button>
          ) : null}
        </div>
      </div>
    </div>
  )
}
