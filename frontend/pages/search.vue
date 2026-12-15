<script setup lang="ts">
import type { TabsItem } from '@nuxt/ui'
import type { DiagnosisItem } from '~/components/DiagnosisPicker.vue'
import type { Consultation, ConsultationPage } from '~/types/api'

useHead({ title: 'Search notes' })

const PAGE_SIZE = 20

const api = useApi()

const modes: TabsItem[] = [
  { label: 'Patient name or MRN', value: 'patient', icon: 'i-lucide-user' },
  { label: 'Diagnosis code', value: 'diagnosis', icon: 'i-lucide-list' }
]
const mode = ref<'patient' | 'diagnosis'>('patient')
const patientName = ref('')
const diagnosis = ref<DiagnosisItem>()

// The search the results on screen belong to: a patient name or a diagnosis.
// It only changes when the doctor runs a search, not while they type.
const searched = ref<{ patient?: string, diagnosis?: DiagnosisItem }>()
const page = ref(1)

const { data, status, refresh } = useAsyncData(
  'consultation-search',
  () => api<ConsultationPage>('/consultation', {
    query: {
      // Query values left undefined are not sent
      patient: searched.value?.patient,
      diagnosis: searched.value?.diagnosis?.code,
      page: page.value,
      page_size: PAGE_SIZE
    }
  }),
  { lazy: true, immediate: false, watch: [searched, page] }
)

function search() {
  const name = patientName.value.trim()
  if (mode.value === 'patient' && name) {
    searched.value = { patient: name }
  } else if (mode.value === 'diagnosis' && diagnosis.value) {
    searched.value = { diagnosis: diagnosis.value }
  } else {
    return
  }
  page.value = 1
}

const emptyText = computed(() => {
  if (searched.value?.diagnosis) {
    return `No notes with ${searched.value.diagnosis.code} yet. Try another code or search by patient name.`
  }
  return `No notes match "${searched.value?.patient}". Check the spelling or search by diagnosis code.`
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
    <div class="mb-5">
      <h1 class="text-2xl font-bold text-highlighted">
        Search notes
      </h1>
      <p class="mt-1 text-sm text-muted">
        Find notes by patient name or MRN, or by diagnosis code.
      </p>
    </div>

    <form class="mb-4 flex flex-wrap items-center gap-3" @submit.prevent="search">
      <UTabs v-model="mode" :items="modes" :content="false" class="w-full sm:w-auto" />

      <div class="min-w-0 flex-1 basis-56">
        <UInput
          v-if="mode === 'patient'"
          v-model="patientName"
          icon="i-lucide-search"
          placeholder="Patient name or MRN"
          aria-label="Patient name or MRN"
          autofocus
          class="w-full"
        />
        <!-- Picking a code is a deliberate choice, so it runs the search straight away. -->
        <DiagnosisPicker
          v-else
          v-model="diagnosis"
          placeholder="Diagnosis code or word"
          aria-label="Diagnosis code"
          @update:model-value="search"
        />
      </div>

      <UButton type="submit" label="Search" />
    </form>

    <p v-if="status === 'idle'" class="text-sm text-muted">
      Type a name and press Enter, or switch to Diagnosis code and pick a code.
    </p>

    <UAlert
      v-else-if="status === 'error'"
      title="Search failed."
      description="The server did not respond. Your search is kept. Try again."
      icon="i-lucide-circle-alert"
      color="error"
      variant="subtle"
      orientation="horizontal"
      role="alert"
      :actions="[{ label: 'Try again', icon: 'i-lucide-refresh-cw', color: 'error', variant: 'outline', onClick: () => refresh() }]"
    />

    <template v-else>
      <p v-if="data?.total" class="mb-3 flex flex-wrap items-center gap-1.5 text-sm">
        <span class="font-semibold text-highlighted">{{ data.total }} {{ data.total === 1 ? 'note' : 'notes' }}</span>
        <template v-if="searched?.diagnosis">
          with
          <UBadge :label="searched.diagnosis.code" variant="subtle" />
          {{ searched.diagnosis.description }}
        </template>
        <template v-else>
          for patients matching "{{ searched?.patient }}"
        </template>
      </p>

      <ConsultationTable
        v-model:page="page"
        :consultations="data?.items ?? []"
        :total="data?.total ?? 0"
        :page-size="PAGE_SIZE"
        :loading="status === 'pending'"
        :empty="emptyText"
        :highlight-code="searched?.diagnosis?.code"
        @open="openNote"
      />
    </template>

    <ConsultationSlideover />
  </div>
</template>
