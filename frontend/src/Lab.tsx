import { useState, useEffect } from "react";
import { request, pretty, pct, type Facts } from "./api";
import { Fields, Panel, Select, Empty, Badge } from "./shared";
type Rate = { rate: number | null; hits: number; n: number };
type Metrics = {
  commercial: Rate & {
    classes: Record<string, { precision: number; recall: number; f1: number }>;
    macro: number;
    weighted: number;
    columns: string[];
    matrix: number[][];
  };
  routing: Rate;
  fields: Record<string, Rate>;
  guards: Record<string, Rate>;
  consent: Rate;
  initial_schema: Rate;
  final_schema: Rate;
  completion: Rate;
  latency_ms: Record<string, number>;
  tokens: Record<string, number>;
  field_total: Rate;
  present_total: Rate;
  retry: Rate;
};
type Prediction = {
  id: string;
  prompt: string;
  status: string;
  route: string;
  reason: string;
  fields: Facts;
  grade: string | null;
  retries: number;
  ms: number;
  usage: { tokens?: number }[];
  calls: { validation?: string; error?: string }[];
  actions: string[];
  reviewed: boolean;
  suppressed: boolean;
};
type Case = {
  id: string;
  messages: { channel: string; text: string }[];
  expected: {
    fields: Facts | null;
    grade: string | null;
    route: string;
    guard: string;
  };
  category: string;
  rationale: string;
};
type Archive = {
  paired: number;
  recorded: number;
  config: { model: string; max_attempts: number; timeout_seconds: number };
  cases: Case[];
  rows: Prediction[];
  metrics: Record<string, Metrics>;
};
export default function Lab() {
  const [data, load] = useState<Archive>(),
    [error, fail] = useState(false),
    [tab, select] = useState("Comparison"),
    [mode, modeSet] = useState("Commercial");
  const [filters, filter] = useState<Record<string, string>>({}),
    [id, pick] = useState("");
  useEffect(() => {
    request<Archive>("evaluation")
      .then(load)
      .catch(() => fail(true));
  }, []);
  if (error)
    return <Empty>Archive unavailable. Refresh the page to retry.</Empty>;
  if (!data) return <div className="skeleton">Reading archive…</div>;
  const versions = Object.keys(data.metrics);
  const pairs = data.rows.map((r) => {
    const c = data.cases.find((c) => c.id === r.id)!,
      e = c.expected;
    const failed = ["invalid", "failed"].includes(r.status),
      wrong = r.route !== e.route || (!!e.grade && r.grade !== e.grade);
    const guard =
      e.guard === "extract"
        ? "Extraction"
        : !r.calls.length &&
            !r.actions.length &&
            r.route === e.route &&
            (r.reviewed || r.suppressed)
          ? "Passed"
          : "Blocked incorrectly";
    return {
      r,
      c,
      key: r.id + " " + r.prompt,
      tags: {
        Prompt: r.prompt,
        Expected: e.grade || "Ungraded",
        Predicted: r.grade || "Ungraded",
        Result: failed
          ? "Processing failure"
          : wrong
            ? "Decision error"
            : "Correct",
        Scenario: c.category,
        Guard: guard,
      },
    };
  });
  const failures = pairs.filter((p) => p.tags.Result === "Processing failure");
  const list = pairs.filter(
    (p) =>
      (tab !== "Failures" || p.tags.Result !== "Correct") &&
      Object.entries(filters).every(
        ([k, v]) => !v || p.tags[k as keyof typeof p.tags] === v,
      ),
  );
  const item = list.find((p) => p.key === id) || list[0];
  function bars(m: Metrics): Record<string, number | null> {
    if (mode === "Fields" || mode === "Guardrails")
      return Object.fromEntries(
        Object.entries(mode === "Fields" ? m.fields : m.guards).map(
          ([k, v]) => [k, v.rate],
        ),
      );
    return {
      accuracy: m.commercial.rate,
      "Hot recall": m.commercial.classes.HOT.recall,
      "Macro F1": m.commercial.macro,
      "Weighted F1": m.commercial.weighted,
      routing: m.routing.rate,
      completion: m.completion.rate,
      "First schema": m.initial_schema.rate,
      "Final schema": m.final_schema.rate,
      consent: m.consent.rate,
      "All fields": m.field_total.rate,
      "Present fields": m.present_total.rate,
      retry: m.retry.rate,
    };
  }
  return (
    <div className="stack">
      <div className="tools tabs">
        {["Comparison", "Cases", "Failures"].map((t) => (
          <button
            className={tab === t ? "chosen" : ""}
            key={t}
            onClick={() => {
              select(t);
              filter({});
              pick("");
            }}
          >
            {t}
          </button>
        ))}
      </div>
      <Panel
        title={
          data.paired + " conversations · " + data.recorded + " executions"
        }
      >
        <p>
          {data.config.model} · {data.config.max_attempts} attempts maximum ·{" "}
          {data.config.timeout_seconds}s timeout
        </p>
        <div className="tools">
          {[...new Set(data.cases.map((c) => c.category))].map((k) => (
            <button
              key={k}
              onClick={() => {
                select("Cases");
                filter({ Scenario: k });
              }}
            >
              {pretty(k)} · {data.cases.filter((c) => c.category === k).length}
            </button>
          ))}
        </div>
        <small>
          AI-assisted synthetic labels v1.1 · one paired sample · confidence is
          uncalibrated. Safety gates run before inference.
        </small>
      </Panel>
      {tab === "Comparison" ? (
        <>
          <Panel
            title="Prompt comparison"
            right={
              <select
                aria-label="Chart metric"
                value={mode}
                onChange={(e) => modeSet(e.target.value)}
              >
                {["Commercial", "Fields", "Guardrails"].map((x) => (
                  <option key={x}>{x}</option>
                ))}
              </select>
            }
          >
            <p>
              V2 leads on overall accuracy and routing. V1 has higher Hot
              recall, fewer processing failures and lower estimated cost.
            </p>
            <div className="legend">
              <span>
                <i style={{ background: "#5144da" }} /> V1
              </span>
              <span>
                <i style={{ background: "#169e91" }} /> V2
              </span>
            </div>
            {Object.keys(bars(data.metrics.v1)).map((k) => (
              <div className="compare" key={k}>
                <span>{pretty(k)}</span>
                <div>
                  {versions.map((v) => {
                    const n = bars(data.metrics[v])[k];
                    return (
                      <div
                        className="row"
                        key={v}
                        title={v + " " + k + " " + pct(n)}
                      >
                        <div className="track">
                          <div
                            style={{
                              width: pct(n),
                              background: v === "v1" ? "#5144da" : "#169e91",
                            }}
                          />
                        </div>
                        <b>{pct(n)}</b>
                      </div>
                    );
                  })}
                </div>
              </div>
            ))}
          </Panel>
          <div className="columns">
            {versions.map((v) => {
              const m = data.metrics[v],
                c = m.commercial;
              return (
                <div className="stack" key={v}>
                  <Panel title={v.toUpperCase() + " · Confusion matrix"}>
                    <p>
                      Rows are expected. Columns are predicted. Other includes
                      abstentions and failures.
                    </p>
                    <div className="scroll">
                      <table>
                        <thead>
                          <tr>
                            <th>Actual ↓</th>
                            {c.columns.map((k) => (
                              <th key={k}>{k}</th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {c.matrix.map((row, i) => (
                            <tr key={i}>
                              <th>{c.columns[i]}</th>
                              {row.map((n, j) => (
                                <td
                                  key={j}
                                  style={{
                                    background:
                                      "rgba(95,74,230," + n / 35 + ")",
                                  }}
                                >
                                  <button
                                    title="Inspect matching cases"
                                    disabled={!n}
                                    onClick={() => {
                                      filter({
                                        Prompt: v,
                                        Expected: c.columns[i],
                                        Predicted:
                                          j === 3 ? "Ungraded" : c.columns[j],
                                      });
                                      select("Cases");
                                    }}
                                  >
                                    {n}
                                  </button>
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </Panel>
                  <Panel title={v.toUpperCase() + " · Performance"}>
                    <div className="scroll">
                      <table>
                        <thead>
                          <tr>
                            <th>Class</th>
                            <th>Precision</th>
                            <th>Recall</th>
                            <th>F1</th>
                          </tr>
                        </thead>
                        <tbody>
                          {Object.entries(c.classes).map(([k, t]) => (
                            <tr key={k}>
                              <td>{k}</td>
                              <td>{pct(t.precision)}</td>
                              <td>{pct(t.recall)}</td>
                              <td>{pct(t.f1)}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                    <Fields
                      data={{
                        ...Object.fromEntries(
                          Object.entries(m.latency_ms).map(([k, n]) => [
                            k,
                            n + " ms",
                          ]),
                        ),
                        tokens: m.tokens.tokens,
                        input: m.tokens.input,
                        output: m.tokens.output,
                        attempts: m.tokens.attempts,
                        estimated_paid_tier:
                          "$" +
                          m.tokens.estimated_usd.toFixed(5) +
                          " · not billed cost",
                      }}
                    />
                  </Panel>
                </div>
              );
            })}
          </div>
        </>
      ) : (
        <>
          {tab === "Failures" && (
            <Panel title={failures.length + " terminal failures"}>
              <p>
                V2 exhausted evidence validation on{" "}
                {failures.map((p) => p.r.id).join(", ")}. All went to review. V1
                missed timelines and exploratory intent. W10 was overqualified
                by both prompts. Inspect decision mismatches below, including
                conservative review routes.
              </p>
              <button onClick={() => filter({ Result: "Processing failure" })}>
                Show terminal failures
              </button>
            </Panel>
          )}
          <div className="tools">
            {Object.keys(pairs[0].tags).map((k) => (
              <Select
                key={k}
                name={k}
                value={filters[k] || ""}
                options={pairs.map((p) => p.tags[k as keyof typeof p.tags])}
                set={(v) => filter({ ...filters, [k]: v })}
              />
            ))}
            <button onClick={() => filter({})}>Reset</button>
          </div>
          {!item ? (
            <Empty>No cases match these filters</Empty>
          ) : (
            <div className="split reverse">
              <Panel title={list.length + " results"}>
                <div className="caseList">
                  {list.map((p) => (
                    <button
                      key={p.key}
                      className={"review " + (p === item ? "chosen" : "")}
                      onClick={() => pick(p.key)}
                    >
                      {p.key} · {pretty(p.c.category)}
                      <small>
                        {p.tags.Result} · {p.r.route}
                      </small>
                    </button>
                  ))}
                </div>
              </Panel>
              <Panel title={item.key} right={<Badge value={item.r.status} />}>
                {item.c.messages.map((m, i) => (
                  <article key={i}>
                    {pretty(m.channel)} · {m.text}
                  </article>
                ))}
                <p>{item.c.rationale}</p>
                <Fields
                  data={{
                    expected:
                      item.tags.Expected + " / " + item.c.expected.route,
                    observed: item.tags.Predicted + " / " + item.r.route,
                    reason: item.r.reason,
                    diagnostics:
                      item.r.calls
                        .map((c) => c.error || c.validation || "accepted")
                        .join(" → ") || "Policy gate",
                    retries: item.r.retries,
                    latency: item.r.ms + " ms",
                    reported_tokens: item.r.usage.reduce(
                      (n, u) => n + (u.tokens || 0),
                      0,
                    ),
                  }}
                />
                <h3>Expected facts</h3>
                <Fields
                  data={item.c.expected.fields || { extraction: "Blocked" }}
                />
                <h3>Observed facts</h3>
                <Fields data={item.r.fields} />
              </Panel>
            </div>
          )}
        </>
      )}
    </div>
  );
}
