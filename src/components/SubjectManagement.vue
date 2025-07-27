<template>
  <div class="container-fluid py-4">
    <div class="row">
      <div class="col-12">
        <div class="d-flex justify-content-between align-items-center mb-4">
          <div>
            <h1 class="h2 text-primary">
              <i class="fas fa-book me-2"></i>
              Subject Management
            </h1>
            <p class="text-muted">Create and manage quiz subjects</p>
          </div>
          <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#subjectModal" @click="openAddModal">
            <i class="fas fa-plus me-2"></i>
            Add Subject
          </button>
        </div>
      </div>
    </div>
    
    <!-- Subjects List -->
    <div class="row">
      <div class="col-12">
        <div class="card shadow">
          <div class="card-body">
            <div class="table-responsive" v-if="subjects.length > 0">
              <table class="table table-hover">
                <thead class="table-light">
                  <tr>
                    <th>Name</th>
                    <th>Description</th>
                    <th>Chapters</th>
                    <th>Created</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="subject in subjects" :key="subject.id ?? Math.random()">
                    <td>
                      <strong>{{ subject.name }}</strong>
                    </td>
                    <td>{{ subject.description || 'No description' }}</td>
                    <td>
                      <span class="badge bg-info">{{ subject.chapters_count ?? 0 }} chapters</span>
                    </td>
                    <td>{{ formatDate(subject.created_at || '') }}</td>
                    <td>
                      <div class="btn-group" role="group">
                        <router-link :to="`/admin/subjects/${subject.id ?? ''}/chapters`" class="btn btn-sm btn-outline-primary">
                          <i class="fas fa-eye"></i>
                        </router-link>
                        <button class="btn btn-sm btn-outline-warning" @click="openEditModal(subject)">
                          <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-danger" @click="deleteSubject(subject.id ?? 0)">
                          <i class="fas fa-trash"></i>
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            
            <div v-else class="text-center py-5">
              <i class="fas fa-book fa-3x text-muted mb-3"></i>
              <h5 class="text-muted">No Subjects Created</h5>
              <p class="text-muted">Start by creating your first subject</p>
              <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#subjectModal" @click="openAddModal">
                <i class="fas fa-plus me-2"></i>
                Create First Subject
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Subject Modal -->
    <div class="modal fade" id="subjectModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ isEditing ? 'Edit Subject' : 'Add Subject' }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <form @submit.prevent="saveSubject">
            <div class="modal-body">
              <div class="mb-3">
                <label for="name" class="form-label">Subject Name</label>
                <input
                  type="text"
                  class="form-control"
                  id="name"
                  v-model="currentSubject.name"
                  required
                  placeholder="Enter subject name"
                >
              </div>
              
              <div class="mb-3">
                <label for="description" class="form-label">Description</label>
                <textarea
                  class="form-control"
                  id="description"
                  v-model="currentSubject.description"
                  rows="3"
                  placeholder="Enter subject description"
                ></textarea>
              </div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
              <button type="submit" class="btn btn-primary" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                {{ isEditing ? 'Update' : 'Create' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import axios from 'axios'
import eventBus from '../eventBus';

axios.defaults.withCredentials = true;

interface Subject {
  id?: number
  name: string
  description: string
  chapters_count?: number
  created_at?: string
}

const subjects = ref<Subject[]>([])
const currentSubject = ref<Subject>({ name: '', description: '' })
const isEditing = ref(false)
const loading = ref(false)

const loadSubjects = async () => {
  try {
    const response = await axios.get('/api/subjects')
    subjects.value = response.data
  } catch (error) {
    console.error('Error loading subjects:', error)
  }
}

const openAddModal = () => {
  isEditing.value = false
  currentSubject.value = { name: '', description: '' }
}

const openEditModal = (subject: Subject) => {
  isEditing.value = true
  currentSubject.value = { ...subject }
  const modal = document.getElementById('subjectModal')
  if (modal) {
    const bsModal = (window as any).bootstrap.Modal.getOrCreateInstance(modal)
    bsModal.show()
  }
}

const saveSubject = async () => {
  console.log('saveSubject called', isEditing.value, currentSubject.value)
  try {
    loading.value = true
    
    if (isEditing.value) {
      await axios.put(`/api/subjects/${currentSubject.value.id}`, currentSubject.value)
    } else {
      await axios.post('/api/subjects', currentSubject.value)
    }
    
    const modal = document.getElementById('subjectModal')
    if (modal) {
      const bsModal = (window as any).bootstrap.Modal.getInstance(modal)
      bsModal?.hide()
    }
    
    await loadSubjects()
    eventBus.emit('refresh-dashboard-data');
  } catch (error: any) {
    if (error.response?.status === 401) {
      alert('Session expired. Please log in again.')
      window.location.href = '/login'
    } else {
      alert(error.response?.data?.error || 'Error saving subject')
    }
  } finally {
    loading.value = false
  }
}

const deleteSubject = async (subjectId: number) => {
  if (!confirm('Are you sure you want to delete this subject? This will also delete all associated chapters and quizzes.')) {
    return
  }
  
  try {
    await axios.delete(`/api/subjects/${subjectId}`)
    await loadSubjects()
  } catch (error: any) {
    if (error.response?.status === 401) {
      alert('Session expired. Please log in again.')
      window.location.href = '/login'
    } else {
      alert(error.response?.data?.error || 'Error deleting subject')
    }
  }
}

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleDateString()
}

onMounted(() => {
  loadSubjects()
})
</script>

<style scoped>
.table-hover tbody tr:hover {
  background-color: rgba(0, 123, 255, 0.05);
}

.btn-group .btn {
  margin-right: 2px;
}

.card {
  border-radius: 15px;
}

.modal-content {
  border-radius: 15px;
}
</style>