// Auto-hide messages after 5 seconds
document.addEventListener("DOMContentLoaded", () => {
  const messages = document.querySelectorAll(".alert")
  messages.forEach((message) => {
    setTimeout(() => {
      message.style.opacity = "0"
      message.style.transition = "opacity 0.5s"
      setTimeout(() => message.remove(), 500)
    }, 5000)
  })
})

// Form validation helpers
function validateExpenseForm(form) {
  const amount = form.querySelector('[name="amount"]')
  if (amount && Number.parseFloat(amount.value) <= 0) {
    alert("Amount must be greater than 0")
    return false
  }
  return true
}

// Add loading state to forms
document.querySelectorAll("form").forEach((form) => {
  form.addEventListener("submit", function (e) {
    const submitBtn = this.querySelector('button[type="submit"]')
    if (submitBtn && !submitBtn.disabled) {
      submitBtn.disabled = true
      const originalText = submitBtn.textContent
      submitBtn.textContent = "Processing..."

      setTimeout(() => {
        submitBtn.disabled = false
        submitBtn.textContent = originalText
      }, 3000)
    }
  })
})
