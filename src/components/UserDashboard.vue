<template>
  <div class="container-fluid py-4">
    <div class="row">
      <div class="col-12">
        <div class="d-flex justify-content-between align-items-center mb-4">
          <div>
            <h1 class="h2 text-primary">
              <i class="fas fa-tachometer-alt me-2"></i>
              My Dashboard
            </h1>
            <p class="text-muted">Welcome back! Ready for your next quiz?</p>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Stats Cards -->
    <div class="row mb-4">
      <div class="col-xl-3 col-md-6 mb-4">
        <div class="card bg-primary text-white shadow h-100">
          <div class="card-body">
            <div class="row no-gutters align-items-center">
              <div class="col mr-2">
                <div class="text-xs font-weight-bold text-uppercase mb-1">Quizzes Attempted</div>
                <div class="h5 mb-0 font-weight-bold">{{ stats.quizzes_attempted }}</div>
              </div>
              <div class="col-auto">
                <i class="fas fa-clipboard-check fa-2x"></i>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="col-xl-3 col-md-6 mb-4">
        <div class="card bg-success text-white shadow h-100" style="cursor:pointer" @click="openScoreModal">
          <div class="card-body">
            <div class="row no-gutters align-items-center">
              <div class="col mr-2">
                <div class="text-xs font-weight-bold text-uppercase mb-1">Average Score</div>
                <div class="h5 mb-0 font-weight-bold">{{ Math.round(stats.average_score) }}%</div>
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
                <div class="text-xs font-weight-bold text-uppercase mb-1">Available Subjects</div>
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
        <div class="card bg-warning text-white shadow h-100">
          <div class="card-body">
            <div class="row no-gutters align-items-center">
              <div class="col mr-2">
                <div class="text-xs font-weight-bold text-uppercase mb-1">Available Quizzes</div>
                <div class="h5 mb-0 font-weight-bold">{{ stats.total_quizzes }}</div>
              </div>
              <div class="col-auto">
                <i class="fas fa-question-circle fa-2x"></i>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Available Subjects -->
    <div class="row">
      <div class="col-12">
        <div class="card shadow">
          <div class="card-header bg-light">
            <div class="d-flex justify-content-between align-items-center">
              <h5 class="card-title mb-0">
                <i class="fas fa-book me-2"></i>
                Available Subjects
              </h5>
              <div class="d-flex align-items-center">
                <div class="input-group" style="max-width: 300px;">
                  <span class="input-group-text">
                    <i class="fas fa-search"></i>
                  </span>
                  <input
                    type="text"
                    class="form-control"
                    placeholder="Search subjects, chapters, or quizzes..."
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
                        <button class="btn btn-primary btn-sm w-100" @click="navigateToResult(result)">
                          <i class="fas fa-eye me-1"></i>
                          View Details
                        </button>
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
              <p class="text-muted">Try adjusting your search terms or browse all subjects below.</p>
            </div>
            
            <!-- All Subjects (when no search) -->
            <div v-if="!searchQuery">
              <div class="row" v-if="subjects.length > 0">
                <div class="col-lg-4 col-md-6 mb-4" v-for="subject in subjects" :key="subject.id">
                  <div class="card h-100 border-0 shadow-sm subject-card">
                    <div class="card-body d-flex flex-column">
                      <h6 class="card-title text-primary">
                        <i class="fas fa-book me-2"></i>
                        {{ subject.name }}
                      </h6>
                      <p class="card-text text-muted flex-grow-1">{{ subject.description }}</p>
                      <div class="mt-auto">
                        <small class="text-muted d-block mb-2">
                          <i class="fas fa-list me-1"></i>
                          {{ subject.chapters_count }} chapters available
                        </small>
                        <button class="btn btn-primary btn-sm w-100" @click="viewSubject(subject.id)">
                          <i class="fas fa-eye me-1"></i>
                          View Chapters
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              
              <div v-else class="text-center py-5">
                <i class="fas fa-book fa-3x text-muted mb-3"></i>
                <h5 class="text-muted">No Subjects Available</h5>
                <p class="text-muted">No subjects have been created yet. Check back later!</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    <!-- Score Modal -->
    <div class="modal fade" id="scoreModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Your Scores by Subject</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <Bar v-if="chartData" :data="chartData" :options="chartOptions" />
            <div v-else class="text-center text-muted">No score data available.</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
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

const router = useRouter()

const stats = ref({
  quizzes_attempted: 0,
  average_score: 0,
  total_subjects: 0,
  total_quizzes: 0
})

interface Subject {
  id: number
  name: string
  description: string
  chapters_count: number
}

const subjects = ref<Subject[]>([])
const chartData = ref<any>(null)
const chartOptions = ref<any>({
  responsive: true,
  plugins: {
    legend: { display: false },
    title: { display: true, text: 'Scores by Subject' }
  },
  scales: {
    y: { beginAtZero: true, max: 100, title: { display: true, text: 'Percentage (%)' } },
    x: { title: { display: true, text: 'Subject' } }
  }
})

const searchQuery = ref('')
const searchResults = ref<any[]>([])
const allChapters = ref<any[]>([])
const allQuizzes = ref<any[]>([])

const loadStats = async () => {
  try {
    const response = await axios.get('/api/dashboard-stats')
    stats.value = response.data
  } catch (error) {
    console.error('Error loading stats:', error)
  }
}

const loadSubjects = async () => {
  try {
    const response = await axios.get('/api/subjects')
    subjects.value = response.data
  } catch (error) {
    console.error('Error loading subjects:', error)
  }
}

const loadAllChaptersAndQuizzes = async () => {
  try {
    const subjectsResponse = await axios.get('/api/subjects')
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
    console.error('Error loading chapters and quizzes for search:', error)
  }
}

const performSearch = () => {
  if (!searchQuery.value.trim()) {
    searchResults.value = []
    return
  }
  
  const query = searchQuery.value.toLowerCase().trim()
  const results: any[] = []
  
  subjects.value.forEach(subject => {
    if (subject.name.toLowerCase().includes(query) || 
        subject.description.toLowerCase().includes(query)) {
      results.push({
        id: subject.id,
        name: subject.name,
        description: subject.description,
        type: 'Subject',
        path: `${subject.name}`,
        route: `/user/subjects/${subject.id}/chapters`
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
        path: `${chapter.subject_name} > ${chapter.name}`,
        route: `/user/subjects/${chapter.subject_id}/chapters/${chapter.id}/quizzes`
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
        path: `${quiz.subject_name} > ${quiz.chapter_name} > ${quiz.title}`,
        route: `/user/subjects/${quiz.subject_id}/chapters/${quiz.chapter_id}/quizzes/${quiz.id}`
      })
    }
  })
  
  searchResults.value = results
}

const clearSearch = () => {
  searchQuery.value = ''
  searchResults.value = []
}

const getBadgeClass = (type: string) => {
  switch (type) {
    case 'Subject':
      return 'bg-primary'
    case 'Chapter':
      return 'bg-success'
    case 'Quiz':
      return 'bg-info'
    default:
      return 'bg-secondary'
  }
}

const navigateToResult = (result: any) => {
  router.push(result.route)
}

const openScoreModal = async () => {
  try {
    const response = await axios.get('/api/my-scores')
    const subjectScores: Record<string, number[]> = {}
    response.data.forEach((score: any) => {
      if (score.subject_name && score.total_questions > 0) {
        if (!subjectScores[score.subject_name]) subjectScores[score.subject_name] = []
        subjectScores[score.subject_name].push((score.score / score.total_questions) * 100)
      }
    })
    const labels = Object.keys(subjectScores).sort()
    const data = labels.map(subj => {
      const arr = subjectScores[subj]
      return arr.length ? (arr.reduce((a, b) => a + b, 0) / arr.length) : 0
    })
    chartData.value = (labels.length > 0) ? {
      labels,
      datasets: [
        {
          label: 'Average Score (%)',
          backgroundColor: '#28a745',
          data
        }
      ]
    } : null
    const modal = new (window as any).bootstrap.Modal(document.getElementById('scoreModal'))
    modal.show()
  } catch (error) {
    chartData.value = null
    alert('Error loading score data')
  }
}

const viewSubject = (subjectId: number) => {
  router.push(`/user/subjects/${subjectId}/chapters`)
}

onMounted(() => {
  loadStats()
  loadSubjects()
  loadAllChaptersAndQuizzes()
})
</script>

<style scoped>
.subject-card {
  transition: all 0.3s ease;
  cursor: pointer;
}

.subject-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15) !important;
}

.search-result-card {
  transition: all 0.3s ease;
  cursor: pointer;
}

.search-result-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15) !important;
}

.card {
  border-radius: 15px;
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