import {
  useState,
  useCallback,
  useEffect,
  useRef,
  lazy,
  Suspense,
} from "react";
import {
  HashRouter,
  Routes,
  Route,
  NavLink,
  Link,
  useLocation,
  useNavigate,
} from "react-router-dom";
import {
  LayoutDashboard,
  Inbox,
  Sparkles,
  CalendarDays,
  Send,
  ShieldCheck,
  FlaskConical,
  Activity,
  Settings,
  PanelLeft,
  ChevronRight,
  Search,
  RefreshCw,
  Plus,
  LogOut,
  X,
  Menu,
  Command,
} from "lucide-react";
import {
  Context,
  request,
  Problem,
  search,
  type Workspace,
  type Mutate,
  type Receipt,
} from "./api";
import { Person } from "./shared";
const Overview = lazy(() =>
  import("./Overview").then((m) => ({ default: m.Overview })),
);
const Leads = lazy(() =>
  import("./Overview").then((m) => ({ default: m.Leads })),
);
import { Detail, Playground, Queue, Reviews, Logs, Config } from "./Work";
const Lab = lazy(() => import("./Lab"));
const nav = [
  ["", "Overview", LayoutDashboard],
  ["inbox", "Lead Inbox", Inbox],
  ["play", "AI Playground", Sparkles],
  ["consultations", "Consultations", CalendarDays],
  ["follow", "Follow-ups", Send],
  ["reviews", "Human Review", ShieldCheck],
  ["lab", "Evaluation Lab", FlaskConical],
  ["logs", "Activity Logs", Activity],
  ["settings", "Settings", Settings],
] as const;
function Brand() {
  return (
    <div className="brand">
      <svg viewBox="0 0 36 36" width="34" height="34" aria-hidden>
        <rect width="36" height="36" rx="10" fill="#5944ea" />
        <path fill="white" d="M6 16 30 6 20 30l-4-9 9-10-11 8Z" />
        <path fill="#bcb4ff" d="m8 28 6-6 1.4 3.3Z" />
      </svg>
      <strong>
        LeadPilot <em>AI</em>
      </strong>
    </div>
  );
}
function Shell() {
  const [guest, setGuest] = useState(import.meta.env.VITE_RENDER_DEMO === "true");
  const [data, set] = useState<Workspace>(),
    [locked, lock] = useState(false),
    [error, fail] = useState(""),
    [busy, mark] = useState(""),
    [toast, tell] = useState(""),
    [mini, fold] = useState(false),
    [open, show] = useState(false),
    [q, query] = useState("");
  const input = useRef<HTMLInputElement>(null),
    seq = useRef(0),
    working = useRef(false);
  const { pathname } = useLocation(),
    go = useNavigate(),
    page = pathname.split("/")[1],
    title = nav.find((n) => n[0] === page)?.[1] || "Overview";
  const reload = useCallback(async () => {
    const id = ++seq.current;
    try {
      const res = await request<Workspace>("workspace");
      if (id === seq.current) {
        set(res);
        lock(false);
        fail("");
      }
    } catch (e) {
      if (id !== seq.current) return;
      if (e instanceof Problem && e.status === 401) {
        lock(true);
        set(undefined);
      } else fail((e as Error).message);
    }
  }, []);
  useEffect(() => {
    const start =
      !data?.system.mode && !locked ? setTimeout(reload, 0) : undefined;
    const tick = setInterval(
      () => {
        if (!document.hidden && !working.current && !locked) void reload();
      },
      data?.system.mode === "Persistent CRM" ? 30000 : 8000,
    );
    return () => {
      clearTimeout(start);
      clearInterval(tick);
    };
  }, [locked, reload, data?.system.mode]);
  useEffect(() => {
    if (!toast) return;
    const t = setTimeout(() => tell(""), 4500);
    return () => clearTimeout(t);
  }, [toast]);
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);
  useEffect(() => {
    function keys(e: KeyboardEvent) {
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault();
        input.current?.focus();
      }
      if (e.key === "Escape") {
        show(false);
        query("");
      }
    }
    window.addEventListener("keydown", keys);
    return () => window.removeEventListener("keydown", keys);
  }, []);
  const act: Mutate = async (path, body = {}, confirmation) => {
    if (working.current || (confirmation && !window.confirm(confirmation)))
      return;
    working.current = true;
    mark(path);
    let res: Receipt | undefined;
    try {
      if (
        data?.system.calendar === "google" &&
        /^(actions|offers|meetings)\//.test(path)
      ) {
        if (
          !window.confirm(
            "Real Google Calendar mode. Explicitly authorize this operation, including any external calendar change?",
          )
        )
          return;
        body = { ...(body as object), externalApproval: true };
      }
      res = await request<Receipt>("api/" + path, body);
      tell(
        res.duplicate
          ? "Duplicate detected · no new message"
          : res.outcome
            ? "Enquiry " + res.outcome
            : res.state
              ? "Action " + res.state
              : "Saved · check the activity log",
      );
    } catch (e) {
      tell((e as Error).message);
    } finally {
      await reload();
      mark("");
      working.current = false;
    }
    return res;
  };
  if (locked)
    return (
      <div className="login">
        <form
          className="panel stack"
          onSubmit={async (e) => {
            e.preventDefault();
            const password = new FormData(e.currentTarget).get("password");
            mark("login");
            try {
              if (guest) await request("demo", {});
              else await request("login", { password });
              await reload();
            } catch (e) {
              fail((e as Error).message);
            } finally {
              mark("");
            }
          }}
        >
          <Brand />
          {guest ? (
            <>
              <h1>Explore LeadPilot AI</h1>
              <p>Explore 20 synthetic leads, archived AI scores and simulated bookings in your own 20-minute sandbox.</p>
              <p>Use synthetic data only. Live Gemini is off.</p>
            </>
          ) : (<>
          <h1>Operator sign in</h1>
          <p>
            Enter the operator passphrase. Use synthetic data only.
          </p>
          <label>
            Passphrase
            <input
              autoComplete="current-password"
              name="password"
              type="password"
              required
            />
          </label>
          </>)}
          {error && <p role="alert">{error}</p>}
          <button disabled={!!busy} className="primary">
            {guest ? (busy ? "Opening demo…" : "Explore Live Demo") : "Sign in"}
          </button>
          {import.meta.env.VITE_RENDER_DEMO === "true" && (
            <button type="button" disabled={!!busy} onClick={() => { fail(""); setGuest(!guest); }}>
              {guest ? "Operator sign in" : "Back to demo"}
            </button>
          )}
        </form>
      </div>
    );
  if (!data)
    return error ? (
      <div className="login">
        <button onClick={reload}>{error} Retry</button>
      </div>
    ) : (
      <div className="skeleton" role="status">
        Loading workspace…
      </div>
    );
  const pending = data.leads.flatMap((l) => l.reviews).length;
  return (
    <Context.Provider value={{ ...data, act, busy, reload }}>
      <div className={"shell " + (mini ? "mini " : "") + (open ? "open" : "")}>
        {open && (
          <button
            className="shade"
            aria-label="Close navigation"
            onClick={() => show(false)}
          />
        )}
        <aside>
          <Brand />
          <nav>
            {nav.map(([path, label, Icon], i) => (
              <div key={label}>
                {[0, 3, 6].includes(i) && (
                  <h4>
                    {i === 0
                      ? "Workspace"
                      : i === 3
                        ? "Operations"
                        : "Insights"}
                  </h4>
                )}
                <NavLink
                  end={!path}
                  title={label}
                  to={"/" + path}
                  onClick={() => show(false)}
                >
                  <Icon size={18} />
                  <span>{label}</span>
                  {path === "reviews" && pending > 0 && <b>{pending}</b>}
                </NavLink>
              </div>
            ))}
          </nav>
          <div className="operator">
            <span className="avatar a3">OP</span>
            <div>
              Operator<small>{data.system.mode}</small>
            </div>
            <button
              title="Sign out"
              onClick={async () => {
                await request("logout", {});
                set(undefined);
                lock(true);
                go("/");
              }}
            >
              <LogOut />
            </button>
          </div>
        </aside>
        <main>
          <header>
            <button
              className="desktop"
              aria-label="Collapse sidebar"
              onClick={() => fold(!mini)}
            >
              <PanelLeft />
            </button>
            <button
              className="mobile"
              aria-label="Open navigation"
              onClick={() => show(true)}
            >
              <Menu />
            </button>
            <div className="crumb">
              Workspace <ChevronRight size={14} />{" "}
              <Link to={"/" + page}>{title}</Link>
              {pathname.split("/")[2] && " / Details"}
            </div>
            <div className="search">
              <Search />
              <input
                ref={input}
                aria-label="Global search"
                placeholder="Search leads…"
                value={q}
                onChange={(e) => query(e.target.value)}
              />
              <kbd>
                <Command size={12} /> K
              </kbd>
              {q && (
                <div className="results">
                  {data.leads
                    .filter((l) => search(l, q))
                    .slice(0, 6)
                    .map((l) => (
                      <div key={l.id} onClick={() => query("")}>
                        <Person lead={l} />
                      </div>
                    ))}
                  {!data.leads.some((l) => search(l, q)) && "No matching leads"}
                </div>
              )}
            </div>
            <Link className="connection" to="/settings">
              <i style={{ background: error ? "#bd3030" : undefined }} />
              {error ? "Disconnected" : "Connected"}
            </Link>
            <button
              aria-label="Refresh workspace"
              onClick={async () => {
                await reload();
                tell("Refresh finished");
              }}
            >
              <RefreshCw />
            </button>
          </header>
          <div className="content">
            {error && <p role="alert">{error} Data may be stale.</p>}
            <div
              className={
                "mode " +
                (data.system.mode === "Persistent CRM" ? "persistent" : "")
              }
            >
              <b>{data.system.mode}</b>
              <span>
                {data.system.mode === "Persistent CRM"
                  ? "Changes are saved · Manual worker"
                  : "Resets on restart"}
              </span>
              <span>Calendar · {data.system.calendar}</span>
            </div>
            <div className="heading">
              <div>
                <h1>{title}</h1>
                <p>
                  {
                    [
                      data.system.storage === "Isolated memory"
                        ? "Synthetic workspace · Phase 5 replay and local enquiries"
                        : "Persistent CRM · Verify record origin before acting",
                      "Inspect conversations, qualification and next steps.",
                      data.system.gemini
                        ? "Synthetic enquiries only · Live Gemini on qualification"
                        : "Synthetic enquiries only · Live Gemini disabled",
                      data.system.calendar +
                        " calendar · Times shown in your local timezone",
                      "Consent-aware queue · Simulated delivery only",
                      "Resolve flagged enquiries with an audited decision.",
                      "Archived Phase 5 benchmark · Recorded Gemini results",
                      "CRM events and operator decisions",
                      "Read-only configuration and service health",
                    ][nav.findIndex((n) => n[0] === page)]
                  }
                </p>
              </div>
              {!page && (
                <Link className="primary" to="/play">
                  <Plus /> New enquiry
                </Link>
              )}
            </div>
            <fieldset disabled={!!busy || !!error}>
              <Suspense fallback={<div className="skeleton">Loading…</div>}>
                <Routes>
                  <Route path="/" element={<Overview />} />
                  <Route path="/inbox" element={<Leads />} />
                  <Route path="/inbox/:id" element={<Detail />} />
                  <Route path="/play" element={<Playground />} />
                  <Route path="/consultations" element={<Queue calendar />} />
                  <Route path="/follow" element={<Queue />} />
                  <Route path="/reviews" element={<Reviews />} />
                  <Route path="/logs" element={<Logs />} />
                  <Route path="/settings" element={<Config />} />
                  <Route path="/lab" element={<Lab />} />
                  <Route
                    path="*"
                    element={<Link to="/">Return to overview</Link>}
                  />
                </Routes>
              </Suspense>
            </fieldset>
          </div>
        </main>
        {(busy || toast) && (
          <div className="toast" role="status">
            {busy
              ? busy.endsWith("qualify")
                ? "Qualifying conversation…"
                : "Saving…"
              : toast}
            <button aria-label="Dismiss" onClick={() => tell("")}>
              <X />
            </button>
          </div>
        )}
      </div>
    </Context.Provider>
  );
}
export default function App() {
  return (
    <HashRouter>
      <Shell />
    </HashRouter>
  );
}
