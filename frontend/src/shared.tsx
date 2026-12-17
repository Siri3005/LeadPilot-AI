import { Link } from "react-router-dom";
import { Globe, Camera, Inbox } from "lucide-react";
import type { ReactNode } from "react";
import { pretty, type Lead } from "./api";
export function Badge({ value }: { value?: string | null }) {
  const s = value || "Unqualified";
  return <span className={"badge " + s.toLowerCase()}>{pretty(s)}</span>;
}
export function Person({
  lead: l,
  small = false,
}: {
  lead: Lead;
  small?: boolean;
}) {
  return (
    <Link className="person" to={"/inbox/" + l.id}>
      <span className={"avatar a" + (l.name.charCodeAt(0) % 5)}>
        {l.name
          .split(" ")
          .map((t) => t[0])
          .join("")
          .slice(0, 2)}
      </span>
      <span>
        {l.name}
        {!small && <small>{l.contact}</small>}
      </span>
    </Link>
  );
}
export function Source({ s }: { s: string }) {
  return (
    <span className="source">
      {s === "instagram" ? (
        <Camera size={15} color="#c23588" />
      ) : (
        <Globe size={15} color="#4075ce" />
      )}
      {pretty(s)}
    </span>
  );
}
export function Empty({ children }: { children: ReactNode }) {
  return (
    <div className="empty">
      <Inbox size={23} />
      {children}
    </div>
  );
}
export function Panel({
  title,
  right,
  children,
}: {
  title: string;
  right?: ReactNode;
  children: ReactNode;
}) {
  return (
    <section className="panel">
      <div className="bar">
        <h2>{title}</h2>
        {right}
      </div>
      {children}
    </section>
  );
}
export function Select({
  name,
  value,
  options,
  set,
}: {
  name: string;
  value: string;
  options: string[];
  set: (v: string) => void;
}) {
  return (
    <select
      aria-label={name}
      value={value}
      onChange={(e) => set(e.target.value)}
    >
      <option value="">{name}</option>
      {[...new Set(options)].map((v) => (
        <option key={v} value={v}>
          {pretty(v)}
        </option>
      ))}
    </select>
  );
}
export function Fields({ data }: { data: Record<string, unknown> }) {
  return (
    <dl>
      {Object.entries(data).map(([k, v]) => (
        <div key={k}>
          <dt>{pretty(k)}</dt>
          <dd>
            {v == null || v === ""
              ? "Unknown"
              : typeof v === "boolean"
                ? v
                  ? "Yes"
                  : "No"
                : String(v)}
          </dd>
        </div>
      ))}
    </dl>
  );
}
