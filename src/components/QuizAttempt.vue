<template>
  <div class="container py-4" v-if="quiz">
    <div class="row justify-content-center">
      <div class="col-lg-8">
        <!-- Quiz Header -->
        <div class="card shadow mb-4">
          <div class="card-body text-center">
            <h2 class="text-primary">{{ quiz.title }}</h2>
            <p class="text-muted">{{ quiz.chapter_name }} - {{ quiz.subject_name }}</p>
            <div class="row mt-3">
              <div class="col-md-4">
                <div class="d-flex align-items-center justify-content-center">
                  <i class="fas fa-clock me-2 text-info"></i>
                  <span>Duration: {{ quiz.time_duration }} minutes</span>
                </div>
              </div>
              <div class="col-md-4">
                <div class="d-flex align-items-center justify-content-center">
                  <i class="fas fa-question-circle me-2 text-success"></i>
                  <span>Questions: {{ questions.length }}</span>
                </div>
              </div>
              <div class="col-md-4">
                <div class="d-flex align-items-center justify-content-center" v-if="timeRemaining > 0">
                  <i class="fas fa-stopwatch me-2 text-warning"></i>
                  <span class="fw-bold" :class="timeRemaining < 300 ? 'text-danger' : 'text-warning'">
                    {{ formatTime(timeRemaining) }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- Quiz Questions -->
        <div v-if="!quizStarted" class="card shadow">
          <div class="card-body text-center py-5">
            <i class="fas fa-play-circle fa-4x text-primary mb-3"></i>
            <h4>Ready to Start?</h4>
            <p class="text-muted mb-4">
              You have {{ quiz.time_duration }} minutes to complete {{ questions.length }} questions.
              <br>Once you start, the timer cannot be paused.
            </p>
            <button class="btn btn-primary btn-lg" @click="startQuiz">
              <i class="fas fa-play me-2"></i>
              Start Quiz
            </button>
          </div>
        </div>
        
        <div v-else-if="!quizCompleted">
          <div class="card shadow mb-3" v-for="(question, index) in questions" :key="question.id">
            <div class="card-body">
              <div class="d-flex justify-content-between align-items-center mb-3">
                <h6 class="text-primary mb-0">Question {{ index + 1 }} of {{ questions.length }}</h6>
                <div class="progress" style="width: 200px;">
                  <div class="progress-bar" :style="{ width: ((index + 1) / questions.length) * 100 + '%' }"></div>
                </div>
              </div>
              
              <p class="fs-6 mb-3">{{ question.question_statement }}</p>
              
              <div class="row">
                <div class="col-md-6 mb-2">
                  <div class="form-check">
                    <input
                      class="form-check-input"
                      type="radio"
                      :name="`question${question.id}`"
                      :id="`q${question.id}_opt1`"
                      :value="1"
                      v-model="answers[question.id]"
                    >
                    <label class="form-check-label" :for="`q${question.id}_opt1`">
                      A) {{ question.option1 }}
                    </label>
                  </div>
                </div>
                
                <div class="col-md-6 mb-2">
                  <div class="form-check">
                    <input
                      class="form-check-input"
                      type="radio"
                      :name="`question${question.id}`"
                      :id="`q${question.id}_opt2`"
                      :value="2"
                      v-model="answers[question.id]"
                    >
                    <label class="form-check-label" :for="`q${question.id}_opt2`">
                      B) {{ question.option2 }}
                    </label>
                  </div>
                </div>
                
                <div class="col-md-6 mb-2" v-if="question.option3">
                  <div class="form-check">
                    <input
                      class="form-check-input"
                      type="radio"
                      :name="`question${question.id}`"
                      :id="`q${question.id}_opt3`"
                      :value="3"
                      v-model="answers[question.id]"
                    >
                    <label class="form-check-label" :for="`q${question.id}_opt3`">
                      C) {{ question.option3 }}
                    </label>
                  </div>
                </div>
                
                <div class="col-md-6 mb-2" v-if="question.option4">
                  <div class="form-check">
                    <input
                      class="form-check-input"
                      type="radio"
                      :name="`question${question.id}`"
                      :id="`q${question.id}_opt4`"
                      :value="4"
                      v-model="answers[question.id]"
                    >
                    <label class="form-check-label" :for="`q${question.id}_opt4`">
                      D) {{ question.option4 }}
                    </label>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- Submit Button -->
          <div class="card shadow">
            <div class="card-body text-center">
              <div class="mb-3">
                <small class="text-muted">
                  Answered: {{ Object.keys(answers).length }} of {{ questions.length }} questions
                </small>
              </div>
              <button
                class="btn btn-success btn-lg"
                @click="submitQuiz"
                :disabled="submitting"
              >
                <span v-if="submitting" class="spinner-border spinner-border-sm me-2"></span>
                <i class="fas fa-check me-2" v-else></i>
                {{ submitting ? 'Submitting...' : 'Submit Quiz' }}
              </button>
            </div>
          </div>
        </div>
        
        <!-- Quiz Results -->
        <div v-else class="card shadow">
          <div class="card-body text-center py-5">
            <i class="fas fa-trophy fa-4x text-warning mb-3"></i>
            <h3>Quiz Completed!</h3>
            <div class="row mt-4">
              <div class="col-md-4">
                <h4 class="text-primary">{{ result.score }}</h4>
                <p class="text-muted">Correct Answers</p>
              </div>
              <div class="col-md-4">
                <h4 class="text-info">{{ result.total }}</h4>
                <p class="text-muted">Total Questions</p>
              </div>
              <div class="col-md-4">
                <h4 class="text-success">{{ Math.round(result.percentage) }}%</h4>
                <p class="text-muted">Score Percentage</p>
              </div>
            </div>
            
            <div class="mt-4">
              <router-link to="/dashboard" class="btn btn-primary me-3">
                <i class="fas fa-home me-2"></i>
                Back to Dashboard
              </router-link>
              <router-link to="/my-scores" class="btn btn-outline-primary">
                <i class="fas fa-chart-bar me-2"></i>
                View All Scores
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  
  <div v-else class="container py-4">
    <div class="text-center">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
      <p class="mt-3">Loading quiz...</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

interface Quiz {
  id: number
  title: string
  time_duration: number
  chapter_name: string
  subject_name: string
}

interface Question {
  id: number
  question_statement: string
  option1: string
  option2: string
  option3: string
  option4: string
}

const route = useRoute()
const router = useRouter()
const quizId = route.params.quizId

const quiz = ref<Quiz | null>(null)
const questions = ref<Question[]>([])
const answers = ref<Record<number, number>>({})
const quizStarted = ref(false)
const quizCompleted = ref(false)
const timeRemaining = ref(0)
const submitting = ref(false)
const result = ref<any>(null)

let timer: number | null = null
let startTime: number = 0

const loadQuiz = async () => {
  try {
        const quizResponse = await axios.get(`/api/quizzes/${quizId}`)
    quiz.value = quizResponse.data

    const questionsResponse = await axios.get(`/api/quizzes/${quizId}/questions`)
    questions.value = questionsResponse.data
  } catch (error) {
    console.error('Error loading quiz:', error)
    router.push('/dashboard')
  }
}

const startQuiz = () => {
  quizStarted.value = true
  startTime = Date.now()
      timeRemaining.value = quiz.value!.time_duration * 60
  
  timer = setInterval(() => {
    timeRemaining.value--
    if (timeRemaining.value <= 0) {
      autoSubmitQuiz()
    }
  }, 1000)
}

const formatTime = (seconds: number) => {
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}

const submitQuiz = async () => {
  if (!confirm('Are you sure you want to submit your quiz? You cannot change your answers after submission.')) {
    return
  }
  
  await processSubmission()
}

const autoSubmitQuiz = async () => {
  alert('Time\'s up! Your quiz will be automatically submitted.')
  await processSubmission()
}

const processSubmission = async () => {
  try {
    submitting.value = true
    
    if (timer) {
      clearInterval(timer)
      timer = null
    }
    
    const timeTaken = Math.floor((Date.now() - startTime) / 1000)
    
    const response = await axios.post(`/api/quizzes/${quizId}/attempt`, {
      answers: answers.value,
      time_taken: timeTaken
    })
    
    result.value = response.data
    quizCompleted.value = true
  } catch (error: any) {
    alert(error.response?.data?.error || 'Error submitting quiz')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  loadQuiz()
})

onUnmounted(() => {
  if (timer) {
    clearInterval(timer)
  }
})
</script>

<style scoped>
.form-check {
  padding: 0.75rem;
  border-radius: 8px;
  transition: background-color 0.3s ease;
}

.form-check:hover {
  background-color: rgba(0, 123, 255, 0.05);
}

.form-check-input:checked + .form-check-label {
  color: #007bff;
  font-weight: 500;
}

.card {
  border-radius: 15px;
}

.progress {
  height: 8px;
  border-radius: 4px;
}

.text-danger {
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0% { opacity: 1; }
  50% { opacity: 0.5; }
  100% { opacity: 1; }
}
</style>