<script setup lang="ts">
import type { DiagnosisItem } from '~/components/DiagnosisPicker.vue'
import type { Consultation, ConsultationPage } from '~/types/api'

useHead({ title: 'Search notes' })

const PAGE_SIZE = 20
const DIAGNOSIS_HELP = 'A note matches when it has any of the codes you pick.'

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
  runSearch(name, [...diagnoses.value])
}

// Puts the filters in the form and shows their results. With no filters
// left, the page goes back to its starting state.
function runSearch(patient: string, codes: DiagnosisItem[]) {
  patientName.value = patient
  diagnoses.value = codes
  formError.value = ''
  page.value = 1
  if (!patient && codes.length === 0) {
    searched.value = undefined
    return
  }
  searched.value = { patient, diagnoses: codes }
}

// The chip or button that was clicked is gone, so move focus to the form
const nameInput = useTemplateRef('nameInput')
function focusNameField() {
  nameInput.value?.inputRef?.focus()
}

function removePatientFilter() {
  runSearch('', searched.value?.diagnoses ?? [])
  focusNameField()
}

function removeCodeFilter(code: string) {
  const codes = searched.value?.diagnoses.filter(diagnosis => diagnosis.code !== code) ?? []
  runSearch(searched.value?.patient ?? '', codes)
  focusNameField()
}

function clearSearch() {
  runSearch('', [])
  focusNameField()
}

const resultText = computed(() => {
  if (status.value === 'pending') {
    return 'Searching…'
  }
  const total = data.value?.total ?? 0
  return `${total} ${total === 1 ? 'note' : 'notes'}`
})

const emptyText = computed(() => {
  const name = searched.value?.patient
  const codes = searchedCodes.value.join(' or ')
  if (name && codes) {
    return `No notes for patients matching "${name}" with ${codes}. Remove a filter above to see more.`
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

    <UCard class="mb-5" :ui="{ body: 'sm:p-5' }">
      <form class="flex flex-col gap-4 sm:flex-row sm:items-start" @submit.prevent="search">
        <UFormField label="Patient name or MRN" class="sm:w-64">
          <UInput
            ref="nameInput"
            v-model="patientName"
            icon="i-lucide-user"
            placeholder="For example Tan or 000002"
            autofocus
            class="w-full"
          />
        </UFormField>

        <UFormField label="Diagnosis codes" class="sm:flex-1" :ui="{ labelWrapper: 'justify-start gap-1' }">
          <template #hint>
            <UTooltip :text="DIAGNOSIS_HELP">
              <UButton icon="i-lucide-circle-help" :aria-label="DIAGNOSIS_HELP" color="neutral" variant="link" size="xs" class="p-0" />
            </UTooltip>
          </template>
          <DiagnosisPicker v-model="diagnoses" multiple placeholder="Type a code or a word, for example I10" />
        </UFormField>

        <!-- sm:mt-6 lines the button up with the inputs, below their labels -->
        <UButton type="submit" label="Search" icon="i-lucide-search" class="justify-center sm:mt-6" />
      </form>

      <p v-if="formError" class="mt-3 text-sm text-error" role="alert">
        {{ formError }}
      </p>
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
      <!-- The filters in use. Each one can be removed on its own. -->
      <div class="mb-3 flex flex-wrap items-center gap-2 text-sm">
        <span class="mr-1 font-semibold text-highlighted" aria-live="polite">{{ resultText }}</span>
        <UButton
          v-if="searched.patient"
          :label="`Patient: ${searched.patient}`"
          :aria-label="`Remove filter patient ${searched.patient}`"
          class="max-w-full"
          trailing-icon="i-lucide-x"
          color="neutral"
          variant="subtle"
          size="sm"
          @click="removePatientFilter"
        />
        <UButton
          v-for="code in searchedCodes"
          :key="code"
          :label="code"
          :aria-label="`Remove filter ${code}`"
          trailing-icon="i-lucide-x"
          variant="subtle"
          size="sm"
          @click="removeCodeFilter(code)"
        />
        <UButton label="Clear all" color="neutral" variant="link" size="sm" @click="clearSearch" />
      </div>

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
