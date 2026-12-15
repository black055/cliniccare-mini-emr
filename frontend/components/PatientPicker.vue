<script setup lang="ts">
import { refDebounced } from '@vueuse/core'
import type { Patient } from '~/types/api'

const patient = defineModel<Patient | undefined>()

const api = useApi()
const searchTerm = ref('')
const debouncedTerm = refDebounced(searchTerm, 200)
const menuOpen = ref(false)

const { data: patients, status } = useAsyncData(
  'patient-search',
  () => api<Patient[]>('/patients', { query: { search: debouncedTerm.value } }),
  { lazy: true, watch: [debouncedTerm], default: () => [] }
)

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

// "000002" or "MRN-000002" is a search for an MRN, not a new patient's name
const looksLikeMrn = computed(() => /^(mrn-?)?\d+$/i.test(searchTerm.value.trim()))

// The menu has closed, so put focus back in the search box after the modal
const menu = useTemplateRef('menu')
function focusSearch() {
  menu.value?.inputRef?.$el?.focus()
}

const modalOpen = ref(false)
const newPatientName = ref('')

function onCreate(name: string) {
  newPatientName.value = name
  menuOpen.value = false
  modalOpen.value = true
}
</script>

<template>
  <UInputMenu
    ref="menu"
    v-model="patient"
    v-model:search-term="searchTerm"
    v-model:open="menuOpen"
    :items="patients"
    label-key="name"
    :icon="patient ? 'i-lucide-user' : 'i-lucide-search'"
    :loading="status === 'pending'"
    placeholder="Search by name or MRN"
    ignore-filter
    :create-item="looksLikeMrn ? false : 'always'"
    class="w-full"
    @create="onCreate"
    @keydown.enter.capture="blockEnterWhileSearching"
  >
    <template #item-label="{ item }">
      <span class="block font-medium text-highlighted">{{ item.name }}</span>
      <span class="block text-muted">
        {{ item.mrn }} · {{ formatGender(item.gender) }}, born {{ formatDob(item.dob) }}, {{ formatAge(item.dob) }}
      </span>
    </template>

    <template #create-item-label="{ item }">
      <span class="flex items-center gap-1.5 font-medium text-highlighted">
        <UIcon name="i-lucide-user-plus" class="size-4 shrink-0 text-primary" />
        Add new patient "{{ item }}"
      </span>
    </template>

    <!-- Once a name is typed the menu always lists "Add new patient", so the empty
         slot below never shows. Show a failed search at the top of the menu instead. -->
    <template #content-top>
      <p v-if="status === 'error' && searchTerm" class="p-1.5 text-center text-sm text-error" role="alert">
        Could not load patients. Try typing again.
      </p>
    </template>

    <template #empty>
      <template v-if="searching">
        Searching…
      </template>
      <template v-else-if="status === 'error'">
        Could not load patients. Try typing again.
      </template>
      <template v-else-if="looksLikeMrn">
        No patient has this MRN.
      </template>
      <template v-else>
        No patients yet. Type a full name to add one.
      </template>
    </template>
  </UInputMenu>

  <NewPatientModal v-model:open="modalOpen" :name="newPatientName" @created="patient = $event" @after:leave="focusSearch" />
</template>
