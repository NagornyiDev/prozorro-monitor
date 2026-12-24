<template>
  <div class="min-h-screen flex flex-col justify-between bg-slate-50 font-sans text-slate-900 p-6 selection:bg-blue-600 selection:text-white">
    <!-- Верхня панель із кнопкою повернення -->
    <div class="max-w-7xl w-full mx-auto flex justify-between items-center py-2">
      <button 
        @click="router.push('/')" 
        class="inline-flex items-center gap-2 text-sm font-semibold text-slate-600 hover:text-blue-600 transition-colors"
      >
        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"/>
        </svg>
        На головну
      </button>

      <div class="flex items-center gap-2 cursor-pointer" @click="router.push('/')">
        <div class="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white font-black text-sm shadow-sm">
          FT
        </div>
        <span class="text-lg font-extrabold tracking-tight">
          Flat<span class="text-blue-600">Tracker</span>
        </span>
      </div>
    </div>

    <!-- Центральна картка авторизації -->
    <div class="my-auto mx-auto w-full max-w-md">
      <div class="bg-white p-8 sm:p-10 rounded-3xl shadow-xl border border-slate-200/80">
        <!-- Заголовок -->
        <div class="text-center mb-8">
          <h1 class="text-2xl sm:text-3xl font-extrabold text-slate-900 mb-2">
            {{ isRegister ? 'Створення акаунту' : 'З поверненням!' }}
          </h1>
          <p class="text-sm text-slate-500">
            {{ isRegister ? 'Зареєструйтесь, щоб налаштувати моніторинг квартир' : 'Увійдіть у свій кабінет Flat Tracker' }}
          </p>
        </div>

        <!-- Перемикач Вхід / Реєстрація -->
        <div class="grid grid-cols-2 bg-slate-100 p-1 rounded-xl mb-6">
          <button
            type="button"
            @click="switchMode(false)"
            :class="[
              'py-2.5 text-sm font-bold rounded-lg transition-all',
              !isRegister ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-500 hover:text-slate-800'
            ]"
          >
            Вхід
          </button>
          <button
            type="button"
            @click="switchMode(true)"
            :class="[
              'py-2.5 text-sm font-bold rounded-lg transition-all',
              isRegister ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-500 hover:text-slate-800'
            ]"
          >
            Реєстрація
          </button>
        </div>

        <!-- Повідомлення про помилку або успіх -->
        <div 
          v-if="error" 
          class="mb-6 p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm font-medium flex items-center gap-2.5"
        >
          <svg class="w-5 h-5 text-rose-500 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
          <span>{{ error }}</span>
        </div>

        <div 
          v-if="successMsg" 
          class="mb-6 p-3.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 text-sm font-medium flex items-center gap-2.5"
        >
          <svg class="w-5 h-5 text-emerald-500 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/>
          </svg>
          <span>{{ successMsg }}</span>
        </div>

        <!-- Форма -->
        <form @submit.prevent="handleSubmit" class="space-y-5">
          <div>
            <label class="block text-sm font-bold text-slate-700 mb-1.5">Електронна пошта</label>
            <input 
              v-model.trim="email" 
              type="email" 
              required
              autocomplete="email"
              class="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white transition-all text-sm"
              placeholder="name@example.com"
            >
          </div>
          
          <div>
            <label class="block text-sm font-bold text-slate-700 mb-1.5">Пароль</label>
            <div class="relative">
              <input 
                v-model="password" 
                :type="showPassword ? 'text' : 'password'" 
                required
                minlength="6"
                autocomplete="current-password"
                class="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white transition-all text-sm pr-11"
                placeholder="Мінімум 6 символів"
              >
              <button 
                type="button"
                @click="showPassword = !showPassword"
                class="absolute inset-y-0 right-0 px-3.5 flex items-center text-slate-400 hover:text-slate-600"
                tabindex="-1"
              >
                <svg v-if="!showPassword" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                </svg>
                <svg v-else class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21" />
                </svg>
              </button>
            </div>

            <!-- ДОБАВЛЕННЫЙ КОД ДЛЯ СБРОСА ПАРОЛЯ -->
            <div v-if="!isRegister" class="mt-2 text-right">
              <router-link to="/forgot-password" class="text-sm text-blue-600 hover:text-blue-800 transition-colors font-medium">
                Забули пароль?
              </router-link>
            </div>
            <!-- ================================== -->

          </div>

          <!-- Поле підтвердження пароля (тільки для реєстрації) -->
          <div v-if="isRegister">
            <label class="block text-sm font-bold text-slate-700 mb-1.5">Підтвердіть пароль</label>
            <input 
              v-model="confirmPassword" 
              :type="showPassword ? 'text' : 'password'" 
              required
              minlength="6"
              class="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white transition-all text-sm"
              placeholder="Повторіть пароль"
            >
          </div>
          
          <button 
            type="submit" 
            :disabled="isLoading"
            class="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white py-3.5 px-6 rounded-xl transition-all duration-200 font-bold shadow-lg shadow-blue-600/25 flex items-center justify-center gap-2 mt-2"
          >
            <svg v-if="isLoading" class="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <span>{{ isLoading ? 'Зачекайте...' : (isRegister ? 'Зареєструватися' : 'Увійти в кабінет') }}</span>
          </button>
        </form>

        <!-- Підказка знизу -->
        <div class="mt-6 pt-6 border-t border-slate-100 text-center text-xs text-slate-500">
          <span v-if="!isRegister">
            Ще немає акаунту? 
            <button @click="switchMode(true)" class="text-blue-600 font-bold hover:underline ml-1">Створити безкоштовно</button>
          </span>
          <span v-else>
            Вже зареєстровані? 
            <button @click="switchMode(false)" class="text-blue-600 font-bold hover:underline ml-1">Увійти в існуючий</button>
          </span>
        </div>
      </div>
    </div>

    <!-- Міні-футер -->
    <div class="text-center text-xs text-slate-400 py-2">
      Flat Tracker © 2026 • Безпечна авторизація JWT
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { http } from '../api/http'

const router = useRouter()
const route = useRoute()

const isRegister = ref(false)
const email = ref('')
const password = ref('')
const confirmPassword = ref('')
const showPassword = ref(false)
const isLoading = ref(false)
const error = ref('')
const successMsg = ref('')

// Перевіряємо URL-параметр ?mode=register при завантаженні
onMounted(() => {
  if (route.query.mode === 'register') {
    isRegister.value = true
  }
})

watch(() => route.query.mode, (newMode) => {
  isRegister.value = newMode === 'register'
})

const switchMode = (registerMode) => {
  isRegister.value = registerMode
  error.value = ''
  successMsg.value = ''
  router.replace({ query: registerMode ? { mode: 'register' } : {} })
}

// Функція для виконання входу (отримання токена)
const performLogin = async () => {
  const formData = new URLSearchParams()
  formData.append('username', email.value)
  formData.append('password', password.value)

  const response = await http.post('/users/login', formData)
  localStorage.setItem('token', response.data.access_token)
  router.push('/dashboard')
}

const handleSubmit = async () => {
  error.value = ''
  successMsg.value = ''

  if (isRegister.value) {
    if (password.value.length < 6) {
      error.value = 'Пароль має містити щонайменше 6 символів'
      return
    }
    if (password.value !== confirmPassword.value) {
      error.value = 'Паролі не співпадають'
      return
    }
  }

  isLoading.value = true

  try {
    if (isRegister.value) {
      // 1. Реєструємо нового користувача на бекенді
      await http.post('/users/register', {
        email: email.value,
        password: password.value
      })
      
      // 2. Одразу виконуємо автоматичний вхід після успішної реєстрації
      await performLogin()
    } else {
      // Звичайний вхід
      await performLogin()
    }
  } catch (err) {
    const backendDetail = err.response?.data?.detail
    if (isRegister.value) {
      if (typeof backendDetail === 'string' && backendDetail.toLowerCase().includes('already')) {
        error.value = 'Користувач із таким Email вже зареєстрований'
      } else if (typeof backendDetail === 'string') {
        error.value = backendDetail
      } else {
        error.value = 'Помилка реєстрації. Перевірте правильність даних.'
      }
    } else {
      error.value = 'Невірний Email або пароль'
    }
  } finally {
    isLoading.value = false
  }
}
</script>