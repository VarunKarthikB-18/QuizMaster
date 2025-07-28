import { createApp } from 'vue';
import { createRouter, createWebHistory } from 'vue-router';
import './style.css';
import 'bootstrap/dist/css/bootstrap.min.css';
import * as bootstrap from 'bootstrap/dist/js/bootstrap.bundle.min.js';
window.bootstrap = bootstrap;
import App from './App.vue';

import Login from './components/Login.vue';
import Register from './components/Register.vue';
import AdminDashboard from './components/AdminDashboard.vue';
import UserDashboard from './components/UserDashboard.vue';
import UserChapterView from './components/UserChapterView.vue';
import UserQuizView from './components/UserQuizView.vue';
import SubjectManagement from './components/SubjectManagement.vue';
import ChapterManagement from './components/ChapterManagement.vue';
import QuizManagement from './components/QuizManagement.vue';
import QuizAttempt from './components/QuizAttempt.vue';
import MyScores from './components/MyScores.vue';

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/login' },
    { path: '/login', component: Login },
    { path: '/register', component: Register },
    { path: '/admin', component: AdminDashboard },
    { path: '/dashboard', component: UserDashboard },
    { path: '/user/subjects/:subjectId/chapters', component: UserChapterView },
    { path: '/user/chapters/:chapterId/quizzes', component: UserQuizView },
    { path: '/admin/subjects', component: SubjectManagement },
    { path: '/admin/subjects/:subjectId/chapters', component: ChapterManagement },
    { path: '/admin/chapters/:chapterId/quizzes', component: QuizManagement },
    { path: '/quiz/:quizId', component: QuizAttempt },
    { path: '/my-scores', component: MyScores }
  ]
});

const app = createApp(App);
app.use(router);
app.mount('#app');
