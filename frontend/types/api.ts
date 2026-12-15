// Shapes of the JSON returned by the backend API.

export type Gender = 'male' | 'female' | 'other'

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

export interface Patient {
  id: number
  mrn: string // MRN-000012, made from the id
  name: string
  dob: string // YYYY-MM-DD
  gender: Gender
}

export interface Diagnosis {
  code: string
  description: string
}

export interface Consultation {
  id: number
  consulted_at: string // ISO date-time in UTC
  notes: string
  created_at: string
  patient: Patient
  doctor: { id: number, full_name: string }
  diagnoses: Diagnosis[]
}

export interface ConsultationPage {
  items: Consultation[]
  total: number
  page: number
  page_size: number
}

// Body of every error response. 422 responses also list each invalid field.
export interface ApiError {
  detail: string
  errors?: { field: string, message: string }[]
}
