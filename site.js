const preview = document.querySelector('#preview')
const dialog = document.querySelector('dialog')
const large = dialog.querySelector('img')
const buttons = document.querySelectorAll('.views button')

for (const button of buttons) {
  button.addEventListener('click', () => {
    for (const item of buttons) item.setAttribute('aria-pressed', item === button)
    preview.alt = button.dataset.alt
    preview.src = button.dataset.image
  })
}
document.querySelector('.screen').addEventListener('click', () => {
  large.src = preview.src
  large.alt = preview.alt
  dialog.showModal()
  dialog.scrollLeft = 0
})
dialog.addEventListener('click', event => {
  if (event.target === dialog) dialog.close()
})
