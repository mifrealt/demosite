/* ── Слайдер ─────────────────────────────────────────────────────────────────
   Вызови initSlider(trackId, dotsId, intervalMs) после загрузки страницы
   ─────────────────────────────────────────────────────────────────────────── */
function initSlider(trackId, dotsId, interval) {
  const track = document.getElementById(trackId);
  const dotsEl = document.getElementById(dotsId);
  if (!track) return;

  const slides = track.children;
  const total = slides.length;
  let current = 0;
  let timer;

  // Создаём точки-индикаторы
  for (let i = 0; i < total; i++) {
    const dot = document.createElement('button');
    dot.className = 'slider__dot' + (i === 0 ? ' slider__dot--active' : '');
    dot.setAttribute('aria-label', 'Слайд ' + (i + 1));
    dot.addEventListener('click', () => { stopAuto(); goTo(i); startAuto(); });
    dotsEl.appendChild(dot);
  }

  function goTo(index) {
    current = (index + total) % total;
    track.style.transform = `translateX(-${current * 100}%)`;
    dotsEl.querySelectorAll('.slider__dot').forEach((d, i) => {
      d.classList.toggle('slider__dot--active', i === current);
    });
  }

  function startAuto() { timer = setInterval(() => goTo(current + 1), interval); }
  function stopAuto()  { clearInterval(timer); }

  startAuto();
  track.parentElement.addEventListener('mouseenter', stopAuto);
  track.parentElement.addEventListener('mouseleave', startAuto);

  // Кнопки ← → в шаблоне вызывают эту функцию
  window.sliderMove = (dir) => { stopAuto(); goTo(current + dir); startAuto(); };
}

/* ── Тост-уведомления ────────────────────────────────────────────────────────
   Использование: showToast('Сообщение', 'success' | 'error' | '')
   ─────────────────────────────────────────────────────────────────────────── */
function showToast(message, type = '') {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }
  const toast = document.createElement('div');
  toast.className = 'toast' + (type ? ' toast--' + type : '');
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.transition = 'opacity .35s, transform .35s';
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(40px)';
    setTimeout(() => toast.remove(), 350);
  }, 3500);
}

/* ── Инициализация при загрузке страницы ───────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {

  // Конвертируем flash-сообщения в тосты
  document.querySelectorAll('.flash').forEach(el => {
    const type = el.classList.contains('flash--success') ? 'success'
               : el.classList.contains('flash--error')   ? 'error' : '';
    showToast(el.textContent.trim(), type);
    el.style.display = 'none'; // скрываем исходный элемент
  });

  // Маска для телефонного поля (автоматически форматирует ввод)
  const phoneInput = document.getElementById('phone');
  if (phoneInput) {
    phoneInput.addEventListener('input', function () {
      let digits = this.value.replace(/\D/g, '');
      if (digits.length === 0) { this.value = ''; return; }
      if (digits[0] !== '8') digits = '8' + digits;
      digits = digits.slice(0, 11);
      let result = digits[0] || '';
      if (digits.length > 1) result += '(' + digits.slice(1, 4);
      if (digits.length > 4) result += ')' + digits.slice(4, 7);
      if (digits.length > 7) result += '-' + digits.slice(7, 9);
      if (digits.length > 9) result += '-' + digits.slice(9, 11);
      this.value = result;
    });
  }

  // Маска для поля даты ДД.ММ.ГГГГ
  const dateInput = document.getElementById('start_date');
  if (dateInput) {
    dateInput.addEventListener('input', function () {
      let v = this.value.replace(/\D/g, '');
      if (v.length > 2) v = v.slice(0, 2) + '.' + v.slice(2);
      if (v.length > 5) v = v.slice(0, 5) + '.' + v.slice(5, 9);
      this.value = v;
    });
  }

  // Плавное появление элементов при скролле (Intersection Observer)
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.animation = 'fadeUp .4s ease both';
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });
  document.querySelectorAll('.course-card').forEach(el => {
    el.style.opacity = '0';
    observer.observe(el);
  });
});
