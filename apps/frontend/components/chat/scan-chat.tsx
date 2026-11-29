"use client"

import { useMemo, useState } from "react"

import { chatWithScan, type ChatHistoryTurn, type ScanChatResponse } from "@/lib/api/client"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Separator } from "@/components/ui/separator"
import { toast } from "@/hooks/use-toast"

const SUGGESTED_QUESTIONS = [
  "What does this project do?",
  "What should I fix first and how?",
  "Which files have issues and why?",
  "Are there any security risks?",
  "What can I improve quickly?",
  "Is this project ready for production?",
]

const SECTION_LABELS: Record<string, string> = {
  "ai.summary": "Overall Summary",
  "ai.simpleSummary": "Executive Summary",
  "ai.riskExplanation": "Risk Breakdown",
  "ai.refactorPlan": "Action Plan",
  "top_files_to_fix": "Priority Files",
  "fix_suggestions": "Fix Suggestions",
  "risk_summary": "Severity Summary",
  "findings": "Code Findings",
  "file_feature_summary": "Languages & Files",
  "ml.summary": "Risk Forecast",
  "architecture.summary": "Project Structure",
  "architecture.smells": "Structure Warnings",
  "architecture.recommendations": "Structure Advice",
  "architecture.couplingHotspots": "Tightly Connected Files",
  "architecture.dependencyHubs": "Shared Core Files",
  "architecture.boundaryWarnings": "Layer Boundary Checks",
  "metrics.complexityHotspots": "Complex Functions",
}

type ChatTurn = {
  question: string
  response: ScanChatResponse
}

function friendlySection(section: string) {
  return SECTION_LABELS[section] ?? section.replace(/[._]/g, " ")
}

function confidenceLabel(confidence: string) {
  switch ((confidence || "").toLowerCase()) {
    case "high":
      return { text: "High confidence", variant: "default" as const }
    case "medium":
      return { text: "Medium confidence", variant: "secondary" as const }
    default:
      return { text: "General answer", variant: "outline" as const }
  }
}

function splitParagraphs(answer: string) {
  return answer
    .split(/\n{2,}/)
    .map((part) => part.trim())
    .filter(Boolean)
}

export function ScanChat({ scanId }: { scanId: string }) {
  const [question, setQuestion] = useState("")
  const [turns, setTurns] = useState<ChatTurn[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const trimmedQuestion = question.trim()
  const canAsk = useMemo(() => trimmedQuestion.length >= 2 && !loading, [trimmedQuestion, loading])

  async function askChat(nextQuestion?: string) {
    const finalQuestion = (nextQuestion ?? question).trim()
    if (finalQuestion.length < 2) return

    setLoading(true)
    setError(null)

    const history: ChatHistoryTurn[] = turns.slice(-4).flatMap((turn) => [
      { role: "user", content: turn.question },
      { role: "assistant", content: turn.response.answer },
    ])

    try {
      const res = await chatWithScan(scanId, { question: finalQuestion, history })
      setTurns((prev) => [...prev, { question: finalQuestion, response: res }])
      setQuestion("")
    } catch (e: unknown) {
      const message = e instanceof Error ? e.message : "Failed to get chat response."
      setError(message)
      toast({
        title: "Chat request failed",
        description: message,
      })
    } finally {
      setLoading(false)
    }
  }

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    await askChat()
  }

  const latestTurn = turns.length > 0 ? turns[turns.length - 1] : null

  return (
    <div className="space-y-4">
      <Card className="border-cyan-400/25 bg-gradient-to-br from-indigo-500/12 via-slate-900/75 to-cyan-500/10">
        <CardHeader className="space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <CardTitle className="text-white">DevLens AI Assistant</CardTitle>
            <Badge className="border-cyan-400/30 bg-cyan-500/15 text-cyan-200 hover:bg-cyan-500/20">
              Codebase Q&amp;A
            </Badge>
          </div>

          <p className="text-sm text-slate-300">
            Ask anything about what this project does, which files need fixing and how to fix them,
            security risks, or whether it is ready to launch.
          </p>
        </CardHeader>

        <CardContent className="space-y-4">
          <form onSubmit={handleSubmit} className="flex flex-col gap-3 md:flex-row">
            <Input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask anything — e.g. What should I fix in submission-7.py? or What does this repo do?"
              className="border-slate-700/80 bg-slate-950/60 text-slate-100 placeholder:text-slate-400 md:flex-1"
            />
            <Button
              type="submit"
              disabled={!canAsk}
              className="bg-gradient-to-r from-emerald-400 to-cyan-400 text-slate-950 font-semibold border-0 hover:opacity-95"
            >
              {loading ? "Thinking..." : "Ask AI"}
            </Button>
          </form>

          <div className="flex flex-wrap gap-2">
            {SUGGESTED_QUESTIONS.map((item) => (
              <Button
                key={item}
                type="button"
                variant="outline"
                size="sm"
                disabled={loading}
                className="border-indigo-400/25 bg-indigo-500/10 text-indigo-100 hover:bg-indigo-500/20"
                onClick={() => {
                  void askChat(item)
                }}
              >
                {item}
              </Button>
            ))}
          </div>

          {error ? (
            <div className="rounded-lg border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive">
              {error}
            </div>
          ) : null}
        </CardContent>
      </Card>

      {turns.length > 1 ? (
        <div className="space-y-2">
          <div className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
            Previous questions ({turns.length - 1})
          </div>
          <div className="space-y-2">
            {turns.slice(0, -1).map((turn, idx) => (
              <div key={idx} className="rounded-xl border bg-muted/20 p-3 text-sm">
                <div className="font-medium text-foreground">You: {turn.question}</div>
                <p className="mt-1 line-clamp-3 whitespace-pre-wrap text-muted-foreground">
                  {turn.response.answer}
                </p>
              </div>
            ))}
          </div>
        </div>
      ) : null}

      {latestTurn ? (
        <Card>
          <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-3 space-y-0">
            <div className="space-y-1">
              <div className="text-xs text-muted-foreground">You asked</div>
              <CardTitle className="text-base">{latestTurn.question}</CardTitle>
            </div>
            <Badge variant={confidenceLabel(latestTurn.response.confidence).variant}>
              {confidenceLabel(latestTurn.response.confidence).text}
            </Badge>
          </CardHeader>

          <CardContent className="space-y-5">
            <div className="rounded-xl border bg-muted/30 p-4">
              <div className="space-y-3">
                {splitParagraphs(latestTurn.response.answer).map((block, index) => (
                  <p key={index} className="whitespace-pre-wrap text-sm leading-6">
                    {block}
                  </p>
                ))}
              </div>
            </div>

            {latestTurn.response.matchedSections.length > 0 ? (
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs text-muted-foreground">Checked:</span>
                {latestTurn.response.matchedSections.map((item) => (
                  <Badge key={item} variant="outline">
                    {friendlySection(item)}
                  </Badge>
                ))}
              </div>
            ) : null}

            {latestTurn.response.citations.length > 0 ? (
              <>
                <Separator />
                <div className="space-y-3">
                  <h3 className="text-sm font-medium">Files & Details Referenced</h3>
                  <div className="grid gap-3">
                    {latestTurn.response.citations.map((citation, index) => (
                      <div key={`${citation.label}-${index}`} className="rounded-xl border p-3">
                        <div className="flex flex-wrap items-center gap-2">
                          <Badge variant="secondary">
                            {citation.type === "file" ? "File" : "Report Section"}
                          </Badge>
                          <span className="text-sm font-medium break-all">{citation.label}</span>
                        </div>

                        {citation.reason ? (
                          <p className="mt-2 text-sm text-muted-foreground leading-5">
                            {citation.reason}
                          </p>
                        ) : null}
                      </div>
                    ))}
                  </div>
                </div>
              </>
            ) : null}
          </CardContent>
        </Card>
      ) : null}
    </div>
  )
}
