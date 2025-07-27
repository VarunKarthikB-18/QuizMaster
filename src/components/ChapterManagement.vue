<template>
  <div class="container-fluid py-4">
    <div class="row">
      <div class="col-12">
        <div class="d-flex justify-content-between align-items-center mb-4">
          <div>
            <nav aria-label="breadcrumb">
              <ol class="breadcrumb">
                <li class="breadcrumb-item">
                  <router-link to="/admin/subjects" class="text-decoration-none">Subjects</router-link>
                </li>
                <li class="breadcrumb-item active">Chapters</li>
              </ol>
            </nav>
            <h1 class="h2 text-primary">
              <i class="fas fa-list me-2"></i>
              Chapter Management
            </h1>
            <p class="text-muted">Manage chapters for the selected subject</p>
          </div>
          <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#chapterModal" @click="openAddModal">
            <i class="fas fa-plus me-2"></i>
            Add Chapter
          </button>
        </div>
      </div>
    </div>
    
    <!-- Chapters List -->
    <div class="row">
      <div class="col-12">
        <div class="card shadow">
          <div class="card-body">
            <div class="table-responsive" v-if="chapters.length > 0">
              <table class="table table-hover">
                <thead class="table-light">
                  <tr>
                    <th>Name</th>
                    <th>Description</th>
                    <th>Quizzes</th>
                    <th>Created</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="chapter in chapters" :key="chapter.id">
                    <td>
                      <strong>{{ chapter.name }}</strong>
                    </td>
                    <td>{{ chapter.description || 'No description' }}</td>
                    <td>
                      <span class="badge bg-info">{{ chapter.quizzes_count }} quizzes</span>
                    </td>
                    <td>{{ formatDate(chapter.created_at) }}</td>
                    <td>
                      <div class="btn-group" role="group">
                        <router-link :to="`/admin/chapters/${chapter.id}/quizzes`" class="btn btn-sm btn-outline-primary">
                          <i class="fas fa-eye"></i>
                        </router-link>
                        <button class="btn btn-sm btn-outline-warning" @click="openEditModal(chapter)">
                          <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-danger" @click="deleteChapter(chapter.id)">
                          <i class="fas fa-trash"></i>
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            
            <div v-else class="text-center py-5">
              <i class="fas fa-list fa-3x text-muted mb-3"></i>
              <h5 class="text-muted">No Chapters Created</h5>
              <p class="text-muted">Start by creating your first chapter for this subject</p>
              <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#chapterModal" @click="openAddModal">
                <i class="fas fa-plus me-2"></i>
                Create First Chapter
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Chapter Modal -->
    <div class="modal fade" id="chapterModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ isEditing ? 'Edit Chapter' : 'Add Chapter' }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <form @submit.prevent="saveChapter">
            <div class="modal-body">
              <div class="mb-3">
                <label for="name" class="form-label">Chapter Name</label>
                <input
                  type="text"
                  class="form-control"
                  id="name"
                  v-model="currentChapter.name"
                  required
                  placeholder="Enter chapter name"
                >
              </div>
              
              <div class="mb-3">
                <label for="description" class="form-label">Description</label>
                <textarea
                  class="form-control"
                  id="description"
                  v-model="currentChapter.description"
                  rows="3"
                  placeholder="Enter chapter description"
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
import { useRoute } from 'vue-router'
import axios from 'axios'
import eventBus from '../eventBus';

interface Chapter {
  id?: number
  name: string
  description: string
  quizzes_count?: number
  created_at?: string
}

const route = useRoute()
const subjectId = Number(route.params.subjectId)

const chapters = ref<Chapter[]>([])
const currentChapter = ref<Chapter>({ name: '', description: '' })
const isEditing = ref(false)
const loading = ref(false)

const loadChapters = async () => {
  try {
    const response = await axios.get(`/api/subjects/${subjectId}/chapters`)
    chapters.value = response.data
  } catch (error) {
    console.error('Error loading chapters:', error)
  }
}

const openAddModal = () => {
  isEditing.value = false
  currentChapter.value = { name: '', description: '' }
}

const openEditModal = (chapter: Chapter) => {
  isEditing.value = true
  currentChapter.value = { ...chapter }
  console.log('Opening edit modal for chapter:', chapter)
      const modal = document.getElementById('chapterModal')
  if (modal) {
    const bsModal = (window as any).bootstrap.Modal.getOrCreateInstance(modal)
    bsModal.show()
  } else {
    console.error('Modal element not found!')
  }
}

const saveChapter = async () => {
      if (loading.value) return;
  try {
    loading.value = true
    let response
    if (isEditing.value && typeof currentChapter.value.id === 'number') {
      response = await axios.put(`/api/subjects/${subjectId}/chapters`, {
        id: currentChapter.value.id,
        name: currentChapter.value.name,
        description: currentChapter.value.description
      })
    } else {
      response = await axios.post(`/api/subjects/${subjectId}/chapters`, currentChapter.value)
    }
    console.log('Save chapter response:', response)
    if (response.status === 200 || response.status === 201) {
          const modal = document.getElementById('chapterModal')
      if (modal) {
        const bsModal = (window as any).bootstrap.Modal.getInstance(modal)
        bsModal?.hide()
      }
      await loadChapters()
      eventBus.emit('refresh-dashboard-data');
    }
  } catch (error: any) {
    if (error.response?.status === 401) {
      alert('Session expired. Please log in again.')
      window.location.href = '/login'
    } else {
      alert(error.response?.data?.error || 'Error saving chapter')
    }
  } finally {
    loading.value = false
  }
}

const deleteChapter = async (chapterId: number) => {
  if (!confirm('Are you sure you want to delete this chapter? This will also delete all associated quizzes.')) {
    return
  }
  try {
    await axios.delete(`/api/chapters/${chapterId}`)
    await loadChapters()
  } catch (error: any) {
    alert(error.response?.data?.error || 'Error deleting chapter')
  }
}

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleDateString()
}

onMounted(() => {
  loadChapters()
})
</script>

<style scoped>
.breadcrumb {
  background: none;
  padding: 0;
  margin-bottom: 1rem;
}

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