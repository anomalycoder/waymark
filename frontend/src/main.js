import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { useAuth } from './services/auth'

// Bootstrap 5 CSS & Icons
import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap-icons/font/bootstrap-icons.css'
// Bootstrap 5 JavaScript Bundle (includes Popper)
import 'bootstrap/dist/js/bootstrap.bundle.min.js'

// Custom minimal application styles
import './style.css'

const app = createApp(App)

// Initialize authentication state on load
const { initAuth } = useAuth()
initAuth()

app.use(router)
app.mount('#app')
