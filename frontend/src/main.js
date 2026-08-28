import { createApp } from 'vue'
import { createPinia } from 'pinia'
import './assets/design-tokens.css'
import './style.css'
import App from './App.vue'
import router from './router'

/** Bootstrap the Vue application with Pinia and router. */
const app = createApp(App)

app.use(createPinia())
app.use(router)

app.mount('#app')
