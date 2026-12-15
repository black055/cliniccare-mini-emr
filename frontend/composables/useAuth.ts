import type { Doctor, LoginResponse } from '~/types/api'

// The API's tokens last 60 minutes, so the cookies expire at the same time.
const SESSION_SECONDS = 60 * 60

export function useAuth() {
  const config = useRuntimeConfig()
  const token = useCookie<string | null>('token', { maxAge: SESSION_SECONDS, sameSite: 'lax' })
  const doctor = useCookie<Doctor | null>('doctor', { maxAge: SESSION_SECONDS, sameSite: 'lax' })

  async function login(username: string, password: string) {
    const response = await $fetch<LoginResponse>('/auth/login', {
      baseURL: config.public.apiBase,
      method: 'POST',
      body: { username, password }
    })
    token.value = response.access_token
    doctor.value = response.doctor
  }

  async function logout() {
    token.value = null
    doctor.value = null
    await navigateTo('/login')
  }

  return { token, doctor, login, logout }
}
