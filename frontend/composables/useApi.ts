// $fetch for the backend API: adds the base URL.
//
//   const api = useApi()
//   const patients = await api<Patient[]>('/patients', { query: { search: 'tan' } })
export function useApi() {
  const config = useRuntimeConfig()

  return $fetch.create({
    baseURL: config.public.apiBase
  })
}
