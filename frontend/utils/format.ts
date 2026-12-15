import type { Gender } from '~/types/api'

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

function twoDigits(value: number) {
  return String(value).padStart(2, '0')
}

// "07 Dec 2026". Dates of visits and of birth are both shown this way.
function dayMonthYear(date: Date) {
  return `${twoDigits(date.getDate())} ${MONTHS[date.getMonth()]} ${date.getFullYear()}`
}

// "07 Dec 2026", in the browser's time zone
export function formatDate(iso: string) {
  return dayMonthYear(new Date(iso))
}

// "14:32", 24-hour, in the browser's time zone
export function formatTime(iso: string) {
  const date = new Date(iso)
  return `${twoDigits(date.getHours())}:${twoDigits(date.getMinutes())}`
}

export function formatDateTime(iso: string) {
  return `${formatDate(iso)}, ${formatTime(iso)}`
}

// A date of birth is a plain date ("1992-03-12"). new Date("1992-03-12") would
// read it as UTC midnight, which can be the day before in the browser's time
// zone; adding a time with no offset makes it local midnight instead.
function parseDob(dob: string) {
  return new Date(`${dob}T00:00`)
}

// "12 Mar 1992"
export function formatDob(dob: string) {
  return dayMonthYear(parseDob(dob))
}

// "34 years"
export function formatAge(dob: string) {
  const birth = parseDob(dob)
  const today = new Date()
  let age = today.getFullYear() - birth.getFullYear()
  const birthdayPassed = today.getMonth() > birth.getMonth()
    || (today.getMonth() === birth.getMonth() && today.getDate() >= birth.getDate())
  if (!birthdayPassed) {
    age -= 1
  }
  return age === 1 ? '1 year' : `${age} years`
}

// "Female"
export function formatGender(gender: Gender) {
  return gender.charAt(0).toUpperCase() + gender.slice(1)
}

// Value for <input type="date">: "2026-12-07", local time
export function toDateInputValue(date: Date) {
  return `${date.getFullYear()}-${twoDigits(date.getMonth() + 1)}-${twoDigits(date.getDate())}`
}

// Value for <input type="datetime-local">: "2026-12-07T14:32", local time
export function toDateTimeInputValue(date: Date) {
  return `${toDateInputValue(date)}T${twoDigits(date.getHours())}:${twoDigits(date.getMinutes())}`
}
