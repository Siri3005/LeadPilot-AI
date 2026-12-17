import { useState } from "react";
import { Link } from "react-router-dom";
import {
  Users,
  Flame,
  Sun,
  Snowflake,
  ArrowUpRight,
  ChevronRight,
  CalendarDays,
  ShieldCheck,
  Send,
} from "lucide-react";
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
} from "recharts";
import {
  useCRM,
  latest,
  grade,
  search,
  budget,
  pct,
  pretty,
  date,
  type Lead,
} from "./api";
import { Panel, Person, Source, Badge, Empty, Select } from "./shared";
const groups = ["HOT", "WARM", "COLD", "Unqualified"];
const colors = ["#f36b60", "#f7b646", "#5998f5", "#d6dbe7"];
const recent = (a: Lead, b: Lead) => latest(b).at.localeCompare(latest(a).at);
export function Overview() {
  const { leads, system } = useCRM(),
    [days, range] = useState(14);
  const dist = groups.map((name, i) => ({
    name: pretty(name),
    value: leads.filter((l) => grade(l) === name).length,
    fill: colors[i],
  }));
  const series = Array.from({ length: days }, (_, i) => {
    const d = new Date();
    d.setDate(d.getDate() - days + i + 1);
    const list = leads.filter(
      (l) => new Date(l.messages[0].at).toDateString() === d.toDateString(),
    );
    return {
      day: d.toLocaleDateString("en-GB", { day: "numeric", month: "short" }),
      Instagram: list.filter((l) => l.messages[0].source === "instagram")
        .length,
      Website: list.filter((l) => l.messages[0].source === "website").length,
    };
  });
  const reviews = leads.flatMap((l) => l.reviews).length,
    scheduled = leads
      .flatMap((l) => l.jobs)
      .filter((j) => j.kind === "follow_up" && j.state === "scheduled").length,
    booked = leads
      .flatMap((l) => l.meetings)
      .filter((m) => m.status === "booked").length;
  return (
    <div className="stack">
      <div className="stats">
        {[Users, Flame, Sun, Snowflake].map((Icon, i) => (
          <Link
            key={i}
            to={"/inbox" + (i ? "?grade=" + groups[i - 1] : "")}
            className={"panel stat s" + i}
          >
            <div className="row">
              <span className="tile">
                <Icon />
              </span>
              {["Total leads", "Hot leads", "Warm leads", "Cold leads"][i]}
              <ArrowUpRight className="ml-auto" />
            </div>
            <strong>{i ? dist[i - 1].value : leads.length}</strong>
            <small>
              {i
                ? pct(leads.length ? dist[i - 1].value / leads.length : null) +
                  " of total"
                : dist[3].value + " unqualified"}
            </small>
          </Link>
        ))}
      </div>
      <div className="split">
        <Panel
          title="Lead activity"
          right={
            <select
              aria-label="Activity range"
              value={days}
              onChange={(e) => range(+e.target.value)}
            >
              {[7, 14, 30].map((d) => (
                <option value={d} key={d}>
                  Last {d} days
                </option>
              ))}
            </select>
          }
        >
          <div className="legend">
            {["Instagram", "Website"].map((s, i) => (
              <span key={s}>
                <i style={{ background: i ? "#22b3a6" : "#6a50ed" }} />
                {s}{" "}
                <b>
                  {series.reduce(
                    (n, r) => n + (i ? r.Website : r.Instagram),
                    0,
                  )}
                </b>
              </span>
            ))}
          </div>
          <ResponsiveContainer width="100%" height={205}>
            <AreaChart
              data={series}
              margin={{ top: 12, right: 17, left: -25, bottom: 0 }}
            >
              <defs>
                {["#684bf1", "#18ad9f"].map((c, i) => (
                  <linearGradient
                    id={"g" + i}
                    key={c}
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop offset="0%" stopColor={c} stopOpacity=".24" />
                    <stop offset="100%" stopColor={c} stopOpacity=".01" />
                  </linearGradient>
                ))}
              </defs>
              <CartesianGrid
                vertical={false}
                strokeDasharray="4 4"
                stroke="#e6e8ef"
              />
              <XAxis dataKey="day" tickMargin={10} minTickGap={15} />
              <YAxis allowDecimals={false} />
              <Tooltip />
              {["Instagram", "Website"].map((s, i) => (
                <Area
                  key={s}
                  type="monotone"
                  dataKey={s}
                  stroke={i ? "#18ad9f" : "#684bf1"}
                  strokeWidth={2.5}
                  fill={"url(#g" + i + ")"}
                  isAnimationActive={false}
                />
              ))}
            </AreaChart>
          </ResponsiveContainer>
          <small>
            First enquiry by channel{" "}
            {system.storage === "Isolated memory" && "· simulated replay dates"}
          </small>
        </Panel>
        <Panel title="Lead distribution">
          <div className="donut">
            <ResponsiveContainer width="100%" height={165}>
              <PieChart>
                <Pie
                  data={dist}
                  dataKey="value"
                  innerRadius={57}
                  outerRadius={79}
                  paddingAngle={2}
                  cornerRadius={4}
                  isAnimationActive={false}
                />
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
            <div>
              <strong>{leads.length}</strong>
              <small>Total leads</small>
            </div>
          </div>
          <div className="keygrid">
            {dist.map((d, i) => (
              <Link key={d.name} to={"/inbox?grade=" + groups[i]}>
                <i style={{ background: d.fill }} />
                {d.name}
                <b>{d.value}</b>
              </Link>
            ))}
          </div>
        </Panel>
      </div>
      <div className="split">
        <Panel
          title="Recent enquiries"
          right={
            <Link to="/inbox">
              View inbox <ChevronRight />
            </Link>
          }
        >
          <div className="scroll">
            <table>
              <thead>
                <tr>
                  <th>Customer</th>
                  <th>Source</th>
                  <th>Classification</th>
                  <th>Received</th>
                </tr>
              </thead>
              <tbody>
                {[...leads]
                  .sort(recent)
                  .slice(0, 6)
                  .map((l) => (
                    <tr key={l.id}>
                      <td>
                        <Person lead={l} small />
                      </td>
                      <td>
                        <Source s={latest(l).source} />
                      </td>
                      <td>
                        <Badge value={grade(l)} />
                      </td>
                      <td>{date(latest(l).at)}</td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>
          {!leads.length && <Empty>No enquiries yet</Empty>}
        </Panel>
        <div className="stack">
          <Panel title="Work queue">
            {[ShieldCheck, Send, CalendarDays].map((Icon, i) => (
              <Link
                className="line"
                key={i}
                to={["/reviews", "/follow", "/consultations"][i]}
              >
                <Icon />
                {
                  [
                    "Pending reviews",
                    "Scheduled follow-ups",
                    "Confirmed meetings",
                  ][i]
                }
                <b className="ml-auto">{[reviews, scheduled, booked][i]}</b>
                <ChevronRight />
              </Link>
            ))}
          </Panel>
          <Panel
            title="System health"
            right={<Link to="/settings">Details</Link>}
          >
            <FieldsLite label="Worker" value={system.worker} />
            <FieldsLite label="Calendar" value={pretty(system.calendar)} />
          </Panel>
        </div>
      </div>
      <Panel title="Recent AI decisions">
        {leads
          .filter((l) => l.run)
          .sort((a, b) => b.run!.at.localeCompare(a.run!.at))
          .slice(0, 4)
          .map((l) => (
            <div className="line" key={l.id}>
              <Person lead={l} small />
              <span>{l.run?.reason}</span>
              <Badge value={l.run?.route} />
            </div>
          ))}
      </Panel>
    </div>
  );
}
function FieldsLite({ label, value }: { label: string; value: string }) {
  return (
    <div className="line">
      {label}
      <b className="ml-auto">{value}</b>
    </div>
  );
}
export function Leads() {
  const { leads } = useCRM(),
    [q, set] = useState(""),
    [g, filter] = useState(
      new URLSearchParams(location.hash.split("?")[1]).get("grade") || "",
    ),
    [channel, source] = useState(""),
    [status, state] = useState(""),
    [sort, order] = useState("Recent"),
    [page, turn] = useState(0);
  const rows = leads
    .filter(
      (l) =>
        search(l, q) &&
        (!g || grade(l) === g) &&
        (!channel || l.messages.some((m) => m.source === channel)) &&
        (!status || l.status === status),
    )
    .sort((a, b) =>
      sort === "Name"
        ? a.name.localeCompare(b.name)
        : sort === "Score"
          ? (b.run?.score?.points ?? -1) - (a.run?.score?.points ?? -1)
          : recent(a, b),
    );
  const p = Math.min(page, Math.max(0, Math.ceil(rows.length / 10) - 1));
  return (
    <Panel title={rows.length + " leads"}>
      <div className="tools" onChange={() => turn(0)}>
        <input
          placeholder="Search name, service or message"
          aria-label="Search inbox"
          value={q}
          onChange={(e) => set(e.target.value)}
        />
        <Select name="All grades" options={groups} value={g} set={filter} />
        <Select
          name="All channels"
          options={["instagram", "website"]}
          value={channel}
          set={source}
        />
        <Select
          name="All statuses"
          options={leads.map((l) => l.status)}
          value={status}
          set={state}
        />
        <select
          aria-label="Sort"
          value={sort}
          onChange={(e) => order(e.target.value)}
        >
          {["Recent", "Name", "Score"].map((s) => (
            <option key={s}>{s}</option>
          ))}
        </select>
      </div>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              {[
                "Customer",
                "Channel",
                "Service",
                "Budget",
                "Score",
                "Grade",
                "Status",
                "Confidence",
                "Latest enquiry",
              ].map((s) => (
                <th key={s}>{s}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.slice(p * 10, p * 10 + 10).map((l) => (
              <tr key={l.id}>
                <td>
                  <Person lead={l} />
                </td>
                <td>
                  <Source s={latest(l).source} />
                </td>
                <td className="wrap">
                  {l.run?.facts.service_requirement || "—"}
                </td>
                <td>{budget(l.run?.facts)}</td>
                <td>{l.run?.score?.points ?? "—"}</td>
                <td>
                  <Badge value={grade(l)} />
                </td>
                <td>{pretty(l.status)}</td>
                <td>{pct(l.run?.confidence)}</td>
                <td>{date(latest(l).at)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!rows.length ? (
        <Empty>No leads match these filters.</Empty>
      ) : (
        <div className="tools">
          <button disabled={!p} onClick={() => turn(p - 1)}>
            Previous
          </button>
          Page {p + 1} of {Math.ceil(rows.length / 10)}
          <button
            disabled={(p + 1) * 10 >= rows.length}
            onClick={() => turn(p + 1)}
          >
            Next
          </button>
        </div>
      )}
    </Panel>
  );
}
