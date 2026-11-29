const TOKEN_KEY = "documind_token";
export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (t) => (t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY));

async function request(path, { method = "GET", body, form } = {}) {
  const headers = {};
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body) headers["Content-Type"] = "application/json";
  const res = await fetch(`/api${path}`, { method, headers, body: form || (body ? JSON.stringify(body) : undefined) });
  if (res.status === 401 && token) {
    setToken(null);
    window.location.href = "/login";
  }
  if (!res.ok) {
    let msg = res.statusText;
    try {
      const j = await res.json();
      msg = typeof j.detail === "string" ? j.detail : j.detail?.[0]?.msg || msg;
    } catch {}
    throw new Error(msg);
  }
  return res.status === 204 ? null : res.json();
}

export const api = {
  register: (d) => request("/auth/register", { method: "POST", body: d }),
  login: (d) => request("/auth/login", { method: "POST", body: d }),
  me: () => request("/auth/me"),
  docs: () => request("/documents/"),
  upload: (files) => {
    const form = new FormData();
    files.forEach((f) => form.append("files", f));
    return request("/documents/upload", { method: "POST", form });
  },
  deleteDoc: (id) => request(`/documents/${id}`, { method: "DELETE" }),
  retryDoc: (id) => request(`/documents/${id}/retry`, { method: "POST" }),
  chats: () => request("/chats/"),
  createChat: (title) => request("/chats/", { method: "POST", body: { title } }),
  messages: (id) => request(`/chats/${id}`),
  ask: (id, question, document_ids) => request(`/chats/${id}/ask`, { method: "POST", body: { question, document_ids } }),
  deleteChat: (id) => request(`/chats/${id}`, { method: "DELETE" }),
};
