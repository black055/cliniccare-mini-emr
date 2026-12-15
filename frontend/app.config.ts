export default defineAppConfig({
  ui: {
    colors: {
      primary: 'teal',
      neutral: 'slate'
    },
    // Placeholders use text-muted instead of the default text-dimmed,
    // which is too faint to read on a white background.
    input: {
      slots: { base: 'placeholder:text-muted' }
    },
    inputMenu: {
      slots: { base: 'placeholder:text-muted' }
    },
    textarea: {
      slots: { base: 'placeholder:text-muted' }
    }
  }
})
