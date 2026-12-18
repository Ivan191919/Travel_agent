<script setup>
import { ref } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { aiRecommend } from '../composeble/api/api.js'

const store = useStore()
const router = useRouter()

const quiz = ref({
  character: 'амбиверт',
  energy: 'спокойный',
  budget: 'комфорт',
  climate: 'море',
  interests: [],
  duration_days: 7,
  people_count: 2,
  free_text: ''
})

const allInterests = [
  'пляж', 'релакс', 'активный', 'культура', 'гастрономия',
  'природа', 'экстрим', 'семейный', 'романтика', 'бюджетный',
  'люкс', 'ночная жизнь', 'история', 'йога', 'дайвинг', 'экзотика'
]

const loading = ref(false)
const error = ref('')
const result = ref(null)

function toggleInterest(tag) {
  const idx = quiz.value.interests.indexOf(tag)
  if (idx === -1) {
    quiz.value.interests.push(tag)
  } else {
    quiz.value.interests.splice(idx, 1)
  }
}

async function submitQuiz() {
  loading.value = true
  error.value = ''
  result.value = null
  try {
    const data = await aiRecommend(quiz.value)
    result.value = data
  } catch (e) {
    console.error(e)
    error.value = e?.response?.data?.detail || 'Не удалось получить рекомендации'
  } finally {
    loading.value = false
  }
}

function goToTour(id) {
  router.push(`/tour/${id}`)
}
</script>

<template>
  <div class="ai-quiz-page">
    <h1 class="ai-quiz-title">ИИ-подбор тура</h1>
    <p class="ai-quiz-subtitle">Ответьте на несколько вопросов — мы подберём направления под ваш характер и предпочтения</p>

    <div class="ai-quiz-form">
      <div class="ai-quiz-field">
        <label>Характер</label>
        <select v-model="quiz.character">
          <option value="интроверт">Интроверт</option>
          <option value="амбиверт">Амбиверт</option>
          <option value="экстраверт">Экстраверт</option>
        </select>
      </div>

      <div class="ai-quiz-field">
        <label>Энергия</label>
        <select v-model="quiz.energy">
          <option value="спокойный">Спокойный отдых</option>
          <option value="активный">Активный отдых</option>
        </select>
      </div>

      <div class="ai-quiz-field">
        <label>Бюджет</label>
        <select v-model="quiz.budget">
          <option value="эконом">Эконом</option>
          <option value="комфорт">Комфорт</option>
          <option value="люкс">Люкс</option>
        </select>
      </div>

      <div class="ai-quiz-field">
        <label>Климат / тип отдыха</label>
        <select v-model="quiz.climate">
          <option value="море">Море</option>
          <option value="горы">Горы</option>
          <option value="город">Город</option>
          <option value="экзотика">Экзотика</option>
        </select>
      </div>

      <div class="ai-quiz-field">
        <label>Длительность (дней)</label>
        <input type="number" min="1" max="30" v-model.number="quiz.duration_days">
      </div>

      <div class="ai-quiz-field">
        <label>Количество человек</label>
        <input type="number" min="1" max="10" v-model.number="quiz.people_count">
      </div>

      <div class="ai-quiz-field ai-quiz-field-wide">
        <label>Интересы</label>
        <div class="ai-quiz-tags">
          <button
            v-for="tag in allInterests"
            :key="tag"
            type="button"
            class="ai-quiz-tag"
            :class="{ active: quiz.interests.includes(tag) }"
            @click="toggleInterest(tag)"
          >{{ tag }}</button>
        </div>
      </div>

      <div class="ai-quiz-field ai-quiz-field-wide">
        <label>Свободное описание (необязательно)</label>
        <textarea v-model="quiz.free_text" rows="3" placeholder="Например: хочу уединённый отдых на вилле над океаном"></textarea>
      </div>

      <button class="ai-quiz-submit" :disabled="loading" @click="submitQuiz">
        {{ loading ? 'Подбираем...' : 'Подобрать тур' }}
      </button>

      <p v-if="error" class="ai-quiz-error">{{ error }}</p>
    </div>

    <div v-if="result" class="ai-quiz-results">
      <h2 class="ai-quiz-results-title">Рекомендации</h2>
      <p v-if="result.route_summary" class="ai-quiz-summary">{{ result.route_summary }}</p>
      <p class="ai-quiz-source">Источник: {{ result.source === 'llm' ? 'ИИ-модель' : 'правила подбора' }}</p>

      <div class="ai-quiz-cards">
        <div v-for="rec in result.recommendations" :key="rec.tour.id" class="ai-quiz-card">
          <img :src="rec.tour.image_url" alt="" class="ai-quiz-card-image">
          <div class="ai-quiz-card-body">
            <h3 class="ai-quiz-card-title">{{ rec.tour.name }}</h3>
            <p class="ai-quiz-card-country">{{ rec.tour.country }} · {{ rec.tour.days_count }} ночей</p>
            <p class="ai-quiz-card-price">{{ rec.tour.price }} ₽</p>
            <p class="ai-quiz-card-score">Совпадение: {{ Math.round(rec.score) }}%</p>
            <p class="ai-quiz-card-reason">{{ rec.reason }}</p>
            <button class="ai-quiz-card-button" @click="goToTour(rec.tour.id)">Подробнее</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.ai-quiz-page {
  padding: 60px 125px 120px 125px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 30px;
}

.ai-quiz-title {
  font-size: 64px;
  text-align: center;
}

.ai-quiz-subtitle {
  font-size: 24px;
  text-align: center;
  max-width: 800px;
}

.ai-quiz-form {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  justify-content: center;
  max-width: 1000px;
  width: 100%;
}

.ai-quiz-field {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 280px;
}

.ai-quiz-field-wide {
  width: 100%;
}

.ai-quiz-field label {
  font-size: 20px;
}

.ai-quiz-field select,
.ai-quiz-field input,
.ai-quiz-field textarea {
  border-radius: 15px;
  border: 1px solid #131313;
  padding: 12px 16px;
  font-size: 20px;
  font-family: inherit;
}

.ai-quiz-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.ai-quiz-tag {
  padding: 8px 18px;
  border-radius: 20px;
  border: 1px solid #131313;
  background: white;
  color: #131313;
  font-size: 18px;
  cursor: pointer;
}

.ai-quiz-tag.active {
  background: #131313;
  color: white;
}

.ai-quiz-submit {
  margin-top: 10px;
  padding: 15px 70px;
  border-radius: 25px;
  border: 1px solid white;
  background: #131313;
  color: white;
  font-size: 28px;
  cursor: pointer;
}

.ai-quiz-submit:disabled {
  opacity: 0.6;
  cursor: default;
}

.ai-quiz-error {
  color: #b00020;
  font-size: 20px;
  width: 100%;
  text-align: center;
}

.ai-quiz-results {
  width: 100%;
  max-width: 1200px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  align-items: center;
}

.ai-quiz-results-title {
  font-size: 48px;
}

.ai-quiz-summary {
  font-size: 22px;
  text-align: center;
  max-width: 900px;
}

.ai-quiz-source {
  font-size: 18px;
  opacity: 0.7;
}

.ai-quiz-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 30px;
  width: 100%;
}

.ai-quiz-card {
  border: 1px solid #131313;
  border-radius: 25px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.ai-quiz-card-image {
  width: 100%;
  height: 220px;
  object-fit: cover;
}

.ai-quiz-card-body {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ai-quiz-card-title {
  font-size: 26px;
}

.ai-quiz-card-country {
  font-size: 18px;
  opacity: 0.8;
}

.ai-quiz-card-price {
  font-size: 24px;
  font-weight: bold;
}

.ai-quiz-card-score {
  font-size: 18px;
  color: #131313;
}

.ai-quiz-card-reason {
  font-size: 16px;
  line-height: 1.4;
  opacity: 0.9;
  flex-grow: 1;
}

.ai-quiz-card-button {
  margin-top: 10px;
  padding: 12px 30px;
  border-radius: 25px;
  border: 1px solid #131313;
  background: #131313;
  color: white;
  font-size: 20px;
  cursor: pointer;
}

.ai-quiz-card-button:hover {
  background: white;
  color: #131313;
  transition: .4s all;
}
</style>