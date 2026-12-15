// Shapes of the JSON returned by the backend API.

// Body of every error response. 422 responses also list each invalid field.
export interface ApiError {
  detail: string
  errors?: { field: string, message: string }[]
}
