<script setup lang="ts">
import { FetchError } from 'ofetch'
import type { Consultation } from '~/types/api'

const route = useRoute()
const router = useRouter()
const api = useApi()

// The open note's id is in the URL, e.g. /consultations?consultationId=12,
// so a link to the page opens the same note again.
const consultationId = computed(() => route.query.consultationId?.toString())

const open = computed({
  get: () => Boolean(consultationId.value),
  set: (isOpen) => {
    if (!isOpen) {
      router.replace({ query: { ...route.query, consultationId: undefined } })
    }
  }
})

const consultation = ref<Consultation>()
const status = ref<'pending' | 'success' | 'not-found' | 'error'>('pending')

async function loadNote(id: string) {
  status.value = 'pending'
  consultation.value = undefined
  try {
    const note = await api<Consultation>(`/consultation/${id}`)
    // Another note may have been opened while this one was loading
    if (id === consultationId.value) {
      consultation.value = note
      status.value = 'success'
    }
  }
  catch (error) {
    if (id !== consultationId.value) {
      return // a newer note is open now
    }
    // 404: no note with this id. 422: the id in the link is not a number.
    const notFound = error instanceof FetchError && (error.status === 404 || error.status === 422)
    status.value = notFound ? 'not-found' : 'error'
  }
}

// When the id leaves the URL, the last note stays, so the panel does not
// go blank while it slides closed.
watch(consultationId, (id) => {
  if (id) {
    loadNote(id)
  }
}, { immediate: true })

// USlideover does not move focus back when it closes, so return it to the
// row or button that opened the note, and keyboard users keep their place.
let opener: HTMLElement | null = null
watch(open, (isOpen) => {
  if (isOpen) {
    opener = document.activeElement as HTMLElement | null
  }
})

function returnFocus() {
  opener?.focus()
}

// "MRN-000002 · Female, 34 years, born 12 Mar 1992"
const patientSummary = computed(() => {
  const patient = consultation.value?.patient
  if (patient) {
    return `${patient.mrn} · ${formatGender(patient.gender)}, ${formatAge(patient.dob)}, born ${formatDob(patient.dob)}`
  }
  return status.value === 'pending' ? 'Loading the note.' : 'No note to show.'
})
</script>

<template>
  <USlideover
    v-model:open="open"
    :title="consultation?.patient.name ?? 'Consultation'"
    :description="patientSummary"
    :ui="{ content: 'max-w-xl' }"
    @after:leave="returnFocus"
  >
    <template #body>
      <div v-if="status === 'pending'" class="flex flex-col gap-3" aria-busy="true">
        <USkeleton class="h-10 w-full" />
        <USkeleton class="h-6 w-3/4" />
        <USkeleton class="h-24 w-full" />
      </div>

      <UAlert
        v-else-if="status === 'not-found'"
        title="This note was not found."
        description="The link may be wrong. Close this panel and pick the note from the list."
        icon="i-lucide-file-question"
        color="neutral"
        variant="subtle"
      />

      <UAlert
        v-else-if="status === 'error'"
        title="Could not load this note."
        description="The server did not respond. Check your connection, then try again."
        icon="i-lucide-circle-alert"
        color="error"
        variant="subtle"
        role="alert"
        :actions="[{ label: 'Try again', icon: 'i-lucide-refresh-cw', color: 'error', variant: 'outline', onClick: () => loadNote(consultationId ?? '') }]"
      />

      <div v-else-if="consultation" class="text-sm">
        <dl class="mb-5 grid grid-cols-2 gap-4">
          <div>
            <dt class="text-muted">
              Date and time
            </dt>
            <dd class="mt-0.5 font-medium text-highlighted tabular-nums">
              {{ formatDateTime(consultation.consulted_at) }}
            </dd>
          </div>
          <div>
            <dt class="text-muted">
              Doctor
            </dt>
            <dd class="mt-0.5 font-medium text-highlighted">
              {{ consultation.doctor.full_name }}
            </dd>
          </div>
        </dl>

        <h3 class="mb-2 font-semibold text-highlighted">
          Diagnoses
        </h3>
        <ul class="mb-5 flex flex-col gap-2">
          <li v-for="diagnosis in consultation.diagnoses" :key="diagnosis.code" class="flex items-baseline gap-2.5">
            <UBadge :label="diagnosis.code" color="neutral" variant="subtle" class="shrink-0" />
            <span>{{ diagnosis.description }}</span>
          </li>
        </ul>

        <h3 class="mb-2 font-semibold text-highlighted">
          Note
        </h3>
        <!-- pre-line keeps the line breaks the doctor typed -->
        <p class="max-w-prose leading-relaxed whitespace-pre-line wrap-anywhere text-highlighted">{{ consultation.notes }}</p>
      </div>
    </template>
  </USlideover>
</template>
