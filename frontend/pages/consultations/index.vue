<script setup lang="ts">
import type { Consultation, ConsultationPage } from '~/types/api'

useHead({ title: 'Consultations' })

const PAGE_SIZE = 20

const api = useApi()
const page = ref(1)

const { data, status, refresh } = useAsyncData(
  'consultations',
  () => api<ConsultationPage>('/consultation', { query: { page: page.value, page_size: PAGE_SIZE } }),
  { lazy: true, watch: [page] }
)

const subtitle = computed(() => {
  if (data.value) {
    const total = data.value.total
    if (total === 0) {
      return 'No notes yet.'
    }
    return `${total} ${total === 1 ? 'note' : 'notes'} from all doctors, newest first.`
  }
  return status.value === 'pending' ? 'Loading notes' : ''
})

const route = useRoute()
const router = useRouter()

// Puts the note's id in the URL; ConsultationSlideover opens it from there.
function openNote(consultation: Consultation) {
  router.replace({ query: { ...route.query, consultationId: consultation.id } })
}
</script>

<template>
  <div>
    <div class="mb-5 flex items-start justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-highlighted">
          Consultations
        </h1>
        <p class="mt-1 text-sm text-muted">
          {{ subtitle }}
        </p>
      </div>
      <UButton label="New consultation" icon="i-lucide-plus" to="/consultations/new" />
    </div>

    <UAlert
      v-if="status === 'error'"
      title="Could not load consultations."
      description="The server did not respond. Check your connection, then try again."
      icon="i-lucide-circle-alert"
      color="error"
      variant="subtle"
      orientation="horizontal"
      role="alert"
      :actions="[{ label: 'Try again', icon: 'i-lucide-refresh-cw', color: 'error', variant: 'outline', onClick: () => refresh() }]"
    />

    <ConsultationTable
      v-else
      v-model:page="page"
      :consultations="data?.items ?? []"
      :total="data?.total ?? 0"
      :page-size="PAGE_SIZE"
      :loading="status === 'pending'"
      empty="No consultations yet. Use New consultation to add the first one."
      @open="openNote"
    />

    <ConsultationSlideover />
  </div>
</template>
