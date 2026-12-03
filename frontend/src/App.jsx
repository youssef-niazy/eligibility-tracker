import { useEffect, useState } from "react";

const STATUSES = ["Not started", "Applied", "Interviewing", "Offer", "Rejected"];
const VERDICT_CLASS = { "Eligible": "eligible", "Not eligible": "not-eligible", "Check manually": "check" };

// One helper for every call to the backend
async function api(path, options = {}) {
  let code = "";
  try { code = localStorage.getItem("accessCode") || ""; } catch {}
  const res = await fetch(path, {
    ...options,
    headers: { "Content-Type": "application/json", "X-Access-Code": code },
  });
  const data = await res.json();
  if (res.status === 401) window.dispatchEvent(new Event("needcode"));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Something went wrong.");
  return data;
}

export default function App() {
  const [postings, setPostings] = useState([]);
  const [needCode, setNeedCode] = useState(false);

  function loadPostings() {
    api("/api/postings").then((data) => { setPostings(data); setNeedCode(false); }).catch(() => {});
  }

  useEffect(() => {
    const onNeedCode = () => setNeedCode(true);
    window.addEventListener("needcode", onNeedCode);
    loadPostings();
    return () => window.removeEventListener("needcode", onNeedCode);
  }, []);

  return (
    <main>
      <h1>Internship Eligibility Tracker</h1>
      <p className="sub">Paste a full internship posting to check whether you can apply.</p>
      {needCode && <AccessGate onDone={loadPostings} />}
      <Checker onSaved={loadPostings} />
      <Tracker postings={postings} onChange={loadPostings} />
    </main>
  );
}

function AccessGate({ onDone }) {
  const [value, setValue] = useState("");
  function save() {
    try { localStorage.setItem("accessCode", value.trim()); } catch {}
    onDone();
  }
  return (
    <div className="card">
      <h3>This demo needs an access code</h3>
      <input value={value} onChange={(e) => setValue(e.target.value)} placeholder="Access code" />
      <button onClick={save}>Continue</button>
    </div>
  );
}

function Checker({ onSaved }) {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [saved, setSaved] = useState(false);

  async function handleCheck() {
    setError(""); setResult(null); setSaved(false); setLoading(true);
    try {
      setResult(await api("/api/check", { method: "POST", body: JSON.stringify({ text }) }));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleSave() {
    try {
      await api("/api/postings", { method: "POST", body: JSON.stringify(result) });
      setSaved(true);
      onSaved();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <section>
      <textarea value={text} onChange={(e) => setText(e.target.value)}
        placeholder="Select all on the posting page (Ctrl+A), copy, and paste here" />
      <button onClick={handleCheck} disabled={loading}>
        {loading ? "Checking (3 AI runs)…" : "Check eligibility"}
      </button>
      {error && <p className="error">{error}</p>}
      {result && <ResultCard result={result} onSave={handleSave} saved={saved} />}
    </section>
  );
}

function ResultCard({ result, onSave, saved }) {
  const p = result.posting;
  const rows = [
    ["Location", p.location],
    ["Degree", p.degree_levels.join(", ") || "Not stated"],
    ["Graduation window", `${p.earliest_grad || "any"} to ${p.latest_grad || "any"}`],
    ["Major", p.field_of_study || "Not stated"],
    ["Minimum GPA", p.min_gpa != null ? p.min_gpa.toFixed(1) : "Not stated"],
    ["U.S. citizenship required", p.requires_us_citizenship ? "Yes" : "No"],
    ["Visa sponsorship offered", p.no_sponsorship ? "No" : "Not stated"],
    ["Pay", p.pay || "Not stated"],
  ];

  return (
    <div className="card">
      <h2>{p.company}: {p.role}</h2>
      <span className={`verdict ${VERDICT_CLASS[result.verdict]}`}>{result.verdict}</span>

      {result.blockers.length > 0 && (
        <>
          <h3>Why not</h3>
          <ul>{result.blockers.map((b) => <li key={b}>{b}</li>)}</ul>
        </>
      )}
      {result.warnings.length > 0 && (
        <>
          <h3>Double-check</h3>
          <ul>{result.warnings.map((w) => <li key={w}>{w}</li>)}</ul>
        </>
      )}

      <table>
        <tbody>
          {rows.map(([label, value]) => (
            <tr key={label}><td>{label}</td><td>{String(value)}</td></tr>
          ))}
        </tbody>
      </table>

      <button onClick={onSave} disabled={saved}>{saved ? "Saved to tracker ✓" : "Save to tracker"}</button>
    </div>
  );
}

function Tracker({ postings, onChange }) {
  async function setStatus(id, status) {
    await api(`/api/postings/${id}`, { method: "PATCH", body: JSON.stringify({ status }) });
    onChange();
  }

  async function remove(id, company) {
    if (!window.confirm(`Delete ${company} from your tracker?`)) return;
    await api(`/api/postings/${id}`, { method: "DELETE" });
    onChange();
  }

  return (
    <section>
      <h2>Tracker {postings.length > 0 && `(${postings.length})`}</h2>
      {postings.length === 0 ? (
        <p className="sub">No saved postings yet. Check one above and click Save to tracker.</p>
      ) : (
        <table className="tracker">
          <thead>
            <tr><th>Company</th><th>Role</th><th>Verdict</th><th>Status</th><th></th></tr>
          </thead>
          <tbody>
            {postings.map((p) => (
              <tr key={p.id}>
                <td>{p.company}</td>
                <td>{p.role}</td>
                <td><span className={`pill ${VERDICT_CLASS[p.verdict]}`}>{p.verdict}</span></td>
                <td>
                  <select value={p.status} onChange={(e) => setStatus(p.id, e.target.value)}>
                    {STATUSES.map((s) => <option key={s}>{s}</option>)}
                  </select>
                </td>
                <td><button className="link" onClick={() => remove(p.id, p.company)}>Delete</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}