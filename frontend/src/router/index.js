import { createRouter, createWebHistory } from 'vue-router'

import Home from '../pages/Home.vue'
import ExploreTreks from '../pages/ExploreTreks.vue'
import TrekDetails from '../pages/TrekDetails.vue'
import Login from '../pages/Login.vue'
import Register from '../pages/Register.vue'
import UserDashboard from '../pages/UserDashboard.vue'
import AdminDashboard from '../pages/AdminDashboard.vue'
import StaffDashboard from '../pages/StaffDashboard.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/explore',
    name: 'ExploreTreks',
    component: ExploreTreks
  },
  {
    path: '/treks',
    redirect: '/explore'
  },
  {
    path: '/treks/:id',
    name: 'TrekDetails',
    component: TrekDetails,
    props: true
  },
  {
    path: '/login',
    name: 'Login',
    component: Login
  },
  {
    path: '/register',
    name: 'Register',
    component: Register
  },
  {
    path: '/signup',
    redirect: '/register'
  },
  {
    path: '/dashboard',
    name: 'UserDashboard',
    component: UserDashboard
  },
  {
    path: '/admin',
    name: 'AdminDashboard',
    component: AdminDashboard
  },
  {
    path: '/staff',
    name: 'StaffDashboard',
    component: StaffDashboard
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    // Always scroll to top on navigation
    return { top: 0 }
  }
})

export default router
