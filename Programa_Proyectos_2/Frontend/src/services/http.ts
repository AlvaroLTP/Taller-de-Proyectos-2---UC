import { supabase } from './supabase';

export class ApiError extends Error {
  constructor(message: string, public readonly status: number) {
    super(message);
    this.name = 'ApiError';
  }
}

export const apiBaseUrl = (import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1').replace(/\/$/, '');

// In-flight reads only: no persistent data cache and no sharing across sessions.
const reads = new Map<string, Promise<unknown>>();
let readGeneration = 0;

export function clearPendingReads() {
  readGeneration++;
  reads.clear();
}

export async function request<T = unknown>(path: string, method = 'GET', body?: unknown, responseType: 'json' | 'text' = 'json'): Promise<T> {
  const { data, error } = await supabase.auth.getSession();
  if (error) throw error;
  if (!data.session?.access_token) throw new ApiError('Inicie sesión para continuar.', 401);
  const token = data.session.access_token;
  const isRead = method === 'GET';
  if (!isRead) readGeneration++;
  const key = `${token}:${readGeneration}:${responseType}:${path}`;
  const existing = isRead ? reads.get(key) : undefined;
  if (existing) return existing as Promise<T>;
  const pending = performRequest<T>(path, method, body, responseType, token);
  if (isRead) reads.set(key, pending);
  try { return await pending; }
  finally {
    if (isRead && reads.get(key) === pending) reads.delete(key);
    if (!isRead) readGeneration++;
  }
}

async function performRequest<T>(path: string, method: string, body: unknown, responseType: 'json' | 'text', token: string): Promise<T> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 60000);
  try {
    const response = await fetch(`${apiBaseUrl}${path}`, {
      method,
      headers: {
        Authorization: `Bearer ${token}`,
        ...(body === undefined ? {} : { 'Content-Type': 'application/json' }),
      },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: controller.signal,
    });
    const payload = response.status === 204 ? null : response.ok && responseType === 'text' ? await response.text() : await response.json();
    if (!response.ok) {
      const detail = payload?.detail;
      const message = typeof detail === 'string' ? detail
        : Array.isArray(detail) ? detail.map((item: { msg: string }) => item.msg).join('; ')
        : `La API respondió con error ${response.status}.`;
      throw new ApiError(message, response.status);
    }
    return payload as T;
  } catch (error) {
    if (error instanceof ApiError) throw error;
    if (controller.signal.aborted) throw new Error('La API tardó demasiado en responder. Intente nuevamente.');
    if (error instanceof TypeError) throw new Error('No se pudo conectar con la API. Compruebe que el backend esté iniciado.');
    throw error;
  } finally {
    clearTimeout(timeout);
  }
}
