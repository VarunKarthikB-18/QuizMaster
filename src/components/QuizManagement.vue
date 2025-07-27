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
                <li class="breadcrumb-item">Chapters</li>
                <li class="breadcrumb-item active">Quizzes</li>
              </ol>
            </nav>
            <h1 class="h2 text-primary">
              <i class="fas fa-question-circle me-2"></i>
              Quiz Management
            </h1>
            <p class="text-muted">Create and manage quizzes for the selected chapter</p>
          </div>
          <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#quizModal" @click="openAddModal">
            <i class="fas fa-plus me-2"></i>
            Add Quiz
          </button>
        </div>
      </div>
    </div>
    
    <!-- Quizzes List -->
    <div class="row">
      <div class="col-12">
        <div class="card shadow">
          <div class="card-body">
            <div class="table-responsive" v-if="quizzes.length > 0">
              <table class="table table-hover">
                <thead class="table-light">
                  <tr>
                    <th>Title</th>
                    <th>Quiz Date</th>
                    <th>Duration</th>
                    <th>Questions</th>
                    <th>Subject/Chapter</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="quiz in quizzes" :key="quiz.id">
                    <td>
                      <strong>{{ quiz.title }}</strong>
                    </td>
                    <td>{{ formatDateTime(quiz.date_of_quiz) }}</td>
                    <td>
                      <span class="badge bg-info">{{ quiz.time_duration }} min</span>
                    </td>
                    <td>
                      <span class="badge bg-success">{{ quiz.questions_count }} questions</span>
                    </td>
                    <td>
                      <small class="text-muted">
                        {{ quiz.subject_name }} / {{ quiz.chapter_name }}
                      </small>
                    </td>
                    <td>
                      <div class="btn-group" role="group">
                        <button class="btn btn-sm btn-outline-primary" @click="manageQuestions(quiz.id!)">
                          <i class="fas fa-list"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-warning" @click="openEditModal(quiz)">
                          <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-danger" @click="deleteQuiz(quiz.id!)">
                          <i class="fas fa-trash"></i>
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            
            <div v-else class="text-center py-5">
              <i class="fas fa-question-circle fa-3x text-muted mb-3"></i>
              <h5 class="text-muted">No Quizzes Created</h5>
              <p class="text-muted">Start by creating your first quiz for this chapter</p>
              <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#quizModal" @click="openAddModal">
                <i class="fas fa-plus me-2"></i>
                Create First Quiz
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Quiz Modal -->
    <div class="modal fade" id="quizModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ isEditing ? 'Edit Quiz' : 'Create Quiz' }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <form @submit.prevent="saveQuiz">
            <div class="modal-body">
              <div class="row">
                <div class="col-md-8 mb-3">
                  <label for="title" class="form-label">Quiz Title</label>
                  <input
                    type="text"
                    class="form-control"
                    id="title"
                    v-model="currentQuiz.title"
                    required
                    placeholder="Enter quiz title"
                  >
                </div>
                
                <div class="col-md-4 mb-3">
                  <label for="time_duration" class="form-label">Duration (minutes)</label>
                  <input
                    type="number"
                    class="form-control"
                    id="time_duration"
                    v-model="currentQuiz.time_duration"
                    required
                    min="1"
                    placeholder="30"
                  >
                </div>
              </div>
              
              <div class="mb-3">
                <label for="date_of_quiz" class="form-label">Quiz Date & Time</label>
                <input
                  type="datetime-local"
                  class="form-control"
                  id="date_of_quiz"
                  v-model="currentQuiz.date_of_quiz"
                  required
                >
              </div>
              
              <div class="mb-3">
                <label for="remarks" class="form-label">Remarks (Optional)</label>
                <textarea
                  class="form-control"
                  id="remarks"
                  v-model="currentQuiz.remarks"
                  rows="3"
                  placeholder="Any additional information about the quiz"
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
    
    <!-- Questions Management Modal -->
    <div class="modal fade" id="questionsModal" tabindex="-1">
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Manage Questions</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h6>Questions for: {{ selectedQuizTitle }}</h6>
              <button class="btn btn-sm btn-success" @click="openAddQuestionModal">
                <i class="fas fa-plus me-1"></i>
                Add Question
              </button>
            </div>
            
            <div v-if="questions.length > 0">
              <div class="accordion" id="questionsAccordion">
                <div class="accordion-item" v-for="(question, index) in questions" :key="question.id">
                  <h6 class="accordion-header">
                    <button
                      class="accordion-button collapsed"
                      type="button"
                      data-bs-toggle="collapse"
                      :data-bs-target="`#question${question.id}`"
                    >
                      Question {{ index + 1 }}: {{ question.question_statement.substring(0, 100) }}...
                    </button>
                  </h6>
                  <div :id="`question${question.id}`" class="accordion-collapse collapse" data-bs-parent="#questionsAccordion">
                    <div class="accordion-body">
                      <p><strong>Question:</strong> {{ question.question_statement }}</p>
                      <div class="row">
                        <div class="col-md-6">
                          <p><strong>Option 1:</strong> {{ question.option1 }}</p>
                          <p><strong>Option 2:</strong> {{ question.option2 }}</p>
                        </div>
                        <div class="col-md-6">
                          <p v-if="question.option3"><strong>Option 3:</strong> {{ question.option3 }}</p>
                          <p v-if="question.option4"><strong>Option 4:</strong> {{ question.option4 }}</p>
                        </div>
                      </div>
                      <p><strong>Correct Answer:</strong> Option {{ question.correct_option }}</p>
                      
                      <!-- Question Actions -->
                      <div class="mt-3">
                        <button class="btn btn-sm btn-outline-warning me-2" @click="openEditQuestionModal(question)">
                          <i class="fas fa-edit"></i> Edit
                        </button>
                        <button class="btn btn-sm btn-outline-danger" @click="deleteQuestion(question.id!)">
                          <i class="fas fa-trash"></i> Delete
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <div v-else class="text-center py-4">
              <i class="fas fa-question fa-2x text-muted mb-2"></i>
              <p class="text-muted">No questions added yet</p>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Add Question Modal -->
    <div class="modal fade" id="addQuestionModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Add Question</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <form @submit.prevent="saveQuestion">
            <div class="modal-body">
              <div class="mb-3">
                <label for="question_statement" class="form-label">Question Statement</label>
                <textarea
                  class="form-control"
                  id="question_statement"
                  v-model="currentQuestion.question_statement"
                  required
                  rows="3"
                  placeholder="Enter the question"
                ></textarea>
              </div>
              
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label for="option1" class="form-label">Option 1</label>
                  <input
                    type="text"
                    class="form-control"
                    id="option1"
                    v-model="currentQuestion.option1"
                    required
                    placeholder="Enter option 1"
                  >
                </div>
                
                <div class="col-md-6 mb-3">
                  <label for="option2" class="form-label">Option 2</label>
                  <input
                    type="text"
                    class="form-control"
                    id="option2"
                    v-model="currentQuestion.option2"
                    required
                    placeholder="Enter option 2"
                  >
                </div>
              </div>
              
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label for="option3" class="form-label">Option 3 (Optional)</label>
                  <input
                    type="text"
                    class="form-control"
                    id="option3"
                    v-model="currentQuestion.option3"
                    placeholder="Enter option 3"
                  >
                </div>
                
                <div class="col-md-6 mb-3">
                  <label for="option4" class="form-label">Option 4 (Optional)</label>
                  <input
                    type="text"
                    class="form-control"
                    id="option4"
                    v-model="currentQuestion.option4"
                    placeholder="Enter option 4"
                  >
                </div>
              </div>
              
              <div class="mb-3">
                <label for="correct_option" class="form-label">Correct Option</label>
                <select
                  class="form-select"
                  id="correct_option"
                  v-model="currentQuestion.correct_option"
                  required
                >
                  <option value="">Select correct option</option>
                  <option value="1">Option 1</option>
                  <option value="2">Option 2</option>
                  <option value="3" v-if="currentQuestion.option3">Option 3</option>
                  <option value="4" v-if="currentQuestion.option4">Option 4</option>
                </select>
              </div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
              <button type="submit" class="btn btn-success" :disabled="questionLoading">
                <span v-if="questionLoading" class="spinner-border spinner-border-sm me-2"></span>
                Add Question
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
    
    <!-- Edit Question Modal -->
    <div class="modal fade" id="editQuestionModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Edit Question</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <form @submit.prevent="updateQuestion">
            <div class="modal-body">
              <div class="mb-3">
                <label for="edit_question_statement" class="form-label">Question Statement</label>
                <textarea
                  class="form-control"
                  id="edit_question_statement"
                  v-model="currentQuestion.question_statement"
                  required
                  rows="3"
                  placeholder="Enter the question"
                ></textarea>
              </div>
              
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label for="edit_option1" class="form-label">Option 1</label>
                  <input
                    type="text"
                    class="form-control"
                    id="edit_option1"
                    v-model="currentQuestion.option1"
                    required
                    placeholder="Enter option 1"
                  >
                </div>
                
                <div class="col-md-6 mb-3">
                  <label for="edit_option2" class="form-label">Option 2</label>
                  <input
                    type="text"
                    class="form-control"
                    id="edit_option2"
                    v-model="currentQuestion.option2"
                    required
                    placeholder="Enter option 2"
                  >
                </div>
              </div>
              
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label for="edit_option3" class="form-label">Option 3 (Optional)</label>
                  <input
                    type="text"
                    class="form-control"
                    id="edit_option3"
                    v-model="currentQuestion.option3"
                    placeholder="Enter option 3"
                  >
                </div>
                
                <div class="col-md-6 mb-3">
                  <label for="edit_option4" class="form-label">Option 4 (Optional)</label>
                  <input
                    type="text"
                    class="form-control"
                    id="edit_option4"
                    v-model="currentQuestion.option4"
                    placeholder="Enter option 4"
                  >
                </div>
              </div>
              
              <div class="mb-3">
                <label for="edit_correct_option" class="form-label">Correct Option</label>
                <select
                  class="form-select"
                  id="edit_correct_option"
                  v-model="currentQuestion.correct_option"
                  required
                >
                  <option value="">Select correct option</option>
                  <option value="1">Option 1</option>
                  <option value="2">Option 2</option>
                  <option value="3" v-if="currentQuestion.option3">Option 3</option>
                  <option value="4" v-if="currentQuestion.option4">Option 4</option>
                </select>
              </div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
              <button type="submit" class="btn btn-warning" :disabled="questionLoading">
                <span v-if="questionLoading" class="spinner-border spinner-border-sm me-2"></span>
                Update Question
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

interface Quiz {
  id?: number
  title: string
  date_of_quiz: string
  time_duration: number
  remarks: string
  questions_count?: number
  chapter_name?: string
  subject_name?: string
}

interface Question {
  id?: number
  question_statement: string
  option1: string
  option2: string
  option3: string
  option4: string
  correct_option: number
}

const route = useRoute()
const chapterId = route.params.chapterId

const quizzes = ref<Quiz[]>([])
const questions = ref<Question[]>([])
const currentQuiz = ref<Quiz>({
  title: '',
  date_of_quiz: '',
  time_duration: 30,
  remarks: ''
})
const currentQuestion = ref<Question>({
  question_statement: '',
  option1: '',
  option2: '',
  option3: '',
  option4: '',
  correct_option: 1
})

const isEditing = ref(false)
const loading = ref(false)
const questionLoading = ref(false)
const selectedQuizId = ref<number | null>(null)
const selectedQuizTitle = ref('')

const loadQuizzes = async () => {
  try {
    const response = await axios.get(`/api/chapters/${chapterId}/quizzes`)
    quizzes.value = response.data
  } catch (error) {
    console.error('Error loading quizzes:', error)
  }
}

const loadQuestions = async (quizId: number) => {
  try {
    const response = await axios.get(`/api/quizzes/${quizId}/questions`)
    questions.value = response.data
  } catch (error) {
    console.error('Error loading questions:', error)
  }
}

const openAddModal = () => {
  isEditing.value = false
  currentQuiz.value = {
    title: '',
    date_of_quiz: '',
    time_duration: 30,
    remarks: ''
  }
}

const openEditModal = (quiz: Quiz) => {
  isEditing.value = true
  currentQuiz.value = { ...quiz }
  currentQuiz.value.date_of_quiz = quiz.date_of_quiz.slice(0, 16)
      const modal = document.getElementById('quizModal')
  if (modal) {
    const bsModal = (window as any).bootstrap.Modal.getOrCreateInstance(modal)
    bsModal.show()
  }
}

const saveQuiz = async () => {
  if (loading.value) return;
  try {
    loading.value = true
    let response
    if (isEditing.value && typeof currentQuiz.value.id === 'number') {
      response = await axios.put(`/api/chapters/${chapterId}/quizzes`, {
        id: currentQuiz.value.id,
        title: currentQuiz.value.title,
        date_of_quiz: currentQuiz.value.date_of_quiz,
        time_duration: currentQuiz.value.time_duration,
        remarks: currentQuiz.value.remarks
      })
    } else {
      response = await axios.post(`/api/chapters/${chapterId}/quizzes`, currentQuiz.value)
    }
    console.log('Save quiz response:', response)
    if (response.status === 200 || response.status === 201) {
      const modal = document.getElementById('quizModal')
      if (modal) {
        const bsModal = (window as any).bootstrap.Modal.getInstance(modal)
        bsModal?.hide()
      }
      await loadQuizzes()
      eventBus.emit('refresh-dashboard-data');
    } else {
      alert('Unexpected response from server')
    }
  } catch (error: any) {
    console.error('Error saving quiz:', error, error?.response)
    alert(error?.response?.data?.error || 'Error saving quiz')
  } finally {
    loading.value = false
  }
}

const deleteQuiz = async (quizId: number) => {
  if (!confirm('Are you sure you want to delete this quiz? This will also delete all associated questions.')) {
    return
  }
  try {
    await axios.delete(`/api/quizzes/${quizId}`)
    await loadQuizzes()
  } catch (error: any) {
    alert(error.response?.data?.error || 'Error deleting quiz')
  }
}

const manageQuestions = async (quizId: number) => {
  selectedQuizId.value = quizId
  const quiz = quizzes.value.find(q => q.id === quizId)
  selectedQuizTitle.value = quiz?.title || ''
  
  await loadQuestions(quizId)
  
  const modal = new (window as any).bootstrap.Modal(document.getElementById('questionsModal'))
  modal.show()
}

const openAddQuestionModal = () => {
  currentQuestion.value = {
    question_statement: '',
    option1: '',
    option2: '',
    option3: '',
    option4: '',
    correct_option: 1
  }
  
  const modal = new (window as any).bootstrap.Modal(document.getElementById('addQuestionModal'))
  modal.show()
}

const saveQuestion = async () => {
  try {
    questionLoading.value = true
    console.log('Saving question for quiz:', selectedQuizId.value, currentQuestion.value)
    await axios.post(`/api/quizzes/${selectedQuizId.value}/questions`, currentQuestion.value)
    const modal = document.getElementById('addQuestionModal')
    if (modal) {
      const bsModal = (window as any).bootstrap.Modal.getInstance(modal)
      bsModal?.hide()
    }
    await loadQuestions(selectedQuizId.value!)
    await loadQuizzes()
    eventBus.emit('refresh-dashboard-data');
  } catch (error: any) {
    alert(error.response?.data?.error || 'Error saving question')
  } finally {
    questionLoading.value = false
  }
}

const openEditQuestionModal = (question: Question) => {
  currentQuestion.value = { ...question }
  
  const modal = new (window as any).bootstrap.Modal(document.getElementById('editQuestionModal'))
  modal.show()
}

const updateQuestion = async () => {
  try {
    questionLoading.value = true
    console.log('Updating question:', currentQuestion.value)
    await axios.put(`/api/questions/${currentQuestion.value.id}`, currentQuestion.value)
    const modal = document.getElementById('editQuestionModal')
    if (modal) {
      const bsModal = (window as any).bootstrap.Modal.getInstance(modal)
      bsModal?.hide()
    }
    if (selectedQuizId.value) {
      await loadQuestions(selectedQuizId.value)
      await loadQuizzes()
      eventBus.emit('refresh-dashboard-data');
    }
  } catch (error: any) {
    alert(error.response?.data?.error || 'Error updating question')
  } finally {
    questionLoading.value = false
  }
}

const deleteQuestion = async (questionId: number) => {
  if (!confirm('Are you sure you want to delete this question? This will also delete all associated answers.')) {
    return
  }
  try {
    await axios.delete(`/api/questions/${questionId}`)
    if (selectedQuizId.value) {
      await loadQuestions(selectedQuizId.value)
      await loadQuizzes()
      eventBus.emit('refresh-dashboard-data');
    }
  } catch (error: any) {
    alert(error.response?.data?.error || 'Error deleting question')
  }
}

const formatDateTime = (dateString: string) => {
  return new Date(dateString).toLocaleString()
}

onMounted(() => {
  loadQuizzes()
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

.accordion-button:not(.collapsed) {
  background-color: rgba(13, 110, 253, 0.1);
  color: #0d6efd;
}
</style>