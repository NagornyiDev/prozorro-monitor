<template>
  <div class="min-h-screen flex items-center justify-center bg-slate-50">
    <div class="max-w-md w-full p-8 bg-white rounded-xl shadow-lg border border-slate-100">
      <h2 class="text-2xl font-bold text-center text-slate-800 mb-6">Створення пароля</h2>
      
      <div v-if="isSuccess" class="p-4 bg-green-50 text-green-700 rounded-lg text-center mb-6">
        🎉 Пароль успішно змінено!
        <router-link to="/login" class="block mt-4 text-blue-600 font-bold hover:underline">
          Перейти до входу
        </router-link>
      </div>
      
      <form @submit.prevent="submitNewPassword" v-else>
        <div class="mb-4">
          <label class="block text-slate-700 font-medium mb-2">Новий пароль</label>
          <input 
            v-model="password" 
            type="password" 
            required 
            minlength="6" 
            placeholder="Мінімум 6 символів"
            class="w-full px-4 py-3 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
        </div>
        <div class="mb-6">
          <label class="block text-slate-700 font-medium mb-2">Підтвердження пароля</label>
          <input 
            v-model="passwordConfirm" 
            type="password" 
            required 
            minlength="6" 
            placeholder="Повторіть пароль"
            class="w-full px-4 py-3 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
        </div>
        <button 
          type="submit" 
          :disabled="isLoading" 
          class="w-full bg-blue-600 text-white font-bold py-3 rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
        >
          {{ isLoading ? 'Збереження...' : 'Зберегти пароль' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';

const route = useRoute();
const password = ref('');
const passwordConfirm = ref('');
const isLoading = ref(false);
const isSuccess = ref(false);
const token = ref('');

onMounted(() => {
  // Витягуємо токен з URL (з листа прийде щось типу ?token=eyJhb...)
  token.value = route.query.token;
});

const submitNewPassword = async () => {
  if (!token.value) {
    alert("Відсутній токен безпеки! Будь ласка, перейдіть за посиланням з листа ще раз.");
    return;
  }
  if (password.value !== passwordConfirm.value) {
    alert("Паролі не співпадають!");
    return;
  }
  
  isLoading.value = true;
  try {
    // Изменено с абсолютного адреса на относительный
    const res = await fetch('/users/reset-password', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ 
        token: token.value, 
        new_password: password.value 
      })
    });
    
    const data = await res.json();
    
    if (res.ok) {
      isSuccess.value = true;
    } else {
      alert(data.detail || "Посилання застаріло або є недійсним.");
    }
  } catch (error) {
    console.error(error);
    alert("Помилка з'єднання з сервером.");
  } finally {
    isLoading.value = false;
  }
};
</script>