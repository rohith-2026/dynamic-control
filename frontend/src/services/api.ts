export class APIError extends Error { constructor(public status:number, message:string) { super(message) } }
export async function api<T>(path:string, body?:unknown, method?:'GET'|'POST'|'DELETE',signal?:AbortSignal):Promise<T> {
  const response = await fetch('/api/'+path, {method:method??(body===undefined?'GET':'POST'), credentials:'same-origin',signal,
    headers:body===undefined?{}:{'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body)})
  if(!response.ok) {
    const data = await response.json().catch(()=>({detail:'Connection failed'}))
    throw new APIError(response.status,typeof data.detail==='string'?data.detail:`Request failed (${response.status})`)
  }
  return response.json() as Promise<T>
}
