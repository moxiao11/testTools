import '@fontsource-variable/outfit'
import '@fontsource/caveat/latin-700.css'
import { createApp } from 'vue'
import './style.css'

async function mount() {
  const hw = new URLSearchParams(location.search).get('hw')
  if (hw && /^(?:cs61[abc]|6s081|csapp)-/.test(hw)) {
    const [{ assignment }, {default: Berkeley}] = await Promise.all([
      import('../worker/cs61a'), import('./Berkeley.vue')
    ])
    if (assignment(hw)) {
      createApp(Berkeley, {hw}).mount('#app')
      return
    }
  }
  const {default: App} = await import('./App.vue')
  createApp(App).mount('#app')
}

void mount()
