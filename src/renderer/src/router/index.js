import { createMemoryHistory, createRouter } from 'vue-router'

import Landing from '@views/landing/index.vue'
import Home from '@views/home/index.vue'
import Success from '@views/success/index.vue'
const routes = [
  { path: '/', component: Landing },
  { path: '/wizard', component: Home },
  { path: '/success', component: Success }
]

const router = createRouter({
  history: createMemoryHistory(),
  routes
})
export default router
