"use client"

import { useEffect, useState } from "react"

import { Card } from "@/components/ui/card"
import { ReportView } from "@/components/report/report-view"
import { PageErrorState } from "@/components/ui/page-error-state"
import { PageLoadingState } from "@/components/ui/page-loading-state"
import { getScanResults } from "@/lib/api/client"

export function DashboardClient({ scanId }: { scanId: string }) {
  const [results, setResults] = useState<any | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)

  async function loadResults() {
    try {
      setLoading(true)
      setError(null)

      const res = await getScanResults(scanId)
      setResults(res.result_json)
    } catch (e: any) {
      setError(e?.message ?? "Results not available yet.")
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let mounted = true

    async function load() {
      try {
        setLoading(true)
        setError(null)

        const res = await getScanResults(scanId)
        if (!mounted) return

        setResults(res.result_json)
      } catch (e: any) {
        if (!mounted) return
        setError(e?.message ?? "Results not available yet.")
      } finally {
        if (mounted) {
          setLoading(false)
        }
      }
    }

    load()

    return () => {
      mounted = false
    }
  }, [scanId])

  if (loading && !results) {
    return (
      <div className="mx-auto max-w-6xl space-y-6">
        <PageLoadingState
          title="Preparing your report..."
          description="Fetching scan results and building the interactive dashboard."
        />

        <div className="grid gap-4 md:grid-cols-3">
          <Card className="h-28 animate-pulse rounded-[24px] bg-slate-800/40" />
          <Card className="h-28 animate-pulse rounded-[24px] bg-slate-800/40" />
          <Card className="h-28 animate-pulse rounded-[24px] bg-slate-800/40" />
          <Card className="h-44 animate-pulse rounded-[24px] bg-slate-800/40 md:col-span-3" />
        </div>
      </div>
    )
  }

  if (error && !results) {
    return (
      <div className="mx-auto max-w-5xl space-y-6">
        <PageErrorState
          title="Unable to load report"
          description={error}
          onRetry={loadResults}
          retryLabel="Retry report load"
          primaryHref="/history"
          primaryLabel="Back to history"
        />
      </div>
    )
  }

  if (!results) return null

  return (
    <div className="mx-auto max-w-6xl">
      <div className="rounded-[28px] border border-slate-700/60 bg-gradient-to-b from-slate-900/70 to-slate-950/70 p-4 shadow-[0_24px_70px_rgba(2,6,23,0.5)] md:p-6">
        <ReportView scanId={scanId} results={results} />
      </div>
    </div>
  )
}
