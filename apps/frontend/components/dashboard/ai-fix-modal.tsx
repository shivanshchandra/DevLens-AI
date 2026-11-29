"use client"

import { useState } from "react"
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Sparkles, Check, Copy, ShieldAlert, CheckCircle2 } from "lucide-react"
import type { AiFixResponse } from "@/lib/api/client"

interface AiFixModalProps {
  isOpen: boolean
  onClose: () => void
  finding: {
    ruleId?: string
    title: string
    message?: string
    filePath?: string
    severity?: string
  } | null
  fixData: AiFixResponse | null
  isLoading: boolean
}

export function AiFixModal({
  isOpen,
  onClose,
  finding,
  fixData,
  isLoading,
}: AiFixModalProps) {
  const [copied, setCopied] = useState(false)
  const [activeTab, setActiveTab] = useState<"diff" | "beforeAfter">("beforeAfter")

  if (!finding) return null

  const isGemini = fixData?.source === "gemini"

  function handleCopy() {
    if (fixData?.afterCode || fixData?.gitDiff) {
      navigator.clipboard.writeText(
        activeTab === "diff"
          ? fixData.gitDiff || fixData.afterCode
          : fixData.afterCode || fixData.gitDiff
      )
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    }
  }

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="max-w-3xl max-h-[90vh] overflow-y-auto border-indigo-400/25 bg-[#0e162b]/95 p-6 backdrop-blur-2xl text-slate-100">
        <DialogHeader className="space-y-2">
          <div className="flex items-center gap-2">
            <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-cyan-500/15 text-cyan-300 border border-cyan-400/30">
              <Sparkles className="h-4 w-4" />
            </span>
            <DialogTitle className="text-xl font-bold tracking-tight text-white">
              AI Code Fix &amp; Patch
            </DialogTitle>
            {fixData ? (
              <Badge
                variant="outline"
                className={`ml-auto text-xs ${
                  isGemini
                    ? "border-emerald-400/35 bg-emerald-500/10 text-emerald-300"
                    : "border-amber-400/35 bg-amber-500/10 text-amber-300"
                }`}
              >
                {isGemini ? "Gemini 2.5 Flash" : "Fallback Template"}
              </Badge>
            ) : null}
          </div>
          <DialogDescription className="text-slate-300 text-sm">
            Target: <code className="text-cyan-200 font-mono text-xs">{finding.filePath}</code>
            {finding.title ? ` — ${finding.title}` : ""}
          </DialogDescription>
        </DialogHeader>

        {isLoading ? (
          <div className="py-16 flex flex-col items-center justify-center space-y-4">
            <div className="relative">
              <div className="h-12 w-12 rounded-full border-2 border-cyan-500/20 border-t-cyan-400 animate-spin" />
              <Sparkles className="h-5 w-5 text-cyan-300 absolute inset-0 m-auto animate-pulse" />
            </div>
            <div className="text-center">
              <p className="text-sm font-medium text-white">Generating fix with Gemini...</p>
              <p className="text-xs text-slate-400">Analyzing code snippet and building safe patch</p>
            </div>
          </div>
        ) : fixData ? (
          <div className="space-y-5 pt-2">
            <div className="rounded-xl border border-indigo-400/20 bg-slate-900/65 p-4 space-y-2">
              <div className="flex items-center gap-2 text-sm font-semibold text-white">
                <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                What This Fix Does
              </div>
              <p className="text-sm text-slate-200 leading-relaxed">
                {fixData.explanation}
              </p>
              {fixData.safetyImpact && (
                <div className="mt-2 text-xs text-emerald-200 bg-emerald-500/10 rounded-lg p-2.5 border border-emerald-400/25">
                  <span className="font-semibold">Impact:</span> {fixData.safetyImpact}
                </div>
              )}
            </div>

            <div className="flex items-center justify-between">
              <div className="inline-flex rounded-lg border border-slate-700/80 bg-slate-900/80 p-1 text-xs">
                <button
                  type="button"
                  onClick={() => setActiveTab("beforeAfter")}
                  className={`rounded-md px-3 py-1 font-medium transition-colors ${
                    activeTab === "beforeAfter"
                      ? "bg-gradient-to-r from-indigo-500 to-cyan-500 text-slate-950 font-semibold"
                      : "text-slate-300 hover:text-white"
                  }`}
                >
                  Side-by-Side Code
                </button>
                <button
                  type="button"
                  onClick={() => setActiveTab("diff")}
                  className={`rounded-md px-3 py-1 font-medium transition-colors ${
                    activeTab === "diff"
                      ? "bg-gradient-to-r from-indigo-500 to-cyan-500 text-slate-950 font-semibold"
                      : "text-slate-300 hover:text-white"
                  }`}
                >
                  Unified Git Diff
                </button>
              </div>

              <Button
                variant="outline"
                size="sm"
                onClick={handleCopy}
                className="gap-1.5 text-xs border-slate-700 hover:bg-slate-800 text-slate-200"
              >
                {copied ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
                {copied ? "Copied!" : activeTab === "diff" ? "Copy Diff" : "Copy Fixed Code"}
              </Button>
            </div>

            {activeTab === "diff" ? (
              <div className="rounded-xl border border-slate-700/70 bg-slate-950/80 p-4 font-mono text-xs overflow-x-auto max-h-72">
                <pre className="text-slate-300">
                  {fixData.gitDiff.split("\n").map((line, idx) => {
                    const isHeader = line.startsWith("@@") || line.startsWith("---") || line.startsWith("+++")
                    const isAdd = !isHeader && line.startsWith("+")
                    const isDel = !isHeader && line.startsWith("-")
                    return (
                      <div
                        key={idx}
                        className={`leading-5 px-1 rounded ${
                          isHeader
                            ? "text-cyan-400 font-semibold"
                            : isAdd
                            ? "bg-emerald-500/15 text-emerald-300 font-semibold"
                            : isDel
                            ? "bg-rose-500/15 text-rose-300 line-through"
                            : "text-slate-400"
                        }`}
                      >
                        {line}
                      </div>
                    )
                  })}
                </pre>
              </div>
            ) : (
              <div className="grid gap-3 md:grid-cols-2">
                <div className="rounded-xl border border-rose-500/25 bg-rose-950/20 p-3 space-y-2">
                  <div className="text-xs font-semibold text-rose-300 flex items-center gap-1.5">
                    <ShieldAlert className="h-3.5 w-3.5" />
                    Before (Flagged Code)
                  </div>
                  <pre className="font-mono text-xs text-rose-100/90 whitespace-pre-wrap overflow-x-auto max-h-60 bg-slate-950/70 p-2.5 rounded-lg border border-rose-500/15">
                    {fixData.beforeCode}
                  </pre>
                </div>

                <div className="rounded-xl border border-emerald-500/25 bg-emerald-950/20 p-3 space-y-2">
                  <div className="text-xs font-semibold text-emerald-300 flex items-center gap-1.5">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    After (Recommended Fix)
                  </div>
                  <pre className="font-mono text-xs text-emerald-100/90 whitespace-pre-wrap overflow-x-auto max-h-60 bg-slate-950/70 p-2.5 rounded-lg border border-emerald-500/15">
                    {fixData.afterCode}
                  </pre>
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="py-8 text-center text-sm text-slate-400">
            Failed to generate fix. Please try again.
          </div>
        )}
      </DialogContent>
    </Dialog>
  )
}
