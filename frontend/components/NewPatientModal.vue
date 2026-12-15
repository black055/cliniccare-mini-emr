<script setup lang="ts">
import type { FormErrorEvent, FormSubmitEvent } from '@nuxt/ui'
import { FetchError } from 'ofetch'
import * as z from 'zod'
import type { ApiError, Gender, Patient } from '~/types/api'

const props = defineProps<{
  // Filled into the name field when the modal opens
  name: string
}>()

const open = defineModel<boolean>('open', { default: false })

const emit = defineEmits<{
  created: [patient: Patient]
}>()

const api = useApi()
const form = useTemplateRef('form')

const today = toDateInputValue(new Date())

const schema = z.object({
  name: z.string().trim().min(1, 'Enter the full name.').max(120, 'Name must be at most 120 characters.'),
  dob: z.string().min(1, 'Enter the date of birth.').refine(dob => dob <= today, 'Date of birth cannot be in the future.'),
  gender: z.enum(['male', 'female', 'other'], { error: 'Choose a gender.' })
})

const state = reactive({
  name: '',
  dob: '',
  gender: undefined as Gender | undefined
})

const genderOptions = [
  { label: 'Male', value: 'male' },
  { label: 'Female', value: 'female' },
  { label: 'Other', value: 'other' }
]

const saving = ref(false)
const saveError = ref('')

// Start from a clean form, with the name the doctor typed, each time it opens.
watch(open, (isOpen) => {
  if (isOpen) {
    state.name = props.name
    state.dob = ''
    state.gender = undefined
    saveError.value = ''
    form.value?.clear()
  }
})

async function onSubmit(event: FormSubmitEvent<z.output<typeof schema>>) {
  saving.value = true
  saveError.value = ''
  try {
    const patient = await api<Patient>('/patients', { method: 'POST', body: event.data })
    emit('created', patient)
    open.value = false
  } catch (error) {
    const body = error instanceof FetchError ? (error.data as ApiError | undefined) : undefined
    if (body?.errors) {
      form.value?.setErrors(body.errors.map(e => ({ name: e.field, message: e.message })))
    } else {
      saveError.value = body?.detail ?? 'The server did not respond. Try again in a moment.'
    }
  } finally {
    saving.value = false
  }
}

function close() {
  open.value = false
}

function onError(event: FormErrorEvent) {
  const firstId = event.errors[0]?.id
  if (firstId) {
    document.getElementById(firstId)?.focus()
  }
}
</script>

<template>
  <UModal
    v-model:open="open"
    title="New patient"
    description="Added to the clinic list and picked for this consultation."
    :dismissible="!saving"
  >
    <template #body>
      <!-- attach: false keeps this form out of the consultation form's validation.
           loading-auto is off for the same reason as on the consultation form. -->
      <UForm
        id="new-patient-form"
        ref="form"
        :schema="schema"
        :state="state"
        :disabled="saving"
        :loading-auto="false"
        :attach="false"
        class="flex flex-col gap-5"
        @submit="onSubmit"
        @error="onError"
      >
        <UFormField label="Full name" name="name" help="Carried over from what you typed." required>
          <UInput v-model="state.name" autofocus class="w-full" />
        </UFormField>

        <UFormField label="Date of birth" name="dob" required>
          <UInput v-model="state.dob" type="date" :max="today" class="w-full sm:max-w-55" />
        </UFormField>

        <UFormField label="Gender" name="gender" required>
          <URadioGroup v-model="state.gender" :items="genderOptions" orientation="horizontal" :ui="{ fieldset: 'gap-x-5' }" />
        </UFormField>

        <UAlert
          v-if="saveError"
          title="Could not add the patient."
          :description="saveError"
          icon="i-lucide-circle-alert"
          color="error"
          variant="subtle"
          role="alert"
        />
      </UForm>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton label="Cancel" color="neutral" variant="outline" :disabled="saving" @click="close" />
        <UButton
          type="submit"
          form="new-patient-form"
          icon="i-lucide-user-plus"
          :label="saving ? 'Adding patient' : 'Add patient'"
          :loading="saving"
        />
      </div>
    </template>
  </UModal>
</template>
