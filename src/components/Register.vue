<template>
  <div class="min-vh-100 d-flex align-items-center justify-content-center bg-light py-5">
    <div class="container">
      <div class="row justify-content-center">
        <div class="col-md-8 col-lg-6">
          <div class="card shadow-lg border-0">
            <div class="card-body p-5">
              <div class="text-center mb-4">
                <i class="fas fa-user-plus fa-3x text-success mb-3"></i>
                <h2 class="card-title text-success">Create Account</h2>
                <p class="text-muted">Join Quiz Master today</p>
              </div>
              
              <form @submit.prevent="handleRegister">
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label for="username" class="form-label">Username</label>
                    <input
                      type="text"
                      class="form-control"
                      id="username"
                      v-model="formData.username"
                      required
                      placeholder="Enter username"
                    >
                  </div>
                  
                  <div class="col-md-6 mb-3">
                    <label for="email" class="form-label">Email</label>
                    <input
                      type="email"
                      class="form-control"
                      id="email"
                      v-model="formData.email"
                      required
                      placeholder="Enter email"
                    >
                  </div>
                </div>
                
                <div class="mb-3">
                  <label for="full_name" class="form-label">Full Name</label>
                  <input
                    type="text"
                    class="form-control"
                    id="full_name"
                    v-model="formData.full_name"
                    required
                    placeholder="Enter your full name"
                  >
                </div>
                
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label for="qualification" class="form-label">Qualification</label>
                    <input
                      type="text"
                      class="form-control"
                      id="qualification"
                      v-model="formData.qualification"
                      placeholder="e.g., B.Tech, M.Sc"
                    >
                  </div>
                  
                  <div class="col-md-6 mb-3">
                    <label for="dob" class="form-label">Date of Birth</label>
                    <input
                      type="date"
                      class="form-control"
                      id="dob"
                      v-model="formData.dob"
                    >
                  </div>
                </div>
                
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label for="password" class="form-label">Password</label>
                    <input
                      type="password"
                      class="form-control"
                      id="password"
                      v-model="formData.password"
                      required
                      placeholder="Enter password"
                      minlength="6"
                    >
                  </div>
                  
                  <div class="col-md-6 mb-4">
                    <label for="confirm_password" class="form-label">Confirm Password</label>
                    <input
                      type="password"
                      class="form-control"
                      id="confirm_password"
                      v-model="confirmPassword"
                      required
                      placeholder="Confirm password"
                    >
                  </div>
                </div>
                
                <div class="alert alert-danger" v-if="error">
                  <i class="fas fa-exclamation-triangle me-2"></i>
                  {{ error }}
                </div>
                
                <div class="alert alert-success" v-if="success">
                  <i class="fas fa-check-circle me-2"></i>
                  {{ success }}
                </div>
                
                <button
                  type="submit"
                  class="btn btn-success w-100 py-2 mb-3"
                  :disabled="loading"
                >
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  {{ loading ? 'Creating Account...' : 'Create Account' }}
                </button>
                
                <div class="text-center">
                  <p class="mb-0">Already have an account?</p>
                  <router-link to="/login" class="text-success text-decoration-none">
                    Sign in here
                  </router-link>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()

const formData = ref({
  username: '',
  email: '',
  password: '',
  full_name: '',
  qualification: '',
  dob: ''
})

const confirmPassword = ref('')
const error = ref('')
const success = ref('')
const loading = ref(false)

const handleRegister = async () => {
  try {
    loading.value = true
    error.value = ''
    success.value = ''
    
    if (formData.value.password !== confirmPassword.value) {
      error.value = 'Passwords do not match'
      return
    }
    
    console.log('Sending registration data:', formData.value)
    const response = await axios.post('/api/register', formData.value)
    console.log('Registration response:', response.data)
    success.value = 'Account created successfully! Redirecting to login...'
    
    setTimeout(() => {
      router.push('/login')
    }, 2000)
  } catch (err: any) {
    console.error('Registration error:', err)
    error.value = err.response?.data?.error || 'Registration failed'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.card {
  border-radius: 15px;
  transition: transform 0.3s ease;
}

.form-control:focus {
  border-color: #28a745;
  box-shadow: 0 0 0 0.2rem rgba(40, 167, 69, 0.25);
}

.btn-success {
  background: linear-gradient(45deg, #28a745, #20c997);
  border: none;
  border-radius: 8px;
  font-weight: 600;
  transition: all 0.3s ease;
}

.btn-success:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(40, 167, 69, 0.3);
}
</style>