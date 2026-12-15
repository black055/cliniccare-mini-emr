<script setup lang="ts">
useHead({
  titleTemplate: title => (title ? `${title} · ClinicCare` : 'ClinicCare'),
  htmlAttrs: { lang: 'en' }
})
</script>

<template>
  <UApp>
    <NuxtLayout>
      <NuxtPage />
    </NuxtLayout>
  </UApp>
</template>
