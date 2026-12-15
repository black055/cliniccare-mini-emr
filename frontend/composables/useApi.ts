import type { ApiError } from '~/types/api'

// Several requests can fail together when the session ends. The first one
// shows the message and logs out; the others are ignored.
let loggingOut = false

// $fetch for the backend API: adds the base URL and the doctor's token, and
// sends the doctor back to the login page when the token is rejected.
//
//   const api = useApi()
//   const patients = await api<Patient[]>('/patients', { query: { search: 'tan' } })
export function useApi() {
  const nuxtApp = useNuxtApp()
  const config = useRuntimeConfig()
  const toast = useToast()
  const { token, logout } = useAuth()

  return $fetch.create({
    baseURL: config.public.apiBase,
    onRequest({ options }) {
      if (token.value) {
        options.headers.set('Authorization', `Bearer ${token.value}`)
      }
    },
    async onResponseError({ response }) {
      if (response.status === 401 && !loggingOut) {
        loggingOut = true
        const body = response._data as ApiError | undefined
        toast.add({
          title: body?.detail ?? 'Please log in again.',
          icon: 'i-lucide-lock',
          color: 'neutral'
        })
        // Hooks run outside the component, so navigateTo needs the Nuxt context.
        await nuxtApp.runWithContext(() => logout())
        loggingOut = false
      }
    }
  })
}
