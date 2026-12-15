<script setup lang="ts">
import type { NavigationMenuItem } from '@nuxt/ui'

const { doctor, logout } = useAuth()
const colorMode = useColorMode()

const navItems: NavigationMenuItem[] = [
  // exact: otherwise this item would also be active on /consultations/new
  { label: 'Consultations', icon: 'i-lucide-list', to: '/consultations', exact: true },
  { label: 'New consultation', icon: 'i-lucide-file-plus', to: '/consultations/new' },
  { label: 'Search', icon: 'i-lucide-search', to: '/search' }
]

const isDark = computed(() => colorMode.value === 'dark')

function toggleColorMode() {
  colorMode.preference = isDark.value ? 'light' : 'dark'
}

// "Dr. Lim Mei Ling" -> "LM"
const initials = computed(() => {
  const words = (doctor.value?.full_name ?? '').replace(/^Dr\.?\s*/, '').split(' ')
  return words.slice(0, 2).map(word => word.charAt(0)).join('')
})
</script>

<template>
  <div class="min-h-dvh bg-(--page-bg)">
    <header class="border-b border-default bg-default">
      <UContainer class="flex flex-wrap items-center gap-x-8 py-3 lg:h-16 lg:flex-nowrap lg:py-0">
        <NuxtLink to="/consultations" class="flex items-center gap-2 font-bold text-highlighted">
          <UIcon name="i-lucide-stethoscope" class="size-5.5 text-primary" />
          ClinicCare
        </NuxtLink>

        <UNavigationMenu
          :items="navItems"
          highlight
          :ui="{ linkLeadingIcon: 'hidden sm:block' }"
          class="order-last -mx-2.5 w-full overflow-x-auto lg:order-none lg:mx-0 lg:w-auto"
        />

        <div class="ms-auto flex items-center gap-2">
          <UButton
            :icon="isDark ? 'i-lucide-sun' : 'i-lucide-moon'"
            color="neutral"
            variant="ghost"
            :aria-label="isDark ? 'Switch to light mode' : 'Switch to dark mode'"
            @click="toggleColorMode"
          />
          <UAvatar :text="initials" :alt="doctor?.full_name" />
          <span class="hidden text-sm font-medium text-highlighted sm:inline">{{ doctor?.full_name }}</span>
          <UButton icon="i-lucide-log-out" color="neutral" variant="ghost" aria-label="Log out" @click="logout">
            <span class="hidden sm:inline">Log out</span>
          </UButton>
        </div>
      </UContainer>
    </header>

    <main>
      <UContainer class="py-7">
        <slot />
      </UContainer>
    </main>
  </div>
</template>
