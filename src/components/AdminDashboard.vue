<template>
  <div class="container-fluid py-4">
    <div class="row">
      <div class="col-12">
        <div class="d-flex justify-content-between align-items-center mb-4">
          <div>
            <h1 class="h2 text-primary">
              <i class="fas fa-tachometer-alt me-2"></i>
              Admin Dashboard
            </h1>
            <p class="text-muted">Manage your quiz platform</p>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Stats Cards -->
    <div class="row mb-4">
      <div class="col-xl-3 col-md-6 mb-4">
        <div class="card bg-primary text-white shadow h-100" style="cursor:pointer" @click="openUserListModal">
          <div class="card-body">
            <div class="row no-gutters align-items-center">
              <div class="col mr-2">
                <div class="text-xs font-weight-bold text-uppercase mb-1">Total Users</div>
                <div class="h5 mb-0 font-weight-bold">{{ stats.total_users }}</div>
              </div>
              <div class="col-auto">
                <i class="fas fa-users fa-2x"></i>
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
                <div class="text-xs font-weight-bold text-uppercase mb-1">Total Subjects</div>
                <div class="h5 mb-0 font-weight-bold">{{ stats.total_subjects }}</div>
              </div>
              <div class="col-auto">
                <i class="fas fa-book fa-2x"></i>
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
                <div class="text-xs font-weight-bold text-uppercase mb-1">Total Quizzes</div>
                <div class="h5 mb-0 font-weight-bold">{{ stats.total_quizzes }}</div>
              </div>
              <div class="col-auto">
                <i class="fas fa-question-circle fa-2x"></i>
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
                <div class="text-xs font-weight-bold text-uppercase mb-1">Total Attempts</div>
                <div class="h5 mb-0 font-weight-bold">{{ stats.total_attempts }}</div>
              </div>
              <div class="col-auto">
                <i class="fas fa-chart-line fa-2x"></i>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Quick Actions -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="card shadow">
          <div class="card-header bg-light">
            <div class="d-flex justify-content-between align-items-center">
              <h5 class="card-title mb-0">
                <i class="fas fa-bolt me-2"></i>
                Quick Actions
              </h5>
              <div class="d-flex align-items-center">
                <div class="input-group me-3" style="max-width: 300px;">
                  <span class="input-group-text">
                    <i class="fas fa-search"></i>
                  </span>
                  <input
                    type="text"
                    class="form-control"
                    placeholder="Search subjects, chapters, quizzes, or users..."
                    v-model="searchQuery"
                    @input="performSearch"
                  >
                  <button 
                    class="btn btn-outline-secondary" 
                    type="button"
                    @click="clearSearch"
                    v-if="searchQuery"
                  >
                    <i class="fas fa-times"></i>
                  </button>
                </div>
              </div>
            </div>
          </div>
          <div class="card-body">
            <!-- Search Results -->
            <div v-if="searchQuery && searchResults.length > 0" class="mb-4">
              <h6 class="text-primary mb-3">
                <i class="fas fa-search me-2"></i>
                Search Results ({{ searchResults.length }} found)
              </h6>
              <div class="row">
                <div class="col-lg-4 col-md-6 mb-4" v-for="result in searchResults" :key="`${result.type}-${result.id}`">
                  <div class="card h-100 border-0 shadow-sm search-result-card">
                    <div class="card-body d-flex flex-column">
                      <div class="d-flex align-items-center mb-2">
                        <span class="badge me-2" :class="getBadgeClass(result.type)">
                          {{ result.type }}
                        </span>
                        <h6 class="card-title text-primary mb-0">
                          {{ result.name }}
                        </h6>
                      </div>
                      <p class="card-text text-muted flex-grow-1">{{ result.description }}</p>
                      <div class="mt-auto">
                        <small class="text-muted d-block mb-2">
                          <i class="fas fa-map-marker-alt me-1"></i>
                          {{ result.path }}
                        </small>
                        <template v-if="result.type === 'Quiz'">
                          <div class="alert alert-info p-2 mb-0">
                            <div><strong>Quiz Title:</strong> {{ result.name }}</div>
                            <div><strong>Subject:</strong> {{ result.subject_name || '-' }}</div>
                            <div><strong>Chapter:</strong> {{ result.chapter_name || '-' }}</div>
                            <div><strong>Remarks:</strong> {{ result.description || '-' }}</div>
                            <div><strong>Quiz ID:</strong> {{ result.id }}</div>
                          </div>
                        </template>
                        <template v-else-if="result.type === 'Chapter'">
                          <div class="alert alert-success p-2 mb-0">
                            <div><strong>Chapter Name:</strong> {{ result.name }}</div>
                            <div><strong>Subject:</strong> {{ result.subject_name || '-' }}</div>
                            <div><strong>Description:</strong> {{ result.description || '-' }}</div>
                            <div><strong>Chapter ID:</strong> {{ result.id }}</div>
                          </div>
                        </template>
                        <template v-else-if="result.type === 'Subject'">
                          <div class="alert alert-warning p-2 mb-0">
                            <div><strong>Subject Name:</strong> {{ result.name }}</div>
                            <div><strong>Description:</strong> {{ result.description || '-' }}</div>
                            <div><strong>Subject ID:</strong> {{ result.id }}</div>
                          </div>
                        </template>
                        <template v-else>
                          <button class="btn btn-primary btn-sm w-100" @click="navigateToResult(result)">
                            <i class="fas fa-eye me-1"></i>
                            View Details
                          </button>
                        </template>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- No Search Results -->
            <div v-if="searchQuery && searchResults.length === 0" class="text-center py-4">
              <i class="fas fa-search fa-2x text-muted mb-3"></i>
              <h5 class="text-muted">No Results Found</h5>
              <p class="text-muted">Try adjusting your search terms or use the quick actions below.</p>
            </div>
            
            <!-- Quick Actions (when no search) -->
            <div v-if="!searchQuery">
              <div class="row">
                <div class="col-lg-4 col-md-6 mb-3">
                  <router-link to="/admin/subjects" class="btn btn-outline-primary w-100 h-100 d-flex flex-column align-items-center justify-content-center py-4">
                    <i class="fas fa-book fa-2x mb-2"></i>
                    <span>Manage Subjects</span>
                  </router-link>
                </div>
                
                <div class="col-lg-4 col-md-6 mb-3">
                  <button class="btn btn-outline-success w-100 h-100 d-flex flex-column align-items-center justify-content-center py-4" @click="openAllScoresModal">
                    <i class="fas fa-chart-bar fa-2x mb-2"></i>
                    <span>View All Quiz Scores</span>
                  </button>
                </div>
                
                <div class="col-lg-4 col-md-6 mb-3">
                  <button class="btn btn-outline-info w-100 h-100 d-flex flex-column align-items-center justify-content-center py-4" @click="openScoreChartsModal">
                    <i class="fas fa-chart-line fa-2x mb-2"></i>
                    <span>View Score Charts</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Recent Activity -->
    <div class="row">
      <div class="col-12">
        <div class="card shadow">
          <div class="card-header bg-light">
            <h5 class="card-title mb-0">
              <i class="fas fa-clock me-2"></i>
              Recent Activity
            </h5>
          </div>
          <div class="card-body">
            <div v-if="recentActivity.length > 0" class="table-responsive">
              <table class="table table-hover">
                <thead>
                  <tr>
                    <th>User</th>
                    <th>Quiz</th>
                    <th>Score</th>
                    <th>Percentage</th>
                    <th>Date</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in recentActivity" :key="item.user + item.quiz + item.date">
                    <td>{{ item.user }}</td>
                    <td>{{ item.quiz }}</td>
                    <td>{{ item.score }} / {{ item.total_questions }}</td>
                    <td>{{ Math.round(item.percentage) }}%</td>
                    <td>
                      {{ new Date(item.date).toLocaleDateString('en-IN', { timeZone: 'Asia/Kolkata' }) }}
                      <span class="text-muted" style="font-size:0.85em;">(IST)</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            <div v-else class="text-center py-4">
              <i class="fas fa-chart-line fa-3x text-muted mb-3"></i>
              <h5 class="text-muted">No recent activity found.</h5>
              <p class="text-muted">Recent user activities and quiz attempts will be displayed here.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- User List Modal -->
    <div class="modal fade" id="userListModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">User List</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <table class="table table-hover">
              <thead>
                <tr>
                  <th>Username</th>
                  <th>Email</th>
                  <th>Full Name</th>
                  <th>Qualification</th>
                  <th>Date of Birth</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="users.length === 0">
                  <td colspan="6" class="text-center text-muted">No users found.</td>
                </tr>
                <tr v-for="user in users" :key="user.id">
                  <td>{{ user.username }}</td>
                  <td>{{ user.email }}</td>
                  <td>{{ user.full_name }}</td>
                  <td>{{ user.qualification }}</td>
                  <td>{{ user.dob ? new Date(user.dob).toLocaleDateString() : '' }}</td>
                  <td>
                    <button class="btn btn-sm btn-danger" @click="deleteUser(user.id)">
                      <i class="fas fa-trash"></i> Delete
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
    
    <!-- All Quiz Scores Modal -->
    <div class="modal fade" id="allScoresModal" tabindex="-1">
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">All Quiz Scores</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <div>
                <h6 class="text-muted">Total Attempts: {{ allScores.length }}</h6>
              </div>
              <div class="d-flex gap-2">
                <select class="form-select form-select-sm" v-model="selectedQuiz" @change="filterScores">
                  <option value="">All Quizzes</option>
                  <option v-for="quiz in uniqueQuizzes" :key="quiz.id" :value="quiz.id">
                    {{ quiz.title }}
                  </option>
                </select>
                <select class="form-select form-select-sm" v-model="selectedUser" @change="filterScores">
                  <option value="">All Users</option>
                  <option v-for="user in uniqueUsers" :key="user.id" :value="user.id">
                    {{ user.full_name }}
                  </option>
                </select>
              </div>
            </div>
            
            <div v-if="filteredScores.length > 0" class="table-responsive">
              <table class="table table-hover">
                <thead class="table-light">
                  <tr>
                    <th>User</th>
                    <th>Quiz</th>
                    <th>Subject/Chapter</th>
                    <th>Score</th>
                    <th>Percentage</th>
                    <th>Time Taken</th>
                    <th>Date</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="score in filteredScores" :key="score.id">
                    <td>
                      <strong>{{ score.user_name }}</strong>
                      <br>
                      <small class="text-muted">{{ score.user_email }}</small>
                    </td>
                    <td>
                      <strong>{{ score.quiz_title }}</strong>
                    </td>
                    <td>
                      <small class="text-muted">
                        {{ score.subject_name }} / {{ score.chapter_name }}
                      </small>
                    </td>
                    <td>
                      <span class="badge" :class="getScoreBadgeClass(score.percentage)">
                        {{ score.score }}/{{ score.total_questions }}
                      </span>
                    </td>
                    <td>
                      <strong :class="getScoreTextClass(score.percentage)">
                        {{ Math.round(score.percentage) }}%
                      </strong>
                    </td>
                    <td>
                      <span v-if="score.time_taken">
                        {{ formatTime(score.time_taken) }}
                      </span>
                      <span v-else class="text-muted">N/A</span>
                    </td>
                    <td>
                      <small>
                        {{ new Date(score.attempt_date).toLocaleDateString() }}
                        <br>
                        <span class="text-muted">
                          {{ new Date(score.attempt_date).toLocaleTimeString() }}
                        </span>
                      </small>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            
            <div v-else class="text-center py-4">
              <i class="fas fa-chart-bar fa-2x text-muted mb-3"></i>
              <h5 class="text-muted">No Scores Found</h5>
              <p class="text-muted">No quiz attempts match your current filters.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Score Charts Modal -->
    <div class="modal fade" id="scoreChartsModal" tabindex="-1">
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Quiz Performance Analytics</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="row mb-4">
              <div class="col-md-6">
                <div class="card">
                  <div class="card-header">
                    <h6 class="mb-0">Average Scores by Quiz</h6>
                  </div>
                  <div class="card-body">
                    <!-- Replace the progress bars with a Bar chart -->
                    <div v-if="quizAverageScores.length > 0" class="chart-container">
                      <Bar :data="quizBarData" :options="quizBarOptions" />
                    </div>
                    <div v-else class="text-center py-3">
                      <i class="fas fa-chart-bar fa-2x text-muted mb-2"></i>
                      <p class="text-muted mb-0">No quiz data available</p>
                    </div>
                  </div>
                </div>
              </div>
              
              <div class="col-md-6">
                <div class="card">
                  <div class="card-header">
                    <h6 class="mb-0">Top Performers</h6>
                  </div>
                  <div class="card-body">
                    <div v-if="topPerformers.length > 0" class="chart-container">
                      <div v-for="(performer, index) in topPerformers" :key="performer.user_id" class="d-flex align-items-center mb-2">
                        <div class="me-3">
                          <span class="badge bg-primary rounded-circle">{{ index + 1 }}</span>
                        </div>
                        <div class="flex-grow-1">
                          <div class="fw-bold">{{ performer.user_name }}</div>
                          <small class="text-muted">{{ performer.quiz_title }}</small>
                        </div>
                        <div class="text-end">
                          <span class="badge" :class="getScoreBadgeClass(performer.percentage)">
                            {{ Math.round(performer.percentage) }}%
                          </span>
                        </div>
                      </div>
                    </div>
                    <div v-else class="text-center py-3">
                      <i class="fas fa-trophy fa-2x text-muted mb-2"></i>
                      <p class="text-muted mb-0">No performance data available</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <div class="row">
              <div class="col-md-6">
                <div class="card">
                  <div class="card-header">
                    <h6 class="mb-0">Score Distribution</h6>
                  </div>
                  <div class="card-body">
                    <div class="row text-center">
                      <div class="col-4">
                        <div class="border-end">
                          <div class="h4 text-success mb-1">{{ scoreDistribution.excellent }}</div>
                          <small class="text-muted">Excellent (80%+)</small>
                        </div>
                      </div>
                      <div class="col-4">
                        <div class="border-end">
                          <div class="h4 text-warning mb-1">{{ scoreDistribution.good }}</div>
                          <small class="text-muted">Good (60-79%)</small>
                        </div>
                      </div>
                      <div class="col-4">
                        <div class="h4 text-danger mb-1">{{ scoreDistribution.poor }}</div>
                        <small class="text-muted">Poor (<60%)</small>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              
              <div class="col-md-6">
                <div class="card">
                  <div class="card-header">
                    <h6 class="mb-0">Recent Activity</h6>
                  </div>
                  <div class="card-body">
                    <div v-if="recentScores.length > 0" class="chart-container">
                      <div v-for="score in recentScores" :key="score.id" class="d-flex align-items-center mb-2">
                        <div class="me-3">
                          <i class="fas fa-user-circle text-primary"></i>
                        </div>
                        <div class="flex-grow-1">
                          <div class="fw-bold">{{ score.user_name }}</div>
                          <small class="text-muted">{{ score.quiz_title }}</small>
                        </div>
                        <div class="text-end">
                          <div class="fw-bold" :class="getScoreTextClass(score.percentage)">
                            {{ Math.round(score.percentage) }}%
                          </div>
                        </div>
                      </div>
                    </div>
                    <div v-else class="text-center py-3">
                      <i class="fas fa-clock fa-2x text-muted mb-2"></i>
                      <p class="text-muted mb-0">No recent activity</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, onUnmounted } from 'vue'
import { Bar } from 'vue-chartjs'
import {
  Chart,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'

Chart.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend)
import axios from 'axios'
import eventBus from '../eventBus';

const stats = ref({
  total_users: 0,
  total_subjects: 0,
  total_quizzes: 0,
  total_attempts: 0
})

const users = ref<any[]>([])
const recentActivity = ref<any[]>([])
const searchQuery = ref('')
const searchResults = ref<any[]>([])
const allSubjects = ref<any[]>([])
const allChapters = ref<any[]>([])
const allQuizzes = ref<any[]>([])
const allScores = ref<any[]>([])
const selectedQuiz = ref('')
const selectedUser = ref('')
const filteredScores = ref<any[]>([])
const quizAverageScores = ref<any[]>([])
const topPerformers = ref<any[]>([])
const scoreDistribution = ref({ excellent: 0, good: 0, poor: 0 })
const recentScores = ref<any[]>([])

const loadStats = async () => {
  try {
    const response = await axios.get('/api/dashboard-stats')
    stats.value = response.data
  } catch (error) {
    console.error('Error loading stats:', error)
  }
}

const loadRecentActivity = async () => {
  try {
    const response = await axios.get('/api/recent-activity')
    recentActivity.value = response.data
  } catch (error) {
    console.error('Error loading recent activity:', error)
  }
}

const loadAllScores = async () => {
  try {
    const response = await axios.get('/api/all-scores')
    allScores.value = response.data
    filteredScores.value = response.data
  } catch (error) {
    console.error('Error loading all scores:', error)
  }
}

const loadAllDataForSearch = async () => {
  try {
    const subjectsResponse = await axios.get('/api/subjects')
    allSubjects.value = subjectsResponse.data
    
    const allChaptersData: any[] = []
    const allQuizzesData: any[] = []
    
    for (const subject of subjectsResponse.data) {
      const chaptersResponse = await axios.get(`/api/subjects/${subject.id}/chapters`)
      for (const chapter of chaptersResponse.data) {
        allChaptersData.push({
          ...chapter,
          subject_name: subject.name,
          subject_id: subject.id
        })
        
        const quizzesResponse = await axios.get(`/api/chapters/${chapter.id}/quizzes`)
        for (const quiz of quizzesResponse.data) {
          allQuizzesData.push({
            ...quiz,
            subject_name: subject.name,
            chapter_name: chapter.name,
            subject_id: subject.id,
            chapter_id: chapter.id
          })
        }
      }
    }
    
    allChapters.value = allChaptersData
    allQuizzes.value = allQuizzesData
  } catch (error) {
    console.error('Error loading data for search:', error)
  }
}

const openUserListModal = async () => {
  try {
    const response = await axios.get('/api/users')
    console.log('User list response:', response)
    users.value = response.data
    const modal = new (window as any).bootstrap.Modal(document.getElementById('userListModal'))
    modal.show()
  } catch (error: any) {
    console.error('Error loading users:', error, error?.response)
    alert('Error loading users')
  }
}

const openAllScoresModal = async () => {
  try {
    await loadAllScores()
    const modal = new (window as any).bootstrap.Modal(document.getElementById('allScoresModal'))
    modal.show()
  } catch (error) {
    console.error('Error opening all scores modal:', error)
    alert('Error loading scores data')
  }
}

const deleteUser = async (userId: number) => {
  if (!confirm('Are you sure you want to delete this user?')) return
  try {
    await axios.delete(`/api/users/${userId}`)
    users.value = users.value.filter(u => u.id !== userId)
    stats.value.total_users--
  } catch (error) {
    alert('Error deleting user')
  }
}

const filterScores = () => {
  let filtered = allScores.value
  
  if (selectedQuiz.value) {
    filtered = filtered.filter(score => score.quiz_id === parseInt(selectedQuiz.value))
  }
  
  if (selectedUser.value) {
    filtered = filtered.filter(score => score.user_id === parseInt(selectedUser.value))
  }
  
  filteredScores.value = filtered
}

const getScoreBadgeClass = (percentage: number) => {
  if (percentage >= 80) return 'bg-success'
  if (percentage >= 60) return 'bg-warning'
  return 'bg-danger'
}

const getScoreTextClass = (percentage: number) => {
  if (percentage >= 80) return 'text-success'
  if (percentage >= 60) return 'text-warning'
  return 'text-danger'
}

const formatTime = (seconds: number) => {
  const minutes = Math.floor(seconds / 60)
  const remainingSeconds = seconds % 60
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`
}

const performSearch = () => {
  if (!searchQuery.value.trim()) {
    searchResults.value = []
    return
  }
  
  const query = searchQuery.value.toLowerCase().trim()
  const results: any[] = []
  
      allSubjects.value.forEach(subject => {
    if (subject.name.toLowerCase().includes(query) || 
        subject.description.toLowerCase().includes(query)) {
      results.push({
        id: subject.id,
        name: subject.name,
        description: subject.description,
        type: 'Subject',
        subject_name: subject.name,
        path: `${subject.name}`,
        route: `/admin/subjects/${subject.id}/chapters`
      })
    }
  })
  
      allChapters.value.forEach(chapter => {
    if (chapter.name.toLowerCase().includes(query) || 
        chapter.description.toLowerCase().includes(query)) {
      results.push({
        id: chapter.id,
        name: chapter.name,
        description: chapter.description,
        type: 'Chapter',
        subject_name: chapter.subject_name,
        chapter_name: chapter.name,
        path: `${chapter.subject_name} > ${chapter.name}`,
        route: `/admin/subjects/${chapter.subject_id}/chapters/${chapter.id}/quizzes`
      })
    }
  })
  
      allQuizzes.value.forEach(quiz => {
    if (quiz.title.toLowerCase().includes(query) || 
        (quiz.remarks && quiz.remarks.toLowerCase().includes(query))) {
      results.push({
        id: quiz.id,
        name: quiz.title,
        description: quiz.remarks || 'No description available',
        type: 'Quiz',
        subject_name: quiz.subject_name,
        chapter_name: quiz.chapter_name,
        path: `${quiz.subject_name} > ${quiz.chapter_name} > ${quiz.title}`,
        route: `/admin/subjects/${quiz.subject_id}/chapters/${quiz.chapter_id}/quizzes`
      })
    }
  })
  
  // Search in users
  users.value.forEach(user => {
    if (user.username.toLowerCase().includes(query) || 
        user.full_name.toLowerCase().includes(query) ||
        user.email.toLowerCase().includes(query)) {
      results.push({
        id: user.id,
        name: user.full_name,
        description: `${user.username} (${user.email})`,
        type: 'User',
        path: `User`,
        route: `/admin/users/${user.id}`
      })
    }
  })
  
  searchResults.value = results
}

const clearSearch = () => {
  searchQuery.value = ''
  searchResults.value = []
}

const navigateToResult = (result: any) => {
  // For now, just show an alert. In a real implementation, you'd navigate to the route
  alert(`Navigate to: ${result.route}`)
}

const getBadgeClass = (type: string) => {
  switch (type) {
    case 'Subject':
      return 'bg-primary'
    case 'Chapter':
      return 'bg-success'
    case 'Quiz':
      return 'bg-info'
    case 'User':
      return 'bg-warning'
    default:
      return 'bg-secondary'
  }
}

// Computed properties for unique quizzes and users
const uniqueQuizzes = computed(() => {
  const quizMap = new Map()
  allScores.value.forEach(score => {
    if (!quizMap.has(score.quiz_id)) {
      quizMap.set(score.quiz_id, {
        id: score.quiz_id,
        title: score.quiz_title
      })
    }
  })
  return Array.from(quizMap.values())
})

const uniqueUsers = computed(() => {
  const userMap = new Map()
  allScores.value.forEach(score => {
    if (!userMap.has(score.user_id)) {
      userMap.set(score.user_id, {
        id: score.user_id,
        full_name: score.user_name
      })
    }
  })
  return Array.from(userMap.values())
})

const openScoreChartsModal = async () => {
  try {
    await loadChartData()
    const modal = new (window as any).bootstrap.Modal(document.getElementById('scoreChartsModal'))
    modal.show()
  } catch (error) {
    console.error('Error opening score charts modal:', error)
    alert('Error loading chart data')
  }
}

const loadChartData = async () => {
  try {
    const response = await axios.get('/api/all-scores')
    const scores = response.data
    
    // Calculate quiz average scores
    const quizAverages = new Map()
    scores.forEach((score: any) => {
      if (!quizAverages.has(score.quiz_id)) {
        quizAverages.set(score.quiz_id, {
          quiz_id: score.quiz_id,
          quiz_title: score.quiz_title,
          total_score: 0,
          count: 0
        })
      }
      const quiz = quizAverages.get(score.quiz_id)
      quiz.total_score += score.percentage
      quiz.count++
    })
    
    quizAverageScores.value = Array.from(quizAverages.values()).map(quiz => ({
      ...quiz,
      average_score: quiz.total_score / quiz.count
    }))
    
    // Calculate top performers (top 5 scores)
    topPerformers.value = scores
      .sort((a: any, b: any) => b.percentage - a.percentage)
      .slice(0, 5)
    
    // Calculate score distribution
    let excellent = 0, good = 0, poor = 0
    scores.forEach((score: any) => {
      if (score.percentage >= 80) excellent++
      else if (score.percentage >= 60) good++
      else poor++
    })
    
    scoreDistribution.value = { excellent, good, poor }
    
    // Get recent scores (last 5 attempts)
    recentScores.value = scores
      .sort((a: any, b: any) => new Date(b.attempt_date).getTime() - new Date(a.attempt_date).getTime())
      .slice(0, 5)
    
  } catch (error) {
    console.error('Error loading chart data:', error)
  }
}

const getScoreBarClass = (percentage: number) => {
  if (percentage >= 80) return 'bg-success'
  if (percentage >= 60) return 'bg-warning'
  return 'bg-danger'
}

const formatTimeAgo = (dateString: string) => {
  const date = new Date(dateString)
  const now = new Date()
  const diffInMinutes = Math.floor((now.getTime() - date.getTime()) / (1000 * 60))
  
  if (diffInMinutes < 1) return 'Just now'
  if (diffInMinutes < 60) return `${diffInMinutes}m ago`
  if (diffInMinutes < 1440) return `${Math.floor(diffInMinutes / 60)}h ago`
  return `${Math.floor(diffInMinutes / 1440)}d ago`
}

const quizBarData = computed(() => {
  return {
    labels: quizAverageScores.value.map(q => q.quiz_title),
    datasets: [
      {
        label: 'Average Score (%)',
        backgroundColor: '#007bff',
        data: quizAverageScores.value.map(q => Math.round(q.average_score)),
      }
    ]
  }
})

const quizBarOptions = {
  responsive: true,
  plugins: {
    legend: { display: false },
    title: { display: true, text: 'Average Scores by Quiz' }
  },
  scales: {
    y: { beginAtZero: true, max: 100, title: { display: true, text: 'Percentage (%)' } },
    x: { title: { display: true, text: 'Quiz' } }
  }
}

onMounted(() => {
  loadStats();
  loadRecentActivity();
  loadAllScores();
  loadAllDataForSearch();
  eventBus.on('refresh-dashboard-data', loadAllDataForSearch);
});
onUnmounted(() => {
  eventBus.off('refresh-dashboard-data', loadAllDataForSearch);
});
</script>

<style scoped>
.card {
  border-radius: 15px;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
}

.search-result-card {
  transition: all 0.3s ease;
  cursor: pointer;
}

.search-result-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15) !important;
}

.btn-outline-primary:hover,
.btn-outline-success:hover,
.btn-outline-info:hover,
.btn-outline-warning:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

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

.input-group {
  border-radius: 8px;
  overflow: hidden;
}

.input-group-text {
  background-color: #f8f9fa;
  border-color: #dee2e6;
}

.form-control:focus {
  border-color: #007bff;
  box-shadow: 0 0 0 0.2rem rgba(0, 123, 255, 0.25);
}
</style>