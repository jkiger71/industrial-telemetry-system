import { createApp } from 'vue'
import { createPinia } from 'pinia'

import 'bootstrap/dist/css/bootstrap.css'
import 'bootstrap-vue-next/dist/bootstrap-vue-next.css'

import App from './App.vue'
import router from './router'

import { library } from '@fortawesome/fontawesome-svg-core'
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome'
import { 
  faChartLine, 
  faBoxesStacked, 
  faRightToBracket, 
  faUserPlus, 
  faUser, 
  faRightFromBracket,
  faSun,
  faMoon,
  faClockRotateLeft,
  faGear,
  faDownload
} from '@fortawesome/free-solid-svg-icons'
library.add(
  faChartLine, 
  faBoxesStacked, 
  faRightToBracket, 
  faUserPlus, 
  faUser, 
  faRightFromBracket,
  faSun,
  faMoon,
  faClockRotateLeft,
  faGear,
  faDownload
)

const app = createApp(App)

app.use(createPinia())
app.use(router)

// Register the font-awesome-icon component globally
app.component('font-awesome-icon', FontAwesomeIcon)

app.mount('#app')