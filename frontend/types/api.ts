// Shapes of the JSON returned by the backend API.

export interface Doctor {
  id: number
  username: string
  full_name: string
}

export interface LoginResponse {
  access_token: string
  token_type: 'bearer'
  doctor: Doctor
}

// Body of every error response. 422 responses also list each invalid field.
export interface ApiError {
  detail: string
  errors?: { field: string, message: string }[]
}
