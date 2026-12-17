async function request(path, { method = "GET", body, form, raw } = {}) {
  const headers = {};
  if (body) headers["Content-Type"] = "application/json";
  let res;
  try {
    res = await fetch(path, { method, headers, body: form || (body ? JSON.stringify(body) : undefined) });
  } catch {
    throw new Error("Can't reach the Cardiax server. Is the backend running on port 8000?");
  }
  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const j = await res.json();
      if (j.detail) msg = typeof j.detail === "string" ? j.detail : j.detail.map((d) => d.msg).join("; ");
    } catch {
      throw new Error(msg);
    }
    throw new Error(msg);
  }
  return raw ? res : res.json();
}

export const api = {
  health: () => request("/api/health"),
  analyze: (form) => request("/api/analyze", { method: "POST", form }),
  samples: () => request("/api/samples"),
  sample: (name) => request(`/api/samples/${name}`, { raw: true }).then((r) => r.blob()),
  site: () => request("/api/site"),
  siteRequest: (k) => request(`/api/site/request?k=${k}`, { method: "POST" }),
  siteLabel: (id, label) => request("/api/site/label", { method: "POST", body: { id, label } }),
  feedback: (id, label) => request("/api/feedback", { method: "POST", body: { id, label } }),
  siteAdapt: () => request("/api/site/adapt", { method: "POST" }),
  siteReset: () => request("/api/site/reset", { method: "POST" }),
  results: () => request("/api/results"),
};

export const CLASS_COLORS = ["var(--t0)", "var(--t1)", "var(--t2)"];
export const pct = (v, d = 1) => (v === null || v === undefined || Number.isNaN(v) ? "–" : `${(v * 100).toFixed(d)}%`);
