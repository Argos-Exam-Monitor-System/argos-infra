/* Alternância progressiva: sem JavaScript, o formulário continua disponível. */
document.addEventListener('DOMContentLoaded', () => {
  const root = document.getElementById('argos-login')
  const institutional = document.getElementById('institutional-login')
  const local = document.getElementById('local-login')
  const showLocal = document.getElementById('show-local-login')
  const showInstitutional = document.getElementById('show-institutional-login')

  if (!root || !institutional || !local || !showLocal || !showInstitutional) return

  function setLocalOpen(open, moveFocus = false) {
    local.hidden = !open
    institutional.hidden = open
    showLocal.setAttribute('aria-expanded', String(open))
    showInstitutional.hidden = !open
    if (moveFocus) {
      const target = open
        ? local.querySelector('input:not([type="hidden"])')
        : showLocal
      target?.focus()
    }
  }

  showLocal.addEventListener('click', (event) => {
    event.preventDefault()
    setLocalOpen(true, true)
  })
  showInstitutional.addEventListener('click', (event) => {
    event.preventDefault()
    const password = document.getElementById('password')
    if (password) password.value = ''
    setLocalOpen(false, true)
  })
  setLocalOpen(root.dataset.localOpen === 'true')
})
