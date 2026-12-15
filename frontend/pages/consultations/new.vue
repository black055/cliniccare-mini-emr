<script setup lang="ts">
import type { FormErrorEvent, FormErrorWithId, FormSubmitEvent } from '@nuxt/ui'
import { FetchError } from 'ofetch'
import * as z from 'zod'
import type { DiagnosisItem } from '~/components/DiagnosisPicker.vue'
import type { ApiError, Consultation, Patient } from '~/types/api'

useHead({ title: 'New consultation' })

const NOTES_MAX = 5000

const api = useApi()
const toast = useToast()
const form = useTemplateRef('form')

// UForm writes the parsed values back into state on submit, so looseObject
// is used to keep the fields the schema does not list (name, description...).
const schema = z.object({
  patient: z.looseObject({ id: z.number() }, { error: 'Choose a patient.' }),
  consulted_at: z.string()
    .min(1, 'Enter the date and time.')
    .refine(value => new Date(value) <= new Date(), 'The date and time cannot be in the future.'),
  diagnoses: z.array(z.looseObject({ code: z.string() }))
    .min(1, 'Add at least one diagnosis.')
    .max(20, 'Select at most 20 diagnosis codes.'),
  notes: z.string()
    .trim()
    .min(1, 'Write a note.')
    .max(NOTES_MAX, `Notes must be at most ${NOTES_MAX} characters.`)
})

const state = reactive({
  patient: undefined as Patient | undefined,
  consulted_at: toDateTimeInputValue(new Date()),
  diagnoses: [] as DiagnosisItem[],
  notes: ''
})

const saving = ref(false)
const saveError = ref('')

// "MRN-000002 · Female, born 12 Mar 1992", shown beside the Patient label
const patientHint = computed(() => {
  return state.patient ? `${state.patient.mrn} · ${formatGender(state.patient.gender)}, born ${formatDob(state.patient.dob)}` : undefined
})

// The API names two fields differently from this form.
const FORM_FIELD_FOR_API_FIELD: Record<string, string> = {
  patient_id: 'patient',
  diagnosis_codes: 'diagnoses'
}

async function onSubmit(event: FormSubmitEvent<z.output<typeof schema>>) {
  saving.value = true
  saveError.value = ''

  let saved: Consultation
  try {
    saved = await api<Consultation>('/consultation', {
      method: 'POST',
      body: {
        patient_id: event.data.patient.id,
        // The input holds local time; toISOString() sends the same moment in UTC.
        consulted_at: new Date(event.data.consulted_at).toISOString(),
        diagnosis_codes: event.data.diagnoses.map(diagnosis => diagnosis.code),
        notes: event.data.notes
      }
    })
  } catch (error) {
    saving.value = false
    await showSaveError(error)
    return
  }

  toast.add({
    title: 'Consultation saved',
    description: `${saved.patient.name}, ${formatDateTime(saved.consulted_at)}.`,
    icon: 'i-lucide-circle-check',
    color: 'success'
  })
  await navigateTo('/consultations')
}

async function showSaveError(error: unknown) {
  const body = error instanceof FetchError ? (error.data as ApiError | undefined) : undefined
  if (body?.errors) {
    form.value?.setErrors(body.errors.map(e => ({ name: FORM_FIELD_FOR_API_FIELD[e.field] ?? e.field, message: e.message })))
    // Wait for the fields to be enabled again before moving focus.
    await nextTick()
    // getErrors() is typed without ids, but setErrors() has added them.
    focusFirstError((form.value?.getErrors() ?? []) as FormErrorWithId[])
  } else if (body?.detail) {
    saveError.value = `${body.detail} Everything you entered is still here.`
  } else {
    saveError.value = 'The server did not respond. Everything you entered is still here. Save again in a moment.'
  }
}

function onError(event: FormErrorEvent) {
  focusFirstError(event.errors)
}

function focusFirstError(errors: FormErrorWithId[]) {
  const firstId = errors.find(error => error.id)?.id
  if (firstId) {
    document.getElementById(firstId)?.focus()
  }
}
</script>

<template>
  <div class="mx-auto max-w-190">
    <div class="mb-5">
      <h1 class="text-2xl font-bold text-highlighted">
        New consultation
      </h1>
      <p class="mt-1 text-sm text-muted">
        All fields are required.
      </p>
    </div>

    <!-- loading-auto is off: with it on, UForm keeps the fields disabled until @submit and @error
         have finished, and a disabled field cannot take focus. The form is locked by `saving` instead. -->
    <UForm
      ref="form"
      :schema="schema"
      :state="state"
      :disabled="saving"
      :loading-auto="false"
      @submit="onSubmit"
      @error="onError"
    >
      <UCard :ui="{ body: 'flex flex-col gap-5 sm:p-6', footer: 'flex justify-end gap-2 sm:px-6' }">
        <UFormField
          label="Patient"
          name="patient"
          :hint="patientHint"
          help="Search by name or MRN. Not found? Type the full name and choose Add new patient."
          required
        >
          <!-- A patient added in the new-patient modal is set without an input event, so
               the form does not re-check the field: clear its error on every pick instead. -->
          <PatientPicker v-model="state.patient" @update:model-value="form?.clear('patient')" />
        </UFormField>

        <UFormField
          label="Date and time"
          name="consulted_at"
          help="Defaults to now. Change it if you are recording an earlier visit."
          required
        >
          <UInput
            v-model="state.consulted_at"
            type="datetime-local"
            :max="toDateTimeInputValue(new Date())"
            class="w-full sm:max-w-70"
          />
        </UFormField>

        <UFormField
          label="Diagnoses"
          name="diagnoses"
          help="Type a code or a word, for example J06 or cough. Pick as many as apply."
          required
        >
          <DiagnosisPicker
            v-model="state.diagnoses"
            multiple
            placeholder="Type a code or a word, for example J06 or cough"
          />
        </UFormField>

        <!-- eager-validation: re-check while typing. Otherwise the error only clears on blur,
             and the Save button jumps up under the pointer and the first click is lost. -->
        <UFormField label="Note" name="notes" :hint="`${state.notes.length} / ${NOTES_MAX}`" required eager-validation>
          <UTextarea v-model="state.notes" :rows="6" :maxlength="NOTES_MAX" autoresize class="w-full" />
        </UFormField>

        <UAlert
          v-if="saveError"
          title="Could not save the consultation."
          :description="saveError"
          icon="i-lucide-circle-alert"
          color="error"
          variant="subtle"
          role="alert"
        />

        <template #footer>
          <UButton label="Cancel" color="neutral" variant="outline" to="/consultations" :disabled="saving" />
          <UButton type="submit" :loading="saving">
            {{ saving ? 'Saving' : 'Save consultation' }}
          </UButton>
        </template>
      </UCard>
    </UForm>
  </div>
</template>
