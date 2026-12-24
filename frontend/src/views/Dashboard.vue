<template>
  <div class="min-h-screen bg-slate-50 font-sans pb-20 text-slate-900">
    <!-- Верхня панель навігації -->
    <header class="bg-white/90 backdrop-blur-md border-b border-slate-200 sticky top-0 z-40 px-6 py-4 mb-8">
      <div class="max-w-7xl mx-auto flex flex-wrap justify-between items-center gap-4">
        <div class="flex items-center gap-3">
          <div class="w-9 h-9 rounded-xl bg-blue-600 flex items-center justify-center text-white font-black text-sm shadow-md shadow-blue-600/20">
            PM
          </div>
          <div>
            <div class="text-xl font-extrabold tracking-tight leading-none">
              Prozorro<span class="text-blue-600">Monitor</span>
            </div>
            <div class="text-[11px] font-medium text-slate-500 mt-0.5">
              Інтеграція з відкритим REST API Prozorro v2.5
            </div>
          </div>
        </div>

        <div class="flex items-center gap-3">
          <a
            :href="`${apiBaseUrl}/docs`"
            target="_blank"
            class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-100 hover:bg-slate-200 text-slate-700 transition-colors"
          >
            Swagger API
          </a>

          <button
            @click="triggerSync"
            :disabled="isSyncing"
            class="px-4 py-2 rounded-xl text-sm font-bold text-white bg-blue-600 hover:bg-blue-700 disabled:opacity-60 transition-all shadow-sm flex items-center gap-2 cursor-pointer"
          >
            <span v-if="isSyncing" class="inline-block w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
            <span>{{ isSyncing ? 'Синхронізація...' : 'Оновити з API Prozorro' }}</span>
          </button>

          <button
            v-if="isAuthenticated"
            @click="logout"
            class="text-sm font-semibold text-slate-500 hover:text-rose-600 transition-colors cursor-pointer"
          >
            Вийти
          </button>
          <router-link
            v-else
            to="/login"
            class="px-3 py-2 rounded-xl text-sm font-semibold border border-slate-200 hover:bg-slate-100 text-slate-700 transition-colors"
          >
            Увійти
          </router-link>
        </div>
      </div>
    </header>

    <main class="max-w-7xl mx-auto px-6">
      <!-- Повідомлення про статус синхронізації -->
      <div
        v-if="syncMessage"
        class="mb-6 px-4 py-3 rounded-xl text-sm font-medium border flex justify-between items-center"
        :class="syncError ? 'bg-rose-50 border-rose-200 text-rose-700' : 'bg-emerald-50 border-emerald-200 text-emerald-800'"
      >
        <span>{{ syncMessage }}</span>
        <button @click="syncMessage = ''" class="text-xs font-bold opacity-70 hover:opacity-100 cursor-pointer">✕</button>
      </div>

      <!-- Картки статистики інтеграції -->
      <section class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        <div class="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <div class="text-xs font-semibold uppercase tracking-wider text-slate-400">Закупівель у локальній БД</div>
          <div class="text-3xl font-black text-slate-900 mt-1">{{ stats.total_tenders_in_db }}</div>
          <div class="text-xs text-slate-500 mt-1">Оброблено записів за весь час: {{ stats.total_synced_records }}</div>
        </div>

        <div class="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <div class="text-xs font-semibold uppercase tracking-wider text-slate-400">Остання синхронізація</div>
          <div class="text-lg font-bold text-slate-900 mt-2">
            {{ stats.last_sync_at ? formatDate(stats.last_sync_at) : 'Ще не виконувалась' }}
          </div>
          <div class="text-xs text-emerald-600 font-medium mt-1">Фоновий інтервал Celery Beat: 5 хв</div>
        </div>

        <div class="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <div class="text-xs font-semibold uppercase tracking-wider text-slate-400">Курсор пагінації (offset)</div>
          <div class="text-xs font-mono bg-slate-100 text-slate-700 px-2.5 py-1.5 rounded-lg mt-2 break-all">
            {{ stats.current_offset || 'Не ініціалізовано' }}
          </div>
          <div class="text-xs text-slate-500 mt-1">Інкрементальна синхронізація без дублікатів</div>
        </div>
      </section>

      <!-- Перемикач вкладок -->
      <div class="flex gap-2 mb-6 border-b border-slate-200">
        <button
          @click="activeTab = 'tenders'"
          class="px-5 py-3 text-sm font-bold border-b-2 transition-colors cursor-pointer"
          :class="activeTab === 'tenders' ? 'border-blue-600 text-blue-600' : 'border-transparent text-slate-500 hover:text-slate-800'"
        >
          Стрічка публічних закупівель ({{ tenders.length }})
        </button>
        <button
          @click="activeTab = 'tasks'"
          class="px-5 py-3 text-sm font-bold border-b-2 transition-colors cursor-pointer"
          :class="activeTab === 'tasks' ? 'border-blue-600 text-blue-600' : 'border-transparent text-slate-500 hover:text-slate-800'"
        >
          Правила авто-моніторингу ({{ tasks.length }})
        </button>
      </div>

      <!-- ВКЛАДКА 1: СТРІЧКА ТЕНДЕРІВ -->
      <section v-if="activeTab === 'tenders'">
        <!-- Панель фільтрів -->
        <div class="bg-white rounded-2xl border border-slate-200 p-5 mb-6 shadow-xs">
          <div class="grid grid-cols-1 md:grid-cols-5 gap-3">
            <input
              v-model="filters.q"
              @keyup.enter="loadTenders"
              type="text"
              placeholder="Пошук за назвою або замовником..."
              class="md:col-span-2 px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <input
              v-model="filters.cpv_code"
              @keyup.enter="loadTenders"
              type="text"
              placeholder="Код CPV (напр. 3020)"
              class="px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <select
              v-model="filters.status"
              @change="loadTenders"
              class="px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">Усі статуси</option>
              <option value="active.tendering">Подання пропозицій (active.tendering)</option>
              <option value="active.enquiries">Період уточнень (active.enquiries)</option>
              <option value="active.auction">Аукціон (active.auction)</option>
              <option value="active.qualification">Кваліфікація (active.qualification)</option>
              <option value="active.awarded">Пропозиції розглянуто (active.awarded)</option>
              <option value="complete">Завершено (complete)</option>
            </select>
            <div class="flex gap-2">
              <button
                @click="loadTenders"
                class="flex-1 px-4 py-2.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-white text-sm font-bold transition-colors cursor-pointer"
              >
                Знайти
              </button>
              <button
                @click="resetFilters"
                class="px-3 py-2.5 rounded-xl border border-slate-200 hover:bg-slate-100 text-slate-600 text-sm font-semibold cursor-pointer"
              >
                Скинути
              </button>
            </div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-4 gap-3 mt-3">
            <input
              v-model.number="filters.min_budget"
              type="number"
              min="0"
              placeholder="Мін. бюджет (грн)"
              class="px-3.5 py-2 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <input
              v-model.number="filters.max_budget"
              type="number"
              min="0"
              placeholder="Макс. бюджет (грн)"
              class="px-3.5 py-2 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        <!-- Список карток закупівель -->
        <div v-if="isLoadingTenders" class="text-center py-16 text-slate-500 font-medium">
          Завантаження закупівель із бази даних...
        </div>

        <div v-else-if="tenders.length === 0" class="bg-white rounded-2xl border border-slate-200 p-12 text-center">
          <div class="text-lg font-bold text-slate-700">Закупівель за заданими критеріями не знайдено</div>
          <p class="text-sm text-slate-500 mt-1">Спробуйте змінити фільтри або натисніть «Оновити з API Prozorro».</p>
        </div>

        <div v-else class="grid grid-cols-1 gap-4">
          <article
            v-for="tender in tenders"
            :key="tender.tender_id"
            class="bg-white rounded-2xl border border-slate-200 p-5 hover:border-blue-300 hover:shadow-md transition-all"
          >
            <div class="flex flex-col md:flex-row justify-between gap-4">
              <div class="flex-1">
                <div class="flex flex-wrap items-center gap-2 mb-2">
                  <span class="px-2.5 py-0.5 rounded-full text-xs font-bold" :class="statusBadgeClass(tender.status)">
                    {{ formatStatus(tender.status) }}
                  </span>
                  <span class="text-xs font-mono text-slate-500 bg-slate-100 px-2 py-0.5 rounded-md">
                    {{ tender.tender_ua_id || tender.tender_id }}
                  </span>
                  <span v-if="tender.cpv_code" class="text-xs font-mono text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded-md">
                    ДК 021:2015: {{ tender.cpv_code }}
                  </span>
                </div>

                <h3 class="text-base font-bold text-slate-900 leading-snug">
                  {{ tender.title }}
                </h3>

                <div class="text-sm text-slate-600 mt-2">
                  <span class="font-semibold text-slate-700">Замовник:</span>
                  {{ tender.procuring_entity || 'Не вказано' }}
                </div>

                <div class="text-xs text-slate-400 mt-2">
                  Оновлено в API: {{ formatDate(tender.date_modified) }}
                </div>
              </div>

              <div class="md:text-right flex flex-col justify-between items-start md:items-end shrink-0">
                <div>
                  <div class="text-xs text-slate-400 font-medium">Очікувана вартість</div>
                  <div class="text-xl font-black text-blue-700 mt-0.5">
                    {{ formatAmount(tender.amount, tender.currency) }}
                  </div>
                </div>

                <a
                  :href="tender.tender_url"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="mt-4 inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-blue-50 hover:bg-blue-600 text-blue-700 hover:text-white text-xs font-bold transition-colors"
                >
                  Відкрити на Prozorro ↗
                </a>
              </div>
            </div>
          </article>
        </div>
      </section>

      <!-- ВКЛАДКА 2: ПРАВИЛА МОНІТОРИНГУ -->
      <section v-else>
        <div v-if="!isAuthenticated" class="bg-white rounded-2xl border border-slate-200 p-10 text-center">
          <h3 class="text-lg font-bold text-slate-800">Авторизуйтесь для створення правил моніторингу</h3>
          <p class="text-sm text-slate-500 mt-1 mb-5">
            Авторизовані користувачі можуть зберігати власні фільтри та отримувати сповіщення у Telegram.
          </p>
          <router-link
            to="/login"
            class="inline-block px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-sm font-bold"
          >
            Увійти або зареєструватися
          </router-link>
        </div>

        <div v-else class="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <!-- Форма створення правила -->
          <div class="bg-white rounded-2xl border border-slate-200 p-6 h-fit">
            <h3 class="text-base font-extrabold text-slate-900 mb-4">Нове правило моніторингу</h3>
            <form @submit.prevent="createTask" class="space-y-3">
              <div>
                <label class="block text-xs font-bold text-slate-600 mb-1">Назва правила *</label>
                <input
                  v-model="newTask.title"
                  required
                  type="text"
                  placeholder="Напр.: Закупівля ноутбуків"
                  class="w-full px-3.5 py-2 rounded-xl border border-slate-200 text-sm"
                />
              </div>
              <div>
                <label class="block text-xs font-bold text-slate-600 mb-1">Ключові слова (через кому)</label>
                <input
                  v-model="newTask.keywords"
                  type="text"
                  placeholder="ноутбук, сервер, комп'ютер"
                  class="w-full px-3.5 py-2 rounded-xl border border-slate-200 text-sm"
                />
              </div>
              <div>
                <label class="block text-xs font-bold text-slate-600 mb-1">Префікс коду CPV</label>
                <input
                  v-model="newTask.cpv_code"
                  type="text"
                  placeholder="30200000-1"
                  class="w-full px-3.5 py-2 rounded-xl border border-slate-200 text-sm"
                />
              </div>
              <div class="grid grid-cols-2 gap-2">
                <div>
                  <label class="block text-xs font-bold text-slate-600 mb-1">Мін. бюджет</label>
                  <input
                    v-model.number="newTask.min_budget"
                    type="number"
                    min="0"
                    class="w-full px-3 py-2 rounded-xl border border-slate-200 text-sm"
                  />
                </div>
                <div>
                  <label class="block text-xs font-bold text-slate-600 mb-1">Макс. бюджет</label>
                  <input
                    v-model.number="newTask.max_budget"
                    type="number"
                    min="0"
                    class="w-full px-3 py-2 rounded-xl border border-slate-200 text-sm"
                  />
                </div>
              </div>
              <button
                type="submit"
                class="w-full py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-sm font-bold transition-colors cursor-pointer"
              >
                Зберегти правило
              </button>
            </form>
          </div>

          <!-- Список активних правил -->
          <div class="lg:col-span-2 space-y-3">
            <div v-if="tasks.length === 0" class="bg-white rounded-2xl border border-slate-200 p-8 text-center text-slate-500 text-sm">
              У вас ще немає активних правил моніторингу.
            </div>
            <div
              v-for="task in tasks"
              :key="task.id"
              class="bg-white rounded-2xl border border-slate-200 p-5 flex justify-between items-start gap-4"
            >
              <div>
                <div class="font-bold text-slate-900">{{ task.title }}</div>
                <div class="text-xs text-slate-500 mt-1 space-y-0.5">
                  <div v-if="task.keywords">Ключові слова: <span class="font-semibold text-slate-700">{{ task.keywords }}</span></div>
                  <div v-if="task.cpv_code">Код CPV: <span class="font-mono text-slate-700">{{ task.cpv_code }}</span></div>
                  <div v-if="task.min_budget || task.max_budget">
                    Бюджет: {{ task.min_budget || 0 }} – {{ task.max_budget || '∞' }} грн
                  </div>
                </div>
              </div>
              <button
                @click="deleteTask(task.id)"
                class="px-3 py-1.5 rounded-lg text-xs font-bold text-rose-600 bg-rose-50 hover:bg-rose-100 cursor-pointer"
              >
                Видалити
              </button>
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { http } from '../api/http'

const router = useRouter()
const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const activeTab = ref('tenders')
const isAuthenticated = ref(Boolean(localStorage.getItem('token')))
const isLoadingTenders = ref(false)
const isSyncing = ref(false)
const syncMessage = ref('')
const syncError = ref(false)

const tenders = ref([])
const tasks = ref([])
const stats = reactive({
  total_tenders_in_db: 0,
  last_sync_at: null,
  current_offset: null,
  total_synced_records: 0,
})

const filters = reactive({
  q: '',
  cpv_code: '',
  status: '',
  min_budget: null,
  max_budget: null,
})

const newTask = reactive({
  title: '',
  keywords: '',
  cpv_code: '',
  status_filter: '',
  min_budget: null,
  max_budget: null,
})

const loadStats = async () => {
  try {
    const { data } = await http.get('/tenders/stats')
    Object.assign(stats, data)
  } catch (e) {
    console.error('Помилка завантаження статистики:', e)
  }
}

const loadTenders = async () => {
  isLoadingTenders.value = true
  try {
    const params = { limit: 50 }
    if (filters.q) params.q = filters.q
    if (filters.cpv_code) params.cpv_code = filters.cpv_code
    if (filters.status) params.status = filters.status
    if (filters.min_budget !== null && filters.min_budget !== '') params.min_budget = filters.min_budget
    if (filters.max_budget !== null && filters.max_budget !== '') params.max_budget = filters.max_budget

    const { data } = await http.get('/tenders/', { params })
    tenders.value = data
  } catch (e) {
    console.error('Помилка завантаження тендерів:', e)
  } finally {
    isLoadingTenders.value = false
  }
}

const loadTasks = async () => {
  if (!isAuthenticated.value) return
  try {
    const { data } = await http.get('/tasks/')
    tasks.value = data
  } catch (e) {
    console.error('Помилка завантаження правил:', e)
  }
}

const triggerSync = async () => {
  isSyncing.value = true
  syncMessage.value = ''
  syncError.value = false
  try {
    const { data } = await http.post('/tenders/sync', null, { params: { limit: 30 } })
    syncMessage.value = `Синхронізацію завершено: отримано ${data.fetched} тендерів, збережено/оновлено ${data.saved_or_updated}.`
    await Promise.all([loadTenders(), loadStats()])
  } catch (e) {
    syncError.value = true
    syncMessage.value = 'Помилка під час синхронізації з відкритим API Prozorro.'
  } finally {
    isSyncing.value = false
  }
}

const createTask = async () => {
  try {
    const payload = {
      title: newTask.title,
      keywords: newTask.keywords || null,
      cpv_code: newTask.cpv_code || null,
      status_filter: newTask.status_filter || null,
      min_budget: newTask.min_budget || null,
      max_budget: newTask.max_budget || null,
    }
    await http.post('/tasks/', payload)
    newTask.title = ''
    newTask.keywords = ''
    newTask.cpv_code = ''
    newTask.min_budget = null
    newTask.max_budget = null
    await loadTasks()
  } catch (e) {
    alert(e.response?.data?.detail || 'Не вдалося створити правило моніторингу.')
  }
}

const deleteTask = async (id) => {
  try {
    await http.delete(`/tasks/${id}`)
    await loadTasks()
  } catch (e) {
    console.error('Помилка видалення правила:', e)
  }
}

const resetFilters = () => {
  filters.q = ''
  filters.cpv_code = ''
  filters.status = ''
  filters.min_budget = null
  filters.max_budget = null
  loadTenders()
}

const logout = () => {
  localStorage.removeItem('token')
  isAuthenticated.value = false
  tasks.value = []
  router.push('/login')
}

const formatAmount = (amount, currency) => {
  if (amount === null || amount === undefined) return 'Не вказано'
  return `${Number(amount).toLocaleString('uk-UA', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${currency || 'UAH'}`
}

const formatDate = (iso) => {
  if (!iso) return '—'
  return new Date(iso).toLocaleString('uk-UA')
}

const formatStatus = (status) => {
  const map = {
    'active.tendering': 'Подання пропозицій',
    'active.enquiries': 'Період уточнень',
    'active.auction': 'Аукціон',
    'active.qualification': 'Кваліфікація',
    'active.awarded': 'Пропозиції розглянуто',
    complete: 'Завершено',
    cancelled: 'Скасовано',
    unsuccessful: 'Не відбувся',
  }
  return map[status] || status || 'Невідомо'
}

const statusBadgeClass = (status) => {
  if (status?.startsWith('active.')) return 'bg-emerald-100 text-emerald-800'
  if (status === 'complete') return 'bg-blue-100 text-blue-800'
  if (status === 'cancelled' || status === 'unsuccessful') return 'bg-rose-100 text-rose-700'
  return 'bg-slate-100 text-slate-700'
}

onMounted(() => {
  loadStats()
  loadTenders()
  loadTasks()
})
</script>