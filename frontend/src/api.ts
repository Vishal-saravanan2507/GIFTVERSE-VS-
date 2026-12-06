export const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function api<T>(path:string, options?:RequestInit):Promise<T> {
  const res=await fetch(`${API}${path}`,{headers:{"Content-Type":"application/json"},...options});
  if(!res.ok) throw new Error(`Request failed: ${res.status}`);
  return res.json();
}
