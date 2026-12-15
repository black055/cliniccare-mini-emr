<script setup lang="ts">
import type { DiagnosisItem } from '~/components/DiagnosisPicker.vue'
import type { Consultation, ConsultationPage } from '~/types/api'

useHead({ title: 'Search notes' })

const PAGE_SIZE = 20

const api = useApi()

const patientName = ref('')
const diagnoses = ref<DiagnosisItem[]>([])
const formError = ref('')

// The search the results on screen belong to. It only changes when the
// doctor presses Search, not while they type or pick codes.
const searched = ref<{ patient: string, diagnoses: DiagnosisItem[] }>()
const page = ref(1)

const searchedCodes = computed(() => searched.value?.diagnoses.map(diagnosis => diagnosis.code) ?? [])

const { data, status, refresh } = useAsyncData(
  'consultation-search',
  async () => {
    // Nothing searched yet, or the form was cleared
    if (!searched.value) {
      return null
    }
    return api<ConsultationPage>('/consultation', {
      query: {
        patient: searched.value.patient,
        // Several codes are sent as diagnosis=I10&diagnosis=E11.9
        diagnosis: searchedCodes.value,
        page: page.value,
        page_size: PAGE_SIZE
      }
    })
  },
  { lazy: true, immediate: false, watch: [searched, page] }
)

function search() {
  const name = patientName.value.trim()
  if (!name && diagnoses.value.length === 0) {
    formError.value = 'Enter a patient name or MRN, pick a diagnosis code, or both.'
    return
  }
  formError.value = ''
  searched.value = { patient: name, diagnoses: [...diagnoses.value] }
  page.value = 1
}

function clearSearch() {
  patientName.value = ''
  diagnoses.value = []
  formError.value = ''
  searched.value = undefined
  page.value = 1
}

const canClear = computed(() => patientName.value !== '' || diagnoses.value.length > 0 || searched.value !== undefined)

const emptyText = computed(() => {
  const name = searched.value?.patient
  const codes = searchedCodes.value.join(' or ')
  if (name && codes) {
    return `No notes for patients matching "${name}" with ${codes}. Remove one of the filters to see more.`
  }
  if (name) {
    return `No notes match "${name}". Check the spelling.`
  }
  return `No notes with ${codes} yet. Try another code.`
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
        Find notes by patient name or MRN, by diagnosis codes, or by both.
      </p>
    </div>

    <UCard class="mb-5" :ui="{ body: 'sm:p-6' }">
      <form class="grid items-start gap-4 sm:grid-cols-2" @submit.prevent="search">
        <UFormField label="Patient name or MRN">
          <UInput
            v-model="patientName"
            icon="i-lucide-user"
            placeholder="For example Tan or 000002"
            autofocus
            class="w-full"
          />
        </UFormField>

        <UFormField label="Diagnosis codes" help="A note matches when it has any of the codes you pick.">
          <DiagnosisPicker v-model="diagnoses" multiple placeholder="Type a code or a word, for example I10" />
        </UFormField>

        <div class="flex flex-wrap items-center gap-2 sm:col-span-2">
          <UButton type="submit" label="Search" icon="i-lucide-search" />
          <UButton v-if="canClear" label="Clear" color="neutral" variant="ghost" @click="clearSearch" />
          <p v-if="formError" class="text-sm text-error" role="alert">
            {{ formError }}
          </p>
        </div>
      </form>
    </UCard>

    <p v-if="!searched" class="text-sm text-muted">
      Matching notes show here.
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
        <template v-if="searched.patient">
          for patients matching "{{ searched.patient }}"
        </template>
        <template v-if="searchedCodes.length">
          {{ searchedCodes.length === 1 ? 'with' : 'with any of' }}
          <UBadge v-for="code in searchedCodes" :key="code" :label="code" variant="subtle" />
        </template>
      </p>

      <ConsultationTable
        v-model:page="page"
        :consultations="data?.items ?? []"
        :total="data?.total ?? 0"
        :page-size="PAGE_SIZE"
        :loading="status === 'pending'"
        :empty="emptyText"
        :highlight-codes="searchedCodes"
        @open="openNote"
      />
    </template>

    <ConsultationSlideover />
  </div>
</template>
