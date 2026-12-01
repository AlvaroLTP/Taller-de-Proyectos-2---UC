import { supabase } from './supabase';
import type { User, UserRole } from '@/types';

interface ProfileRow {
  id: string;
  name: string;
  role: UserRole;
  driver_id: string | null;
  avatar_initials: string;
}

const profileReads = new Map<string, Promise<User | null>>();

async function loadProfile(user: { id: string; email?: string }, token: string): Promise<User | null> {
  const key = `${user.id}:${token}`;
  let pending = profileReads.get(key);
  if (!pending) {
    pending = (async () => {
      const { data, error } = await supabase.from('profiles').select('id,name,role,driver_id,avatar_initials').eq('id', user.id).maybeSingle();
      if (error) throw error;
      if (!data) return null;
      const p = data as ProfileRow;
      if (!['admin', 'operator', 'driver'].includes(p.role) || (p.role === 'driver' && !p.driver_id)) {
        throw new Error('Perfil no encontrado o no autorizado. Contacte al administrador.');
      }
      return { id: p.id, name: p.name, email: user.email || '', role: p.role, driverId: p.driver_id || undefined, avatarInitials: p.avatar_initials };
    })();
    profileReads.set(key, pending);
  }
  try { return await pending; }
  finally { if (profileReads.get(key) === pending) profileReads.delete(key); }
}

export const authService = {
  async signIn(email: string, password: string): Promise<User> {
    const { data, error } = await supabase.auth.signInWithPassword({ email, password });
    if (error) throw error;
    if (!data.user) throw new Error('No se pudo iniciar sesión');

    const profile = await loadProfile(data.user, data.session?.access_token || '');
    if (!profile) throw new Error('Perfil no encontrado. Contacte al administrador.');
    return profile;
  },

  async signOut(): Promise<void> {
    profileReads.clear();
    const { error } = await supabase.auth.signOut();
    if (error) throw error;
  },

  async getCurrentUser(): Promise<User | null> {
    const {
      data: { session },
    } = await supabase.auth.getSession();
    if (!session?.user) return null;

    try { return await loadProfile(session.user, session.access_token); }
    catch { return null; }
  },
};
