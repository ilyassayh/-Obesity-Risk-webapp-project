const TOKEN_KEY = "access_token";
export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (t) => localStorage.setItem(TOKEN_KEY, t);
export const clearToken = () => localStorage.removeItem(TOKEN_KEY);

const base = ""; // same-origin FastAPI

export async function apiFetch(path, { method="GET", body=null, auth=true, headers={}, on401="redirect" } = {}){
  const h = { "Accept":"application/json", ...headers };
  let payload = body;
  if (payload && !(payload instanceof FormData) && typeof payload === "object"){
    h["Content-Type"] = "application/json";
    payload = JSON.stringify(payload);
  }
  if (auth){
    const t = getToken();
    if (t) h["Authorization"] = `Bearer ${t}`;
  }
  const res = await fetch(base + path, { method, headers: h, body: payload });
  if (res.status === 401){
    if (on401 !== "silent"){
      clearToken();
      window.location.href = "/login";
    }
    throw new Error("Unauthorized");
  }
  const text = await res.text();
  let data; try{ data = text ? JSON.parse(text) : null; } catch { data = text; }
  if(!res.ok){
    const msg = (data && data.detail) ? data.detail : (typeof data==="string" ? data : res.statusText);
    throw new Error(msg || "Request failed");
  }
  return data;
}

export async function apiFetchBlob(path, { method="GET", auth=true, headers={} } = {}){
  const h = { ...headers };
  if (auth){
    const t = getToken();
    if (t) h["Authorization"] = `Bearer ${t}`;
  }
  const res = await fetch(base + path, { method, headers: h });
  if (res.status === 401){ clearToken(); window.location.href="/login"; throw new Error("Unauthorized"); }
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return await res.blob();
}

// login uses x-www-form-urlencoded (FastAPI OAuth2)
export async function login(username, password){
  const body = new URLSearchParams({ username, password });
  const res = await fetch("/auth/login", {
    method: "POST",
    headers: { "Content-Type":"application/x-www-form-urlencoded", "Accept":"application/json" },
    body
  });
  const data = await res.json();
  if(!res.ok) throw new Error(data?.detail || "Login failed");
  setToken(data.access_token);
  return data;
}

export async function me(on401="redirect"){
  return apiFetch("/auth/me", { on401 });
}
