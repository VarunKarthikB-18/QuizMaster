<template>
  <div class="container-fluid py-4">
    <div class="row">
      <div class="col-12">
        <div class="d-flex justify-content-between align-items-center mb-4">
          <div>
            <h1 class="h2 text-primary">
              <i class="fas fa-chart-bar me-2"></i>
              My Quiz Scores
            </h1>
            <p class="text-muted">Track your quiz performance over time</p>
          </div>
          <button class="btn btn-outline-primary" @click="exportScores">
            <i class="fas fa-download me-2"></i>
            Export CSV
          </button>
        </div>
      </div>
    </div>
    
    <!-- Performance Summary -->
    <div class="row mb-4" v-if="scores.length > 0">
      <div class="col-xl-3 col-md-6 mb-4">
        <div class="card bg-primary text-white shadow h-100">
          <div class="card-body">
            <div class="row no-gutters align-items-center">
              <div class="col mr-2">
                <div class="text-xs font-weight-bold text-uppercase mb-1">Total Attempts</div>
                <div class="h5 mb-0 font-weight-bold">{{ scores.length }}</div>
              </div>
              <div class="col-auto">
                <i class="fas fa-clipboard-check fa-2x"></i>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="col-xl-3 col-md-6 mb-4">
        <div class="card bg-success text-white shadow h-100">
          <div class="card-body">
            <div class="row no-gutters align-items-center">
              <div class="col mr-2">
                <div class="text-xs font-weight-bold text-uppercase mb-1">Average Score</div>
                <div class="h5 mb-0 font-weight-bold">{{ averageScore }}%</div>
              </div>
              <div class="col-auto">
                <i class="fas fa-chart-line fa-2x"></i>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="col-xl-3 col-md-6 mb-4">
        <div class="card bg-info text-white shadow h-100">
          <div class="card-body">
            <div class="row no-gutters align-items-center">
              <div class="col mr-2">
                <div class="text-xs font-weight-bold text-uppercase mb-1">Best Score</div>
                <div class="h5 mb-0 font-weight-bold">{{ bestScore }}%</div>
              </div>
              <div class="col-auto">
                <i class="fas fa-trophy fa-2x"></i>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="col-xl-3 col-md-6 mb-4">
        <div class="card bg-warning text-white shadow h-100">
          <div class="card-body">
            <div class="row no-gutters align-items-center">
              <div class="col mr-2">
                <div class="text-xs font-weight-bold text-uppercase mb-1">Subjects Covered</div>
                <div class="h5 mb-0 font-weight-bold">{{ uniqueSubjects }}</div>
              </div>
              <div class="col-auto">
                <i class="fas fa-book fa-2x"></i>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Scores Table -->
    <div class="row">
      <div class="col-12">
        <div class="card shadow">
          <div class="card-header bg-light">
            <h5 class="card-title mb-0">
              <i class="fas fa-list me-2"></i>
              Quiz Attempt History
            </h5>
          </div>
          <div class="card-body">
            <div class="table-responsive" v-if="scores.length > 0">
              <table class="table table-hover">
                <thead class="table-light">
                  <tr>
                    <th>Quiz</th>
                    <th>Subject/Chapter</th>
                    <th>Score</th>
                    <th>Percentage</th>
                    <th>Date Attempted</th>
                    <th>Time Taken</th>
                    <th>Performance</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="score in sortedScores" :key="score.id">
                    <td>
                      <strong>{{ score.quiz_title }}</strong>
                    </td>
                    <td>
                      <small class="text-muted">
                        {{ score.subject_name }}<br>
                        {{ score.chapter_name }}
                      </small>
                    </td>
                    <td>
                      <span class="fw-bold">{{ score.score }}/{{ score.total_questions }}</span>
                    </td>
                    <td>
                      <span class="badge" :class="getPercentageBadgeClass(score.percentage)">
                        {{ Math.round(score.percentage) }}%
                      </span>
                    </td>
                    <td>{{ formatDate(score.attempt_date) }}</td>
                    <td>
                      <small class="text-muted">
                        {{ formatTime(score.time_taken) }}
                      </small>
                    </td>
                    <td>
                      <i class="fas" :class="getPerformanceIcon(score.percentage)"></i>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            
            <div v-else class="text-center py-5">
              <i class="fas fa-chart-bar fa-3x text-muted mb-3"></i>
              <h5 class="text-muted">No Quiz Attempts Yet</h5>
              <p class="text-muted">Start taking quizzes to see your performance here</p>
              <router-link to="/dashboard" class="btn btn-primary">
                <i class="fas fa-play me-2"></i>
                Take Your First Quiz
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'

interface Score {
  id: number
  quiz_title: string
  chapter_name: string
  subject_name: string
  score: number
  total_questions: number
  percentage: number
  attempt_date: string
  time_taken: number
}

const scores = ref<Score[]>([])

const sortedScores = computed(() => {
  return [...scores.value].sort((a, b) => 
    new Date(b.attempt_date).getTime() - new Date(a.attempt_date).getTime()
  )
})

const averageScore = computed(() => {
  if (scores.value.length === 0) return 0
  const sum = scores.value.reduce((acc, score) => acc + score.percentage, 0)
  return Math.round(sum / scores.value.length)
})

const bestScore = computed(() => {
  if (scores.value.length === 0) return 0
  return Math.round(Math.max(...scores.value.map(score => score.percentage)))
})

const uniqueSubjects = computed(() => {
  const subjects = new Set(scores.value.map(score => score.subject_name))
  return subjects.size
})

const loadScores = async () => {
  try {
    const response = await axios.get('/api/my-scores')
    scores.value = response.data
  } catch (error) {
    console.error('Error loading scores:', error)
  }
}

const exportScores = async () => {
  try {
    const response = await fetch('/api/export-csv', {
      method: 'POST',
      headers: {
        'Accept': 'application/json',
      },
    })
    if (!response.ok) {
      throw new Error('Failed to export CSV')
    }
    const data = await response.json()
    alert(data.message || 'CSV export sent to your email!')
  } catch (error) {
    console.error('Error exporting CSV:', error)
    alert('Failed to export CSV')
  }
}

const getPercentageBadgeClass = (percentage: number) => {
  if (percentage >= 80) return 'bg-success'
  if (percentage >= 60) return 'bg-warning'
  return 'bg-danger'
}

const getPerformanceIcon = (percentage: number) => {
  if (percentage >= 80) return 'fa-star text-success'
  if (percentage >= 60) return 'fa-star-half-alt text-warning'
  return 'fa-times text-danger'
}

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleDateString()
}

const formatTime = (seconds: number) => {
  if (!seconds) return 'N/A'
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}m ${secs}s`
}

onMounted(() => {
  loadScores()
})
</script>

<style scoped>
.text-xs {
  font-size: 0.75rem;
}

.bg-primary {
  background: linear-gradient(45deg, #007bff, #0056b3) !important;
}

.bg-success {
  background: linear-gradient(45deg, #28a745, #20c997) !important;
}

.bg-info {
  background: linear-gradient(45deg, #17a2b8, #138496) !important;
}

.bg-warning {
  background: linear-gradient(45deg, #ffc107, #e0a800) !important;
}

.table-hover tbody tr:hover {
  background-color: rgba(0, 123, 255, 0.05);
}

.card {
  border-radius: 15px;
}
</style>