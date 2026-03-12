const { useState } = React;

const ACCESS_KEY = "blog_access_token";
const REFRESH_KEY = "blog_refresh_token";

function App() {
  const [access, setAccess] = useState(localStorage.getItem(ACCESS_KEY) || "");
  const [refresh, setRefresh] = useState(localStorage.getItem(REFRESH_KEY) || "");
  const [out, setOut] = useState("");
  const [loading, setLoading] = useState(false);

  const [register, setRegister] = useState({ username: "", email: "", password: "", password_confirm: "" });
  const [login, setLogin] = useState({ username: "", password: "" });
  const [mePatch, setMePatch] = useState({ bio: "", avatar_url: "", website: "" });

  const [req, setReq] = useState({
    method: "GET",
    path: "posts/",
    query: "",
    body: "",
    auth: false,
  });

  const setTokens = (a, r) => {
    if (a !== undefined) {
      setAccess(a || "");
      if (a) localStorage.setItem(ACCESS_KEY, a);
      else localStorage.removeItem(ACCESS_KEY);
    }
    if (r !== undefined) {
      setRefresh(r || "");
      if (r) localStorage.setItem(REFRESH_KEY, r);
      else localStorage.removeItem(REFRESH_KEY);
    }
  };

  const callApi = async ({ method, path, query, body, auth }) => {
    const url = `/api/${path}${query ? (query.startsWith("?") ? query : `?${query}`) : ""}`;
    const headers = { "Content-Type": "application/json" };
    if (auth && access) headers.Authorization = `Bearer ${access}`;
    const res = await fetch(url, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
    const text = await res.text();
    let data = null;
    try {
      data = text ? JSON.parse(text) : null;
    } catch {
      data = text;
    }
    if (!res.ok) throw new Error(typeof data === "string" ? data : JSON.stringify(data));
    return data;
  };

  const run = async (fn) => {
    setLoading(true);
    try {
      const data = await fn();
      setOut(JSON.stringify(data, null, 2));
    } catch (e) {
      setOut(`ERROR: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1>Blog CMS React Frontend</h1>
        <p>All API features are available via dedicated forms and API workspace.</p>
        <p className="muted">{loading ? "Loading..." : access ? "Authenticated" : "Guest"}</p>
      </header>

      <main className="grid">
        <section className="panel">
          <h2>Auth</h2>
          <form className="stack" onSubmit={(e) => {
            e.preventDefault();
            run(() => callApi({ method: "POST", path: "auth/register/", body: register }));
          }}>
            <h3>Create Account</h3>
            <input placeholder="username" value={register.username} onChange={(e) => setRegister({ ...register, username: e.target.value })} />
            <input placeholder="email" value={register.email} onChange={(e) => setRegister({ ...register, email: e.target.value })} />
            <input type="password" placeholder="password" value={register.password} onChange={(e) => setRegister({ ...register, password: e.target.value })} />
            <input type="password" placeholder="password_confirm" value={register.password_confirm} onChange={(e) => setRegister({ ...register, password_confirm: e.target.value })} />
            <button type="submit">Register</button>
          </form>
          <form className="stack top-gap" onSubmit={(e) => {
            e.preventDefault();
            run(async () => {
              const data = await callApi({ method: "POST", path: "auth/login/", body: login });
              setTokens(data.access, data.refresh);
              return data;
            });
          }}>
            <h3>Login</h3>
            <input placeholder="username" value={login.username} onChange={(e) => setLogin({ ...login, username: e.target.value })} />
            <input type="password" placeholder="password" value={login.password} onChange={(e) => setLogin({ ...login, password: e.target.value })} />
            <button type="submit">Login</button>
          </form>
          <div className="row top-gap">
            <button type="button" onClick={() => run(async () => {
              const data = await callApi({ method: "POST", path: "auth/refresh/", body: { refresh } });
              setTokens(data.access, undefined);
              return data;
            })}>Refresh</button>
            <button type="button" className="secondary" onClick={() => { setTokens("", ""); setOut("Logged out."); }}>Logout</button>
          </div>
        </section>

        <section className="panel">
          <h2>Profile</h2>
          <div className="row">
            <button type="button" onClick={() => run(() => callApi({ method: "GET", path: "auth/me/", auth: true }))}>Get Me</button>
            <button type="button" onClick={() => run(() => callApi({ method: "PATCH", path: "auth/me/", auth: true, body: mePatch }))}>Patch Me</button>
          </div>
          <div className="stack top-gap">
            <textarea rows="2" placeholder="bio" value={mePatch.bio} onChange={(e) => setMePatch({ ...mePatch, bio: e.target.value })} />
            <input placeholder="avatar_url" value={mePatch.avatar_url} onChange={(e) => setMePatch({ ...mePatch, avatar_url: e.target.value })} />
            <input placeholder="website" value={mePatch.website} onChange={(e) => setMePatch({ ...mePatch, website: e.target.value })} />
          </div>
          <p className="muted">Use `/api/users/` in workspace to list users.</p>
        </section>

        <section className="panel wide">
          <h2>API Workspace (All Endpoints)</h2>
          <p className="muted">Use this to access every API feature: list/create/detail/update/delete, filters, search, ordering, pagination.</p>
          <div className="stack">
            <div className="row">
              <select value={req.method} onChange={(e) => setReq({ ...req, method: e.target.value })}>
                <option>GET</option>
                <option>POST</option>
                <option>PATCH</option>
                <option>PUT</option>
                <option>DELETE</option>
              </select>
              <input value={req.path} onChange={(e) => setReq({ ...req, path: e.target.value })} placeholder="path e.g. posts/, posts/my-slug/, categories/" />
              <label className="row">
                <input type="checkbox" checked={req.auth} onChange={(e) => setReq({ ...req, auth: e.target.checked })} />
                auth
              </label>
            </div>
            <input value={req.query} onChange={(e) => setReq({ ...req, query: e.target.value })} placeholder="query e.g. search=django&status=published&page=2" />
            <textarea rows="8" value={req.body} onChange={(e) => setReq({ ...req, body: e.target.value })} placeholder='JSON body e.g. {"title":"My Post","content":"Text","status":"published"}' />
            <div className="row">
              <button type="button" onClick={() => run(() => {
                let body = undefined;
                if (req.body.trim()) body = JSON.parse(req.body);
                return callApi({ method: req.method, path: req.path, query: req.query, body, auth: req.auth });
              })}>Send</button>
              <button type="button" className="secondary" onClick={() => setReq({ ...req, body: "" })}>Clear Body</button>
            </div>
            <div className="help">
              <p><strong>Posts:</strong> GET posts/, POST posts/, GET/PATCH/DELETE posts/slug/</p>
              <p><strong>Comments:</strong> GET/POST posts/slug/comments/, PATCH/DELETE posts/slug/comments/id/</p>
              <p><strong>Categories:</strong> GET/POST categories/, PATCH/DELETE categories/slug/</p>
              <p><strong>Tags:</strong> GET/POST tags/, PATCH/DELETE tags/slug/</p>
              <p><strong>Auth:</strong> `POST auth/register/`, `POST auth/login/`, `POST auth/refresh/`, `GET/PATCH auth/me/`</p>
              <p><strong>Users:</strong> `GET users/`</p>
            </div>
          </div>
        </section>

        <section className="panel wide">
          <h2>API Output</h2>
          <pre>{out || "No output yet."}</pre>
        </section>
      </main>
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
