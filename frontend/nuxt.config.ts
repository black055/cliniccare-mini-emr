export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  ssr: false,
  modules: ['@nuxt/ui'],
  css: ['~/assets/css/main.css'],
  runtimeConfig: {
    public: {
      // Overridden by NUXT_PUBLIC_API_BASE
      apiBase: 'http://localhost:8000'
    }
  },
  devServer: {
    port: 3000
  },
  vite: {
    optimizeDeps: {
      // Pre-bundled up front, so the dev server does not reload the page
      // the first time a page that imports them is opened.
      include: ['zod', '@vueuse/core']
    }
  }
})
