<template>
  <div class="min-h-screen bg-slate-50/50 font-sans text-slate-900 pb-24 selection:bg-blue-600 selection:text-white">
    <!-- Верхня панель навігації -->
    <header class="sticky top-0 z-40 backdrop-blur-md bg-white/80 border-b border-slate-200/80">
      <nav class="max-w-7xl mx-auto px-6 py-4 flex justify-between items-center w-full">
        <div class="flex items-center gap-2.5 cursor-pointer" @click="scrollToTop">
          <div class="w-10 h-10 rounded-xl bg-blue-600 flex items-center justify-center text-white font-black text-xl shadow-md shadow-blue-600/20">
            FT
          </div>
          <span class="text-2xl font-extrabold tracking-tight text-slate-900">
            Flat<span class="text-blue-600">Tracker</span>
          </span>
        </div>

        <div class="hidden md:flex items-center gap-8 text-sm font-semibold text-slate-600">
          <a href="#live-feed" class="hover:text-blue-600 transition-colors">Живий радар</a>
          <a href="#calculator" class="hover:text-blue-600 transition-colors">Калькулятор економії</a>
          <a href="#pricing" class="hover:text-blue-600 transition-colors">Тарифи</a>
          <a href="#reviews" class="hover:text-blue-600 transition-colors">Відгуки</a>
          <a href="#faq" class="hover:text-blue-600 transition-colors">Питання</a>
        </div>

        <div class="flex items-center gap-3">
          <button @click="router.push('/login')" class="text-slate-600 hover:text-slate-900 font-semibold px-4 py-2 transition-colors text-sm sm:text-base">
            Увійти
          </button>
          <button @click="router.push('/login?mode=register')" class="bg-blue-600 hover:bg-blue-700 text-white font-bold py-2.5 px-5 sm:px-6 rounded-xl transition-all shadow-md shadow-blue-600/20 text-sm sm:text-base">
            Реєстрація
          </button>
        </div>
      </nav>
    </header>

    <!-- Головний екран (Hero) -->
    <main class="px-6 max-w-6xl mx-auto">
      <div class="text-center pt-14 md:pt-24 pb-16">
        <div class="inline-flex items-center gap-2 bg-blue-50 border border-blue-200 text-blue-700 font-bold text-sm px-4 py-1.5 rounded-full mb-6 shadow-sm">
          <span class="relative flex h-2.5 w-2.5">
            <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
            <span class="relative inline-flex rounded-full h-2.5 w-2.5 bg-blue-600"></span>
          </span>
          Снайперський радар оренди нерухомості в Україні
        </div>

        <h1 class="text-4xl sm:text-6xl md:text-7xl font-extrabold tracking-tight mb-6 leading-tight">
          Твій персональний радар для оренди <br class="hidden md:block" />
          <span class="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-indigo-600">квартир без посередників</span>
        </h1>

        <p class="text-lg md:text-xl text-slate-600 mb-10 max-w-2xl mx-auto leading-relaxed">
          Жодних посилань та ручного моніторингу. Просто вкажи місто, бюджет і кількість кімнат — система сама просканує <b>найбільшу базу нерухомості (DOM.RIA)</b>, відсіє рієлторів і миттєво надішле кращі варіанти для довгострокової оренди в Telegram.
        </p>
        
        <div class="flex flex-col sm:flex-row items-center justify-center gap-4 mb-14">
          <button @click="router.push('/login?mode=register')" class="w-full sm:w-auto bg-blue-600 hover:bg-blue-700 text-white font-bold py-4 px-8 rounded-xl transition-all shadow-lg shadow-blue-600/30 text-lg flex items-center justify-center gap-2">
            <span>Спробувати безкоштовно</span>
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7l5 5m0 0l-5 5m5-5H6"/></svg>
          </button>
          <a href="#pricing" class="w-full sm:w-auto bg-white border border-slate-200 hover:border-slate-300 text-slate-700 font-bold py-4 px-8 rounded-xl transition-all text-lg shadow-sm flex items-center justify-center">
            Порівняти тарифи
          </a>
        </div>

        <!-- Статистика довіри -->
        <div class="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-4xl mx-auto pt-8 border-t border-slate-200/80 text-center">
          <div>
            <div class="text-2xl md:text-3xl font-black text-slate-900">Вся Україна</div>
            <div class="text-xs md:text-sm text-slate-500 font-medium mt-1">охоплення бази DOM.RIA</div>
          </div>
          <div>
            <div class="text-2xl md:text-3xl font-black text-blue-600">&lt; 1 хв</div>
            <div class="text-xs md:text-sm text-slate-500 font-medium mt-1">швидкість сповіщення в Telegram</div>
          </div>
          <div>
            <div class="text-2xl md:text-3xl font-black text-emerald-600">0% комісії</div>
            <div class="text-xs md:text-sm text-slate-500 font-medium mt-1">завдяки AI-фільтру власників</div>
          </div>
          <div>
            <div class="text-2xl md:text-3xl font-black text-slate-900">24/7</div>
            <div class="text-xs md:text-sm text-slate-500 font-medium mt-1">автоматичний моніторинг</div>
          </div>
        </div>
      </div>

      <!-- Жива стрічка: Щойно знайдено (Live Feed) -->
      <section id="live-feed" class="py-12 mb-16">
        <div class="flex flex-col md:flex-row md:items-center justify-between mb-8 gap-4">
          <div>
            <div class="inline-flex items-center gap-2 text-emerald-600 font-bold text-sm mb-2">
              <span class="h-2 w-2 rounded-full bg-emerald-500 animate-ping"></span>
              LIVE-РАДАР У РЕАЛЬНОМУ ЧАСІ
            </div>
            <h2 class="text-2xl md:text-3xl font-extrabold">Щойно перехоплені квартири</h2>
          </div>
          <p class="text-sm text-slate-500 max-w-md">
            Приклад того, як Flat Tracker знаходить варіанти та перевіряє їх на відсутність рієлторської комісії.
          </p>
        </div>

        <div class="grid md:grid-cols-3 gap-6">
          <div v-for="(item, index) in liveFeed" :key="index" class="bg-white rounded-2xl p-6 border border-slate-200/90 shadow-sm hover:shadow-md transition-all flex flex-col justify-between">
            <div>
              <div class="flex items-center justify-between gap-2 mb-4">
                <span class="text-xs font-bold bg-slate-100 text-slate-700 px-3 py-1 rounded-lg">
                  🌐 {{ item.source }}
                </span>
                <span class="text-xs font-semibold text-slate-400">
                  {{ item.timeAgo }}
                </span>
              </div>
              <h3 class="font-bold text-lg text-slate-900 mb-1">{{ item.title }}</h3>
              <p class="text-slate-500 text-sm mb-4">{{ item.district }}</p>
            </div>

            <div>
              <div class="flex items-baseline justify-between pt-4 border-t border-slate-100 mb-3">
                <span class="text-2xl font-extrabold text-slate-900">{{ item.price }}</span>
                <span class="text-xs font-bold px-2.5 py-1 rounded-md bg-emerald-50 text-emerald-700 border border-emerald-200">
                  🟢 {{ item.trust }}
                </span>
              </div>
              <div class="text-xs text-slate-400 flex items-center justify-between">
                <span>Статус доставки:</span>
                <span class="text-blue-600 font-semibold">✓ Надіслано в Telegram</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Інтерактивний калькулятор економії -->
      <section id="calculator" class="py-12 mb-16">
        <!-- Код калькулятора залишається без змін... -->
        <div class="bg-gradient-to-br from-slate-900 via-slate-800 to-blue-950 rounded-3xl p-8 md:p-12 text-white shadow-xl">
          <div class="grid md:grid-cols-2 gap-10 items-center">
            <div>
              <div class="inline-block bg-blue-500/20 border border-blue-400/30 text-blue-300 font-bold text-xs px-3 py-1 rounded-full mb-4">
                МАТЕМАТИКА ВИГОДИ
              </div>
              <h2 class="text-3xl md:text-4xl font-extrabold mb-4 leading-tight">
                Порахуй, скільки ти зекономиш на рієлторах
              </h2>
              <p class="text-slate-300 text-base leading-relaxed mb-6">
                У великих містах стандартна комісія посередника становить <b>50% від місячної вартості</b> оренди. Flat Tracker дозволяє зателефонувати власнику в першу хвилину після публікації та зняти житло без переплат.
              </p>

              <div class="bg-white/10 backdrop-blur-sm rounded-2xl p-6 border border-white/10">
                <div class="flex justify-between items-center mb-3">
                  <span class="text-sm font-medium text-slate-300">Твій бюджет на оренду:</span>
                  <span class="text-2xl font-black text-white">{{ rentBudget.toLocaleString('uk-UA') }} ₴ / міс</span>
                </div>
                <input 
                  type="range" 
                  v-model.number="rentBudget" 
                  min="7000" 
                  max="45000" 
                  step="500"
                  class="w-full h-2.5 bg-slate-700 rounded-lg appearance-none cursor-pointer accent-blue-500"
                />
                <div class="flex justify-between text-xs text-slate-400 mt-2">
                  <span>7 000 ₴</span>
                  <span>25 000 ₴</span>
                  <span>45 000 ₴</span>
                </div>
              </div>
            </div>

            <div class="bg-white text-slate-900 rounded-2xl p-8 shadow-lg flex flex-col justify-between">
              <div>
                <div class="text-sm font-bold text-slate-400 uppercase tracking-wider mb-1">Звичайна комісія рієлтора (50%):</div>
                <div class="text-3xl font-extrabold text-rose-600 line-through mb-6">
                  {{ realtorFee.toLocaleString('uk-UA') }} ₴
                </div>

                <div class="text-sm font-bold text-slate-400 uppercase tracking-wider mb-1">Вартість підписки Flat Tracker PRO:</div>
                <div class="text-2xl font-bold text-slate-800 mb-6">
                  149 ₴ <span class="text-sm font-normal text-slate-500">/ місяць</span>
                </div>
              </div>

              <div class="pt-6 border-t border-slate-200">
                <div class="text-sm font-bold text-emerald-700 uppercase tracking-wider mb-1">Твоя чиста економія:</div>
                <div class="text-4xl md:text-5xl font-black text-emerald-600 mb-6">
                  + {{ netSavings.toLocaleString('uk-UA') }} ₴
                </div>
                <button @click="router.push('/login?mode=register')" class="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-4 rounded-xl transition-all shadow-md shadow-blue-600/20 text-base">
                  Забрати квартиру без комісії
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Секція тарифів -->
      <section id="pricing" class="max-w-4xl mx-auto text-left py-12 mb-16">
        <div class="text-center mb-12">
          <h2 class="text-3xl md:text-4xl font-extrabold mb-3">Обери свій тариф</h2>
          <p class="text-slate-500">Почни безкоштовно або увімкни максимальну швидкість перевірки</p>
        </div>
        
        <div class="grid md:grid-cols-2 gap-8">
          <!-- Тариф Free -->
          <div class="bg-white rounded-3xl border border-slate-200 p-8 shadow-sm hover:shadow-md transition-shadow flex flex-col">
            <h3 class="text-2xl font-bold mb-2">Базовий (Free)</h3>
            <p class="text-slate-500 mb-6">Для ознайомлення з роботою радара</p>
            <div class="text-4xl font-extrabold mb-8">0 ₴<span class="text-lg text-slate-400 font-medium">/міс</span></div>
            
            <ul class="space-y-4 mb-8 flex-1">
              <li class="flex items-center gap-3 text-slate-600">
                <svg class="w-5 h-5 text-blue-500 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg>
                <span><b>Повний доступ до бази DOM.RIA</b></span>
              </li>
              <li class="flex items-center gap-3 text-slate-600">
                <svg class="w-5 h-5 text-blue-500 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg>
                <span>1 активне завдання за твоїми фільтрами</span>
              </li>
              <li class="flex items-center gap-3 text-slate-600">
                <svg class="w-5 h-5 text-blue-500 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg>
                <span>Перевірка раз на годину + сповіщення в Telegram</span>
              </li>
            </ul>
            
            <button @click="router.push('/login?mode=register')" class="w-full bg-slate-100 hover:bg-slate-200 text-slate-800 font-bold py-3.5 rounded-xl transition-colors">
              Почати безкоштовно
            </button>
          </div>

          <!-- Тариф PRO -->
          <div class="bg-white rounded-3xl border-2 border-blue-600 p-8 shadow-xl relative flex flex-col">
            <div class="absolute top-0 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-blue-600 text-white font-bold px-4 py-1 rounded-full text-xs tracking-wider uppercase shadow-sm">
              🚀 Турбо-швидкість
            </div>
            <h3 class="text-2xl font-bold mb-2">PRO</h3>
            <p class="text-slate-500 mb-6">Для швидкого перехоплення кращих квартир</p>
            <div class="text-4xl font-extrabold mb-8">149 ₴<span class="text-lg text-slate-400 font-medium">/міс</span></div>
            
            <ul class="space-y-4 mb-8 flex-1">
              <li class="flex items-center gap-3 text-slate-800 font-semibold">
                <svg class="w-5 h-5 text-blue-600 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg>
                <span><b>До 10 активних завдань</b> (моніторинг кількох міст)</span>
              </li>
              <li class="flex items-center gap-3 text-slate-600">
                <svg class="w-5 h-5 text-blue-600 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg>
                <span>Розумний фільтр рієлторів із розрахунком Trust Score (%)</span>
              </li>
              <li class="flex items-center gap-3 text-slate-600">
                <svg class="w-5 h-5 text-blue-600 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg>
                <span><b>Миттєва перевірка кожні 5 хвилин</b> (пріоритетна черга)</span>
              </li>
            </ul>
            
            <button @click="router.push('/login?mode=register')" class="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-3.5 rounded-xl transition-all shadow-lg shadow-blue-600/30">
              Підключити PRO
            </button>
          </div>
        </div>
      </section>

      <!-- Відгуки користувачів -->
      <section id="reviews" class="py-12 mb-16">
        <div class="text-center mb-12">
          <h2 class="text-3xl md:text-4xl font-extrabold mb-3">Що кажуть користувачі</h2>
          <p class="text-slate-500">Реальні історії людей, які знайшли житло через Flat Tracker</p>
        </div>

        <div class="grid md:grid-cols-3 gap-6">
          <div v-for="(review, idx) in reviews" :key="idx" class="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-between">
            <div>
              <div class="flex items-center gap-1 text-amber-400 mb-4 text-lg">
                ★★★★★
              </div>
              <p class="text-slate-600 text-sm leading-relaxed mb-6 italic">
                «{{ review.text }}»
              </p>
            </div>
            <div class="flex items-center justify-between pt-4 border-t border-slate-100">
              <div>
                <div class="font-bold text-slate-900 text-sm">{{ review.author }}</div>
                <div class="text-xs text-slate-400">{{ review.location }}</div>
              </div>
              <span class="text-xs font-bold bg-blue-50 text-blue-700 px-2.5 py-1 rounded-md">
                💎 PRO
              </span>
            </div>
          </div>
        </div>
      </section>

      <!-- Часті запитання (FAQ) -->
      <section id="faq" class="max-w-3xl mx-auto py-12">
        <div class="text-center mb-10">
          <h2 class="text-3xl md:text-4xl font-extrabold mb-3">Часті запитання</h2>
          <p class="text-slate-500">Все, що потрібно знати перед запуском моніторингу</p>
        </div>

        <div class="space-y-4">
          <div 
            v-for="(item, i) in faqs" 
            :key="i" 
            class="bg-white border border-slate-200 rounded-2xl overflow-hidden transition-all"
          >
            <button 
              @click="toggleFaq(i)" 
              class="w-full px-6 py-5 text-left flex justify-between items-center font-bold text-slate-900 hover:bg-slate-50 transition-colors"
            >
              <span>{{ item.q }}</span>
              <span class="text-blue-600 text-xl font-black ml-4">
                {{ openFaqIndex === i ? '−' : '+' }}
              </span>
            </button>
            <div v-show="openFaqIndex === i" class="px-6 pb-5 text-slate-600 text-sm leading-relaxed border-t border-slate-100 pt-4">
              {{ item.a }}
            </div>
          </div>
        </div>
      </section>
    </main>

    <!-- Футер -->
    <footer class="max-w-7xl mx-auto px-6 pt-16 mt-12 border-t border-slate-200 text-sm text-slate-500 flex flex-col sm:flex-row justify-between items-center gap-4">
      <div class="flex items-center gap-2">
        <div class="w-7 h-7 rounded-lg bg-blue-600 flex items-center justify-center text-white font-bold text-xs">FT</div>
        <span class="font-bold text-slate-800">Flat Tracker</span>
        <span>© 2026. Всі права захищено.</span>
      </div>
      <div class="flex gap-6">
        <a href="https://t.me/flat_radar_app_bot" target="_blank" class="hover:text-blue-600 transition-colors">Telegram-бот</a>
        <a href="#pricing" class="hover:text-blue-600 transition-colors">Тарифи</a>
        <a href="#faq" class="hover:text-blue-600 transition-colors">Допомога</a>
        <router-link to="/terms" class="hover:text-blue-600 transition-colors">Оферта</router-link>
        <router-link to="/privacy" class="hover:text-blue-600 transition-colors">Конфіденційність</router-link>
      </div>
    </footer>

    <!-- Плаваюча кнопка підтримки в Telegram -->
    <a 
      href="https://t.me/flat_radar_app_bot" 
      target="_blank" 
      rel="noopener noreferrer"
      class="fixed bottom-6 right-6 z-50 group flex items-center gap-3 bg-blue-600 hover:bg-blue-700 text-white font-bold p-4 rounded-full shadow-2xl shadow-blue-600/40 transition-all hover:scale-105"
      title="Написати в підтримку або запустити бота"
    >
      <svg class="w-6 h-6 fill-current" viewBox="0 0 24 24">
        <path d="M12 0C5.373 0 0 5.373 0 12s5.373 12 12 12 12-5.373 12-12S18.627 0 12 0zm5.562 8.161c-.18 1.897-.962 6.502-1.359 8.627-.168.9-.5 1.201-.82 1.23-.697.064-1.226-.461-1.901-.903-1.056-.692-1.653-1.123-2.678-1.799-1.185-.781-.417-1.21.258-1.911.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.139-5.062 3.345-.479.329-.913.489-1.302.481-.428-.009-1.252-.242-1.865-.442-.751-.244-1.349-.374-1.297-.789.027-.216.324-.437.893-.663 3.498-1.524 5.831-2.529 6.998-3.015 3.333-1.386 4.025-1.627 4.477-1.635.099-.002.321.023.465.141.12.098.153.231.169.324.015.093.034.305.019.472z"/>
      </svg>
      <span class="max-w-0 overflow-hidden whitespace-nowrap group-hover:max-w-xs transition-all duration-300 text-sm pr-1">
        Підтримка та Бот
      </span>
    </a>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

// Стейт для інтерактивного калькулятора
const rentBudget = ref(16000)
const realtorFee = computed(() => Math.round(rentBudget.value * 0.5))
const netSavings = computed(() => Math.max(0, realtorFee.value - 149))

// Дані для Live-радара
const liveFeed = ref([
  {
    source: 'DOM.RIA',
    timeAgo: '2 хв тому',
    title: '1-кімн. квартира, 42 м²',
    district: 'Київ, вул. Ірпінська (Академмістечко)',
    price: '12 500 грн',
    trust: 'Ймовірність власника: 95%'
  },
  {
    source: 'DOM.RIA',
    timeAgo: '6 хв тому',
    title: '2-кімн. квартира, 56 м²',
    district: 'Львів, Франківський р-н',
    price: '16 000 грн',
    trust: 'Без комісії (Перевірено)'
  },
  {
    source: 'DOM.RIA',
    timeAgo: '11 хв тому',
    title: '1-кімн. студія, 35 м²',
    district: 'Ужгород, Центр',
    price: '14 000 грн',
    trust: 'Ймовірність власника: 90%'
  }
])

// Відгуки
const reviews = ref([
  {
    author: 'Олексій М.',
    location: 'Київ, КПІ',
    text: 'Шукав квартиру два тижні, рієлтори перехоплювали всі нормальні варіанти за хвилини. Підключив PRO, бот надіслав оголошення з DOM.RIA, подзвонив першим і домовився напряму з господарем. Зекономив 8000 грн!'
  },
  {
    author: 'Марина Коваленко',
    location: 'Львів',
    text: 'Дуже зручно, що не треба сидіти і оновлювати сайти нерухомості вручну. Вказала бюджет до 15 000 грн, і всі нові квартири просто прилітають у Telegram під час роботи.'
  },
  {
    author: 'Дмитро В.',
    location: 'Івано-Франківськ',
    text: 'Фільтр посередників реально рятує нерви. Навіть якщо трапляється рієлтор, бот одразу попереджає червоним індикатором. За 3 дні знайшли чудову двушку.'
  }
])

// FAQ-акордеон
const openFaqIndex = ref(0)
const toggleFaq = (idx) => {
  openFaqIndex.value = openFaqIndex.value === idx ? -1 : idx
}

const faqs = ref([
  {
    q: 'Як система розуміє, що оголошення від власника, а не рієлтора?',
    a: 'Наш алгоритм аналізує текст оголошення, стоп-слова, історію продавця та специфічні маркери майданчиків, розраховуючи відсоток довіри (Trust Score). У повідомленні в Telegram ви одразу бачите зелений або червоний індикатор.'
  },
  {
    q: 'Як швидко я отримуватиму сповіщення в Telegram?',
    a: 'На тарифі PRO система перевіряє базу нерухомості (DOM.RIA) кожні декілька хвилин. Як тільки з’являється квартира під ваш бюджет, бот миттєво надсилає її вам.'
  },
  {
    q: 'Чи важко підключити Telegram-бота?',
    a: 'Ні, після реєстрації в особистому кабінеті ви просто натискаєте одну кнопку «Підключити Telegram», запускаєте бота, і ваш профіль прив’язується автоматично.'
  },
  {
    q: 'Чи можу я змінити параметри пошуку після створення завдання?',
    a: 'Так, в особистому кабінеті ви можете будь-коли видалити старі фільтри або створити нове завдання з іншим бюджетом, містом чи кількістю кімнат.'
  }
])

const scrollToTop = () => {
  window.scrollTo({ top: 0, behavior: 'smooth' })
}
</script>