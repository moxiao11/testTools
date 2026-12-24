import '@fontsource-variable/outfit'
import '@fontsource/caveat/latin-700.css'
import { createApp } from 'vue'
import App from './App.vue'
import './style.css'
import Berkeley from './Berkeley.vue'
import { assignment } from '../worker/cs61a'
const hw = new URLSearchParams(location.search).get('hw')
if (hw && assignment(hw)) createApp(Berkeley,{hw}).mount('#app')
else createApp(App).mount('#app')
