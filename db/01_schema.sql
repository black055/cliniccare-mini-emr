-- ClinicCare Mini EMR schema.
-- Runs automatically on the first start of the Postgres container.

CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE TABLE doctors (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username      TEXT        NOT NULL UNIQUE,
    full_name     TEXT        NOT NULL,
    password_hash TEXT        NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE patients (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    -- Medical record number, made from the id: 12 -> MRN-000012
    mrn        TEXT        GENERATED ALWAYS AS ('MRN-' || lpad(id::text, greatest(length(id::text), 6), '0')) STORED UNIQUE,
    name       TEXT        NOT NULL CHECK (length(btrim(name)) BETWEEN 1 AND 120),
    dob        DATE        NOT NULL,
    gender     TEXT        NOT NULL CHECK (gender IN ('male', 'female', 'other')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE diagnosis_codes (
    code        TEXT PRIMARY KEY,
    description TEXT NOT NULL
);

CREATE TABLE consultations (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    doctor_id    BIGINT      NOT NULL REFERENCES doctors (id),
    patient_id   BIGINT      NOT NULL REFERENCES patients (id),
    consulted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    notes        TEXT        NOT NULL CHECK (length(btrim(notes)) BETWEEN 1 AND 5000),
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE consultation_diagnoses (
    consultation_id BIGINT NOT NULL REFERENCES consultations (id) ON DELETE CASCADE,
    diagnosis_code  TEXT   NOT NULL REFERENCES diagnosis_codes (code),
    PRIMARY KEY (consultation_id, diagnosis_code)
);

-- Patient search: case-insensitive "name contains" (ILIKE '%term%').
CREATE INDEX idx_patients_name_trgm ON patients USING gin (name gin_trgm_ops);

-- Diagnosis search: "description contains" (ILIKE '%term%').
CREATE INDEX idx_diagnosis_codes_description_trgm
    ON diagnosis_codes USING gin (description gin_trgm_ops);

-- Consultation list: newest first, and filters by patient.
CREATE INDEX idx_consultations_consulted_at ON consultations (consulted_at DESC, id DESC);
CREATE INDEX idx_consultations_patient_id ON consultations (patient_id);
CREATE INDEX idx_consultations_doctor_id ON consultations (doctor_id);

-- Filter consultations by diagnosis code.
CREATE INDEX idx_consultation_diagnoses_code ON consultation_diagnoses (diagnosis_code);
