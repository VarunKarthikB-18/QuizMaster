<template>
  <div class="container-fluid py-4">
    <div class="row">
      <div class="col-12">
        <div class="d-flex justify-content-between align-items-center mb-4">
          <div>
            <nav aria-label="breadcrumb">
              <ol class="breadcrumb">
                <li class="breadcrumb-item">
                  <router-link to="/dashboard" class="text-decoration-none">Dashboard</router-link>
                </li>
                <li class="breadcrumb-item active">Chapters</li>
              </ol>
            </nav>
            <h1 class="h2 text-primary">
              <i class="fas fa-list me-2"></i>
              Available Chapters
            </h1>
            <p class="text-muted">Select a chapter to view available quizzes</p>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Chapters List -->
    <div class="row">
      <div class="col-12">
        <div class="card shadow">
          <div class="card-body">
            <div class="row" v-if="chapters.length > 0">
              <div class="col-lg-4 col-md-6 mb-4" v-for="chapter in chapters" :key="chapter.id">
                <div class="card h-100 border-0 shadow-sm chapter-card">
                  <div class="card-body d-flex flex-column">
                    <h6 class="card-title text-primary">
                      <i class="fas fa-list me-2"></i>
                      {{ chapter.name }}
                    </h6>
                    <p class="card-text text-muted flex-grow-1">{{ chapter.description || 'No description available' }}</p>
                    <div class="mt-auto">
                      <small class="text-muted d-block mb-2">
                        <i class="fas fa-question-circle me-1"></i>
                        {{ chapter.quizzes_count }} quizzes available
                      </small>
                      <button class="btn btn-primary btn-sm w-100" @click="viewQuizzes(chapter.id)">
                        <i class="fas fa-eye me-1"></i>
                        View Quizzes
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <div v-else class="text-center py-5">
              <i class="fas fa-list fa-3x text-muted mb-3"></i>
              <h5 class="text-muted">No Chapters Available</h5>
              <p class="text-muted">No chapters have been created for this subject yet.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

interface Chapter {
  id: number
  name: string
  description: string
  quizzes_count: number
  created_at: string
}

const route = useRoute()
const router = useRouter()
const subjectId = route.params.subjectId

const chapters = ref<Chapter[]>([])

const loadChapters = async () => {
  try {
    const response = await axios.get(`/api/subjects/${subjectId}/chapters`)
    chapters.value = response.data
  } catch (error) {
    console.error('Error loading chapters:', error)
  }
}

const viewQuizzes = (chapterId: number) => {
  router.push(`/user/chapters/${chapterId}/quizzes`)
}

onMounted(() => {
  loadChapters()
})
</script>

<style scoped>
.chapter-card {
  transition: all 0.3s ease;
  cursor: pointer;
}

.chapter-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15) !important;
}

.card {
  border-radius: 15px;
}

.breadcrumb {
  background: none;
  padding: 0;
  margin-bottom: 1rem;
}
</style> 