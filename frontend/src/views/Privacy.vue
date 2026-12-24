<template>
  <div class="min-h-screen bg-slate-50 text-slate-800 py-12 px-6">
    <div class="max-w-4xl mx-auto bg-white p-8 md:p-12 rounded-2xl shadow-sm border border-slate-200">
      <button @click="$router.push('/')" class="text-blue-600 font-medium mb-8 hover:underline flex items-center gap-2">
        &larr; На головну
      </button>
      
      <h1 class="text-3xl font-extrabold mb-6">Політика конфіденційності</h1>
      <p class="text-slate-500 mb-8">Остання зміна: Жовтень 2026</p>

      <div class="space-y-6 text-slate-700 leading-relaxed">
        <section>
          <h2 class="text-xl font-bold mb-3">1. Збір та використання даних</h2>
          <p>Ми збираємо мінімально необхідний обсяг даних для забезпечення роботи сервісу Flat Tracker:</p>
          <ul class="list-disc pl-6 mt-2 space-y-1">
            <li><strong>Електронна пошта (email):</strong> для авторизації та відновлення доступу.</li>
            <li><strong>Telegram Chat ID:</strong> виключно для надсилання сповіщень про нові квартири.</li>
            <li><strong>Пароль:</strong> зберігається у зашифрованому вигляді (хеш). Сервіс не має доступу до вашого реального пароля.</li>
          </ul>
        </section>

        <section>
          <h2 class="text-xl font-bold mb-3">2. Передача даних третім особам</h2>
          <p>Ми не продаємо, не обмінюємо і не передаємо особисті дані користувачів стороннім компаніям для маркетингових цілей. Передача даних можлива виключно у таких випадках:</p>
          <ul class="list-disc pl-6 mt-2 space-y-1">
            <li>Фінансовим партнерам (еквайринговим системам) передається ідентифікатор замовлення для обробки платежу. Дані банківських карток ми <strong>не збираємо і не зберігаємо</strong>.</li>
            <li>Законні вимоги державних або правоохоронних органів відповідно до законодавства України.</li>
          </ul>
        </section>

        <section>
          <h2 class="text-xl font-bold mb-3">3. Захист інформації</h2>
          <p>Ми використовуємо сучасні стандарти шифрування (JWT-токени, HTTPS, безпечне хешування паролів bcrypt), щоб захистити ваш обліковий запис від несанкціонованого доступу.</p>
        </section>
        
        <section>
          <h2 class="text-xl font-bold mb-3">4. Згода користувача</h2>
          <p>Реєструючись на сайті та використовуючи сервіс, ви даєте згоду на обробку ваших персональних даних відповідно до умов цієї Політики.</p>
        </section>
      </div>
    </div>
  </div>
</template>