<script setup lang="ts">
import { refDebounced } from '@vueuse/core'
import type { Diagnosis } from '~/types/api'

// A diagnosis plus the text shown in the input in single mode,
// e.g. "I10 Essential (primary) hypertension".
export type DiagnosisItem = Diagnosis & { label: string }

defineProps<{
  // Pick several codes (shown as chips) instead of one
  multiple?: boolean
  placeholder?: string
}>()

const model = defineModel<DiagnosisItem[] | DiagnosisItem | undefined>()

const api = useApi()
const searchTerm = ref('')
const debouncedTerm = refDebounced(searchTerm, 200)

// Closed on Tab, so the list does not stay open over the next field
const open = ref(false)

const { data: diagnoses, status } = useAsyncData(
  'diagnosis-search',
  () => api<Diagnosis[]>('/diagnosis', { query: { search: debouncedTerm.value } }),
  { lazy: true, watch: [debouncedTerm], default: () => [] }
)

const items = computed<DiagnosisItem[]>(() => {
  return diagnoses.value.map(diagnosis => ({ ...diagnosis, label: `${diagnosis.code} ${diagnosis.description}` }))
})

// True while the typed term still waits for its results
const searching = computed(() => searchTerm.value !== debouncedTerm.value || status.value === 'pending')

// While searching, the list still shows the previous results, so Enter must
// not pick one of them. Capture runs before the menu's own Enter handler.
function blockEnterWhileSearching(event: KeyboardEvent) {
  if (searching.value) {
    event.preventDefault()
    event.stopPropagation()
  }
}
</script>

<template>
  <UInputMenu
    v-model="model"
    v-model:search-term="searchTerm"
    v-model:open="open"
    :items="items"
    :multiple="multiple"
    :label-key="multiple ? 'code' : 'label'"
    icon="i-lucide-search"
    :loading="status === 'pending'"
    :placeholder="placeholder"
    open-on-click
    ignore-filter
    class="w-full"
    @keydown.tab="open = false"
    @keydown.enter.capture="blockEnterWhileSearching"
  >
    <template #item-label="{ item }">
      <span class="block font-semibold text-highlighted">{{ item.code }}</span>
      <span class="block text-muted">{{ item.description }}</span>
    </template>

    <template #empty="{ searchTerm: term }">
      <template v-if="searching">
        Searching…
      </template>
      <template v-else-if="status === 'error'">
        Could not load codes. Try typing again.
      </template>
      <template v-else-if="term">
        No codes match "{{ term }}". Try a word, such as cough.
      </template>
      <template v-else>
        No codes found.
      </template>
    </template>
  </UInputMenu>
</template>
