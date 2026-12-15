<script setup lang="ts">
import type { TableColumn, TableRow } from '@nuxt/ui'
import type { Consultation } from '~/types/api'

const props = defineProps<{
  consultations: Consultation[]
  total: number
  pageSize: number
  loading: boolean
  empty: string
  // Diagnosis codes to show in the primary colour, e.g. the ones searched for
  highlightCodes?: string[]
}>()

const page = defineModel<number>('page', { required: true })

const emit = defineEmits<{
  open: [consultation: Consultation]
}>()

const columns: TableColumn<Consultation>[] = [
  { id: 'date', header: 'Date', meta: { class: { th: 'w-32' } } },
  { id: 'patient', header: 'Patient', meta: { class: { th: 'w-64', td: 'whitespace-normal' } } },
  { id: 'diagnoses', header: 'Diagnoses', meta: { class: { th: 'w-52' } } },
  { id: 'note', header: 'Note', meta: { class: { td: 'text-default' } } },
  { id: 'doctor', header: 'Doctor', meta: { class: { th: 'w-40', td: 'text-default whitespace-normal' } } }
]

// On the first load there are no rows yet, so empty rows filled with
// skeletons keep the table's shape. Later loads keep the old rows on screen.
const showSkeleton = computed(() => props.loading && props.consultations.length === 0)
const rows = computed(() => {
  return showSkeleton.value ? Array.from({ length: 5 }, () => ({}) as Consultation) : props.consultations
})

const firstShown = computed(() => (page.value - 1) * props.pageSize + 1)
const lastShown = computed(() => Math.min(page.value * props.pageSize, props.total))

function onSelect(row: TableRow<Consultation>) {
  if (!showSkeleton.value) {
    emit('open', row.original)
  }
}

// With @select, UTable makes each row focusable but does nothing on Enter,
// so Enter on a focused row clicks it, which runs onSelect. preventDefault
// stops the same key press from also pressing the close button of the
// slideover that has just opened and taken focus.
function onKeydown(event: KeyboardEvent) {
  const row = event.target as HTMLElement
  if (event.key === 'Enter' && row.tagName === 'TR') {
    event.preventDefault()
    row.click()
  }
}
</script>

<template>
  <UCard :ui="{ body: 'p-0 sm:p-0', footer: 'border-accented' }">
    <UTable
      :data="rows"
      :columns="columns"
      :empty="empty"
      :loading="loading"
      :aria-busy="loading"
      :ui="{ base: 'w-full min-w-4xl table-fixed', thead: 'bg-elevated/50', td: 'py-3 align-top' }"
      @select="onSelect"
      @keydown="onKeydown"
    >
      <template #date-cell="{ row }">
        <template v-if="showSkeleton">
          <USkeleton class="h-4 w-20" />
          <USkeleton class="mt-2 h-4 w-10" />
        </template>
        <div v-else class="tabular-nums">
          <div class="font-medium text-highlighted">
            {{ formatDate(row.original.consulted_at) }}
          </div>
          <div class="text-muted">
            {{ formatTime(row.original.consulted_at) }}
          </div>
        </div>
      </template>

      <template #patient-cell="{ row }">
        <template v-if="showSkeleton">
          <USkeleton class="h-4 w-36" />
          <USkeleton class="mt-2 h-4 w-24" />
        </template>
        <template v-else>
          <UButton
            :label="row.original.patient.name"
            color="neutral"
            variant="link"
            class="p-0 text-left font-medium text-highlighted hover:underline"
            @click="emit('open', row.original)"
          />
          <div class="text-muted">
            {{ row.original.patient.mrn }} · {{ formatGender(row.original.patient.gender) }}, {{ formatAge(row.original.patient.dob) }}
          </div>
        </template>
      </template>

      <template #diagnoses-cell="{ row }">
        <div v-if="showSkeleton" class="flex gap-1">
          <USkeleton class="h-5 w-12" />
          <USkeleton class="h-5 w-12" />
        </div>
        <div v-else class="flex flex-wrap gap-1">
          <UTooltip v-for="diagnosis in row.original.diagnoses" :key="diagnosis.code" :text="diagnosis.description">
            <UBadge
              :label="diagnosis.code"
              :color="highlightCodes?.includes(diagnosis.code) ? 'primary' : 'neutral'"
              variant="subtle"
            />
          </UTooltip>
        </div>
      </template>

      <template #note-cell="{ row }">
        <USkeleton v-if="showSkeleton" class="h-4 w-full max-w-72" />
        <p v-else class="line-clamp-2 whitespace-normal">
          {{ row.original.notes }}
        </p>
      </template>

      <template #doctor-cell="{ row }">
        <USkeleton v-if="showSkeleton" class="h-4 w-28" />
        <template v-else>
          {{ row.original.doctor.full_name }}
        </template>
      </template>
    </UTable>

    <template v-if="total > 0" #footer>
      <div class="flex flex-wrap items-center justify-between gap-4">
        <p class="text-sm text-muted tabular-nums">
          <template v-if="total > pageSize">
            Showing {{ firstShown }} to {{ lastShown }} of {{ total }} notes.
          </template>
          <template v-else>
            Showing {{ total }} of {{ total }} {{ total === 1 ? 'note' : 'notes' }}.
          </template>
        </p>
        <UPagination
          v-if="total > pageSize"
          v-model:page="page"
          :total="total"
          :items-per-page="pageSize"
        />
      </div>
    </template>
  </UCard>
</template>
