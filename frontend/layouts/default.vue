<script setup lang="ts">
const colorMode = useColorMode()

const isDark = computed(() => colorMode.value === 'dark')

function toggleColorMode() {
  colorMode.preference = isDark.value ? 'light' : 'dark'
}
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
