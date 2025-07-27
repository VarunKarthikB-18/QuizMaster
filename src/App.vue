<template>
  <div id="app">
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
      <div class="container">
        <router-link class="navbar-brand" to="/">
          <i class="fas fa-graduation-cap me-2"></i>
          Quiz Master
        </router-link>
        
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
        
        <div class="collapse navbar-collapse" id="navbarNav" v-if="isAuthenticated">
          <ul class="navbar-nav me-auto">
            <li class="nav-item" v-if="user?.is_admin">
              <router-link class="nav-link" to="/admin">Admin Dashboard</router-link>
            </li>
            <li class="nav-item" v-else>
              <router-link class="nav-link" to="/dashboard">Dashboard</router-link>
            </li>
            <li class="nav-item" v-if="!user?.is_admin">
              <router-link class="nav-link" to="/my-scores">My Scores</router-link>
            </li>
          </ul>
          
          <ul class="navbar-nav">
            <li class="nav-item dropdown" v-if="user">
              <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown">
                <i class="fas fa-user me-1"></i>
                {{ user.full_name }}
              </a>
              <ul class="dropdown-menu">
                <li><a class="dropdown-item" href="#" @click="logout">
                  <i class="fas fa-sign-out-alt me-2"></i>Logout
                </a></li>
              </ul>
            </li>
          </ul>
        </div>
      </div>
    </nav>
    
    <main class="flex-grow-1">
      <router-view @login="handleLogin" @logout="handleLogout"></router-view>
    </main>
    
    <footer class="bg-dark text-light py-4 mt-5" v-if="isAuthenticated">
      <div class="container text-center">
        <p>&copy; 2025 Quiz Master. All rights reserved.</p>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const user = ref(null)
const isAuthenticated = computed(() => !!user.value)

    axios.defaults.withCredentials = true

const handleLogin = (userData: any) => {
  user.value = userData
  if (userData.is_admin) {
    router.push('/admin')
  } else {
    router.push('/dashboard')
  }
}

const handleLogout = () => {
  user.value = null
  router.push('/login')
}

const logout = async () => {
  try {
    await axios.post('/api/logout')
    handleLogout()
  } catch (error) {
    console.error('Logout error:', error)
    handleLogout()
  }
}

const checkAuth = async () => {
  try {
    const response = await axios.get('/api/current-user')
    user.value = response.data
  } catch (error) {
    if (router.currentRoute.value.path !== '/login' && router.currentRoute.value.path !== '/register') {
      router.push('/login')
    }
  }
}

onMounted(() => {
  checkAuth()
})
</script>

<style scoped>
#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.navbar-brand {
  font-size: 1.5rem;
  font-weight: bold;
}

.nav-link {
  transition: all 0.3s ease;
}

.nav-link:hover {
  transform: translateY(-1px);
}

main {
  flex: 1;
}
</style>