<script setup lang="ts">
import { FetchError } from 'ofetch'
import * as z from 'zod'

definePageMeta({ layout: false })
useHead({ title: 'Log in' })

const { login } = useAuth()

const schema = z.object({
  username: z.string().trim().min(1, 'Enter your username.'),
  password: z.string().min(1, 'Enter your password.')
})

const state = reactive({ username: '', password: '' })
const showPassword = ref(false)
const submitting = ref(false)
const errorMessage = ref<{ title: string, description: string } | null>(null)
const passwordInput = useTemplateRef('passwordInput')

function togglePassword() {
  showPassword.value = !showPassword.value
}

async function onSubmit() {
  submitting.value = true
  errorMessage.value = null
  try {
    await login(state.username, state.password)
  } catch (error) {
    submitting.value = false
    if (error instanceof FetchError && error.status === 401) {
      errorMessage.value = { title: 'Username or password is incorrect.', description: 'Check both and try again.' }
      state.password = ''
    } else {
      errorMessage.value = { title: 'Could not log in.', description: 'The server did not respond. Check your connection, then try again.' }
    }
    // Wait for the field to be enabled again before moving focus to it.
    await nextTick()
    passwordInput.value?.inputRef?.focus()
    return
  }
  await navigateTo('/consultations')
}
</script>

<template>
  <div class="grid min-h-dvh place-items-center bg-muted p-4">
    <UCard class="w-full max-w-100" :ui="{ body: 'sm:p-8' }">
      <div class="mb-6 flex items-center gap-2 text-lg font-bold text-highlighted">
        <UIcon name="i-lucide-stethoscope" class="size-6 text-primary" />
        ClinicCare
      </div>

      <h1 class="text-2xl font-bold text-highlighted">
        Log in
      </h1>
      <p class="mt-1 mb-5 text-sm text-muted">
        Use the account your clinic gave you.
      </p>

      <UAlert
        v-if="errorMessage"
        :title="errorMessage.title"
        :description="errorMessage.description"
        icon="i-lucide-circle-alert"
        color="error"
        variant="subtle"
        class="mb-4"
        role="alert"
      />

      <!-- loading-auto is off: with it on, UForm keeps the fields disabled until @submit and @error
           have finished, and a disabled field cannot take focus. The form is locked by `submitting` instead. -->
      <UForm :schema="schema" :state="state" :disabled="submitting" :loading-auto="false" class="flex flex-col gap-5" @submit="onSubmit">
        <UFormField label="Username" name="username">
          <UInput v-model="state.username" autocomplete="username" autofocus class="w-full" />
        </UFormField>

        <UFormField label="Password" name="password">
          <UInput
            ref="passwordInput"
            v-model="state.password"
            :type="showPassword ? 'text' : 'password'"
            autocomplete="current-password"
            class="w-full"
          >
            <template #trailing>
              <UButton
                color="neutral"
                variant="link"
                size="sm"
                :icon="showPassword ? 'i-lucide-eye-off' : 'i-lucide-eye'"
                :aria-label="showPassword ? 'Hide password' : 'Show password'"
                :aria-pressed="showPassword"
                @click="togglePassword"
              />
            </template>
          </UInput>
        </UFormField>

        <UButton type="submit" :loading="submitting" block>
          {{ submitting ? 'Logging in' : 'Log in' }}
        </UButton>
      </UForm>
    </UCard>
  </div>
</template>
