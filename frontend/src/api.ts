import { createContext, useContext } from "react";
export type Facts = Record<string, string | number | boolean | null>;
export type Decision = {
  at: string;
  model: string | null;
  prompt: string;
  attempts: number;
  latency_ms: number;
  route: string;
  reason: string;
  questions: string[];
  facts: Facts;
  missing: string[];
  conflicts: string[];
  ambiguous: string[];
  updated: string[];
  confidence: number | null;
  evidence: { field: string; basis: string; quote: string }[];
  score: null | {
    grade: string | null;
    points: number;
    reason: string;
    breakdown: Record<string, { points: number; reason: string }>;
  };
};
export type Job = {
  id: string;
  due: string;
  kind: string;
  state: string;
  attempts: number;
  slots: string[];
  preview: string;
};
export type Lead = {
  id: string;
  name: string;
  contact: string;
  status: string;
  marketing: boolean;
  suppressed: boolean;
  run: Decision | null;
  history: Decision[];
  previous: Decision | null;
  messages: { source: string; text: string; at: string }[];
  jobs: Job[];
  meetings: {
    id: string;
    start: string;
    status: string;
    provider: string;
    meet: string | null;
  }[];
  reviews: { id: string; reason: string }[];
  audit: { at: string; type: string; status: string; detail: string }[];
};
export type Workspace = {
  leads: Lead[];
  system: {
    timestamp: string;
    mode: string;
    storage: string;
    calendar: string;
    delivery: string;
    model: string;
    gemini: boolean;
    prompt: string;
    timezone: string;
    minutes: number;
    followups: string;
    worker: string;
    last_poll: string;
  };
};
export type Receipt = {
  lead_id: string;
  outcome?: string;
  duplicate?: boolean;
  state?: string;
};
export class Problem extends Error {
  status: number;
  constructor(status: number) {
    super(
      (
        {
          401: "Sign in again or check your passphrase.",
          403: "This request is not authorized.",
          409: "Action blocked, busy or out of date. Refresh before retrying.",
          422: "Check your inputs, including email and budget bounds.",
          429: "Too many attempts. Wait one minute.",
          503: "Service unavailable. Check storage and provider configuration.",
        } as Record<number, string>
      )[status] ||
        "Request failed. Check the local server and refresh before retrying.",
    );
    this.status = status;
  }
}
export async function request<T>(path: string, body?: unknown): Promise<T> {
  const res = await fetch("/console/" + path, {
    method:
      body === undefined
        ? "GET"
        : path.endsWith("/preferences")
          ? "PUT"
          : "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(110000),
  }).catch(() => {
    throw new Problem(0);
  });
  if (!res.ok) throw new Problem(res.status);
  return res.json();
}
export type Mutate = (
  path: string,
  body?: unknown,
  confirm?: string,
) => Promise<Receipt | undefined>;
export const Context = createContext<
  Workspace & { busy: string; act: Mutate; reload: () => void }
>(null!);
export const useCRM = () => useContext(Context);
export const pretty = (s?: string | null) =>
  s
    ? s
        .toLowerCase()
        .replaceAll("_", " ")
        .replace(/^./, (v) => v.toUpperCase())
    : "—";
export const pct = (n: number | null | undefined) =>
  n == null ? "—" : +(100 * n).toFixed(1) + "%";
export const date = (s?: string) =>
  s
    ? new Date(s).toLocaleString("en-GB", {
        day: "numeric",
        month: "short",
        hour: "2-digit",
        minute: "2-digit",
      })
    : "—";
export const latest = (l: Lead) => l.messages.at(-1)!;
export const grade = (l: Lead) => l.run?.score?.grade || "Unqualified";
export const budget = (f?: Facts) => {
  if (!f) return "—";
  const a = f.budget_min,
    b = f.budget_max;
  return a == null && b == null
    ? "—"
    : (f.currency || "?") +
        " " +
        (a == null ? "≤ " : b == null ? "≥ " : "") +
        [...new Set([a, b])]
          .filter((v) => v != null)
          .map((v) => Number(v).toLocaleString("en-US"))
          .join("–");
};
export const search = (l: Lead, q: string) =>
  [
    l.name,
    l.contact,
    l.run?.facts.service_requirement,
    ...l.messages.map((m) => m.text),
  ]
    .join(" ")
    .toLowerCase()
    .includes(q.toLowerCase().trim());
