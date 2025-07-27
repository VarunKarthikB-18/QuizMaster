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
                <li class="breadcrumb-item">Chapters</li>
                <li class="breadcrumb-item active">Quizzes</li>
              </ol>
            </nav>
            <h1 class="h2 text-primary">
              <i class="fas fa-question-circle me-2"></i>
              Available Quizzes
            </h1>
            <p class="text-muted">Select a quiz to start your assessment</p>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Quizzes List -->
    <div class="row">
      <div class="col-12">
        <div class="card shadow">
          <div class="card-body">
            <div class="row" v-if="quizzes.length > 0">
              <div class="col-lg-4 col-md-6 mb-4" v-for="quiz in quizzes" :key="quiz.id">
                <div class="card h-100 border-0 shadow-sm quiz-card">
                  <div class="card-body d-flex flex-column">
                    <h6 class="card-title text-primary">
                      <i class="fas fa-question-circle me-2"></i>
                      {{ quiz.title }}
                    </h6>
                    <div class="mb-3">
                      <small class="text-muted d-block">
                        <i class="fas fa-calendar me-1"></i>
                        {{ formatDateTime(quiz.date_of_quiz) }}
                      </small>
                      <small class="text-muted d-block">
                        <i class="fas fa-clock me-1"></i>
                        {{ quiz.time_duration }} minutes
                      </small>
                      <small class="text-muted d-block">
                        <i class="fas fa-list me-1"></i>
                        {{ quiz.questions_count }} questions
                      </small>
                    </div>
                    <div class="mt-auto">
                      <button 
                        class="btn btn-success btn-sm w-100" 
                        @click="startQuiz(quiz.id)"
                        :disabled="!isQuizAvailable(quiz) || quiz.attempted || quiz.questions_count === 0"
                      >
                        <i class="fas fa-play me-1"></i>
                        <span v-if="quiz.questions_count === 0">Questions not updated yet</span>
                        <span v-else-if="quiz.attempted">Already Attempted</span>
                        <span v-else>{{ isQuizAvailable(quiz) ? 'Start Quiz' : 'Not Available Yet' }}</span>
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <div v-else class="text-center py-5">
              <i class="fas fa-question-circle fa-3x text-muted mb-3"></i>
              <h5 class="text-muted">No Quizzes Available</h5>
              <p class="text-muted">No quizzes have been created for this chapter yet.</p>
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

interface Quiz {
  id: number
  title: string
  date_of_quiz: string
  time_duration: number
  questions_count: number
  remarks: string
  subject_name: string
  chapter_name: string
  attempted: boolean
}

const route = useRoute()
const router = useRouter()
const chapterId = route.params.chapterId

const quizzes = ref<Quiz[]>([])

const loadQuizzes = async () => {
  try {
    const response = await axios.get(`/api/chapters/${chapterId}/quizzes`)
    quizzes.value = response.data
  } catch (error) {
    console.error('Error loading quizzes:', error)
  }
}

const startQuiz = (quizId: number) => {
  router.push(`/quiz/${quizId}`)
}

const isQuizAvailable = (quiz: Quiz) => {
  const now = new Date()
  const quizDate = new Date(quiz.date_of_quiz)
  return now >= quizDate
}

const formatDateTime = (dateString: string) => {
  return new Date(dateString).toLocaleString()
}

onMounted(() => {
  loadQuizzes()
})
</script>

<style scoped>
.quiz-card {
  transition: all 0.3s ease;
  cursor: pointer;
}

.quiz-card:hover {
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

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style> 