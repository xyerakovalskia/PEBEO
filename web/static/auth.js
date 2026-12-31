'use strict'
const form = document.getElementById('auth')
const submit = form.querySelector('button[type=submit]')
const change = document.getElementById('switch')
const error = form.querySelector('.error')
const password = form.elements.sandi
let create = false

document.documentElement.dataset.theme = localStorage.getItem('agenda-theme') || 'light'

function reveal(button, show) {
  const input = button.previousElementSibling
  input.type = show ? 'text' : 'password'
  const label = input === password ? 'password' : 'konfirmasi password'
  button.setAttribute('aria-label', (show ? 'Sembunyikan ' : 'Tampilkan ') + label)
  button.querySelector('use').setAttribute('href', '/static/icons.svg#' + (show ? 'eye-off' : 'eye'))
}

for (const button of form.querySelectorAll('.round')) {
  button.addEventListener('click', () => reveal(button, button.previousElementSibling.type === 'password'))
}

change.addEventListener('click', () => {
  create = !create
  form.reset()
  error.hidden = true
  for (const button of form.querySelectorAll('.round')) reveal(button, false)
  for (const field of [form.elements.nama, form.elements.ulang]) {
    field.disabled = !create
    field.required = create
    field.parentElement.parentElement.hidden = !create
  }
  password.autocomplete = create ? 'new-password' : 'current-password'
  password.placeholder = create ? 'Minimal 8 karakter' : 'Masukkan password'
  document.querySelector('h1').textContent = create ? 'Buat akun' : 'Selamat datang!'
  document.getElementById('intro').textContent = create
    ? 'Daftar untuk mulai mengatur agenda kuliahmu.'
    : 'Masuk untuk melihat jadwal dan tugasmu.'
  submit.querySelector('span').textContent = create ? 'Buat akun' : 'Masuk'
  form.querySelector('.switch span').textContent = create ? 'Sudah punya akun?' : 'Belum punya akun?'
  change.textContent = create ? 'Masuk' : 'Buat akun'
  document.title = (create ? 'Buat akun' : 'Masuk') + ' · Agenda Maba'
  if (create) form.elements.nama.focus()
  else form.elements.pengguna.focus()
})

form.addEventListener('submit', async event => {
  event.preventDefault()
  if (submit.disabled) return
  const body = Object.fromEntries(new FormData(form))
  error.hidden = true
  if (create && body.sandi !== body.ulang) {
    error.textContent = 'Konfirmasi password belum sama.'
    error.hidden = false
    form.elements.ulang.focus()
    return
  }
  submit.disabled = change.disabled = true
  try {
    const response = await fetch(create ? '/api/daftar' : '/api/masuk', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Agenda': '1' },
      body: JSON.stringify(body)
    })
    const result = await response.json()
    if (response.ok) {
      localStorage.setItem('agenda-session', String(Date.now()))
      location.replace('/')
      return
    }
    error.textContent = result.error || 'Periksa kembali data akun.'
  } catch {
    error.textContent = 'Tidak dapat terhubung ke server. Coba lagi.'
  }
  error.hidden = false
  submit.disabled = change.disabled = false
})
window.addEventListener('storage', event => {
  if (event.key === 'agenda-session') location.replace('/')
})
window.addEventListener('pageshow', event => {
  if (event.persisted) location.reload()
})
