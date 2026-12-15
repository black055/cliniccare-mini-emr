<script setup lang="ts">
const { doctor, logout } = useAuth()
const colorMode = useColorMode()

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
  <div class="min-h-dvh">
    <header class="border-b border-default bg-default">
      <UContainer class="flex flex-wrap items-center gap-x-8 py-3 lg:h-16 lg:flex-nowrap lg:py-0">
        <NuxtLink to="/" class="flex items-center gap-2 font-bold text-highlighted">
          <UIcon name="i-lucide-stethoscope" class="size-5.5 text-primary" />
          ClinicCare
        </NuxtLink>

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
