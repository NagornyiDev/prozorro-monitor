<template>
  <div class="min-h-screen flex items-center justify-center bg-slate-50">
    <div class="max-w-md w-full p-8 bg-white rounded-xl shadow-lg border border-slate-100">
      <h2 class="text-2xl font-bold text-center text-slate-800 mb-6">Відновлення пароля</h2>
      
      <p class="text-slate-600 text-center mb-6" v-if="!isSent">
        Введіть ваш email, і ми надішлемо посилання для безпечного скидання пароля.
      </p>
      
      <div v-if="isSent" class="p-4 bg-green-50 text-green-700 rounded-lg text-center font-medium">
        ✅ Посилання надіслано! Перевірте вашу скриньку.
      </div>
      
      <form @submit.prevent="submitEmail" v-else>
        <div class="mb-5">
          <label class="block text-slate-700 font-medium mb-2">Email</label>
          <input 
            v-model="email" 
            type="email" 
            required 
            placeholder="name@example.com"
            class="w-full px-4 py-3 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-shadow"
          >
        </div>
        <button 
          type="submit" 
          :disabled="isLoading" 
          class="w-full bg-blue-600 text-white font-bold py-3 rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {{ isLoading ? 'Відправка...' : 'Надіслати посилання' }}
        </button>
      </form>
      
      <div class="mt-6 text-center">
        <router-link to="/login" class="text-blue-600 hover:text-blue-800 font-medium transition-colors">
          Повернутися до входу
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const email = ref('');
const isSent = ref(false);
const isLoading = ref(false);

const submitEmail = async () => {
  isLoading.value = true;
  try {
    // Изменено с http://localhost:8000 на относительный путь
    const res = await fetch('/users/forgot-password', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: email.value })
    });
    // Завжди показуємо успіх заради безпеки (щоб не підбирали email-и)
    isSent.value = true;
  } catch (error) {
    console.error(error);
    alert("Помилка з'єднання з сервером. Перевірте інтернет або зверніться в підтримку.");
  } finally {
    isLoading.value = false;
  }
};
</script>