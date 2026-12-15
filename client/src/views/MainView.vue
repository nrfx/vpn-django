<script setup>

</script>

<template>
  <section class="vv-hero">
    <div class="row g-5 align-items-center">
      <div class="col-lg-7">
        <p class="vv-eyebrow mb-3">VLESS · TROJAN · HYSTERIA2</p>
        <h1 class="m-0">Интернет без&nbsp;стен. Подключение за&nbsp;минуту.</h1>
        <p class="vv-hero-lead">Выбираете тариф, оформляете подписку в личном кабинете и подключаетесь к любому из наших серверов.</p>
        <div class="d-flex flex-wrap gap-2 mt-4 pt-2">
          <router-link class="btn btn-primary vv-btn-lg" to="/tariffs">Выбрать тариф</router-link>
          <router-link class="btn vv-btn-ghost vv-btn-lg" to="/servers">Посмотреть серверы</router-link>
        </div>
      </div>
      <div class="col-lg-5">
        <div class="vv-card p-4">
          <div class="d-flex justify-content-between align-items-center">
            <span class="text-muted">vvultura VPN</span>
            <span class="badge bg-success">Без логов</span>
          </div>
          <div class="d-flex align-items-center justify-content-center my-4 py-3 rounded-4" style="background: #EEF2F0;">
            <svg width="120" height="120" viewBox="0 0 120 120" fill="none">
              <circle cx="60" cy="60" r="54" stroke="#D5DDD9" stroke-width="2"/>
              <circle cx="60" cy="60" r="38" stroke="#D5DDD9" stroke-width="2"/>
              <circle cx="60" cy="60" r="54" stroke="#3F7A12" stroke-width="3" stroke-dasharray="120 400" stroke-linecap="round"/>
              <path d="M60 34 48 52h7l-11 18h32L65 52h7z" stroke="#3F7A12" stroke-width="2.5" stroke-linejoin="round"/>
            </svg>
          </div>
          <div class="row g-2">
            <div class="col-6"><div class="vv-stat"><div class="vv-stat-label">Протоколы</div><div class="fw-semibold vv-mono">VLESS, Trojan</div></div></div>
            <div class="col-6"><div class="vv-stat"><div class="vv-stat-label">Трафик</div><div class="fw-semibold">Без ограничений</div></div></div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="vv-band">
    <div class="vv-wrap row g-4 mx-auto">
      <div class="col-sm-6 col-lg-3 d-flex gap-3">
        <i class="bi bi-lock fs-4" style="color: #3F7A12;"></i>
        <div><div class="fw-semibold">Не храним логи</div><div class="text-muted small">Никакой истории посещений</div></div>
      </div>
      <div class="col-sm-6 col-lg-3 d-flex gap-3">
        <i class="bi bi-laptop fs-4" style="color: #3F7A12;"></i>
        <div><div class="fw-semibold">Несколько устройств</div><div class="text-muted small">Лимит зависит от тарифа</div></div>
      </div>
      <div class="col-sm-6 col-lg-3 d-flex gap-3">
        <i class="bi bi-lightning-charge fs-4" style="color: #3F7A12;"></i>
        <div><div class="fw-semibold">Высокая скорость</div><div class="text-muted small">Без ограничений трафика</div></div>
      </div>
      <div class="col-sm-6 col-lg-3 d-flex gap-3">
        <i class="bi bi-globe2 fs-4" style="color: #3F7A12;"></i>
        <div><div class="fw-semibold">Разные локации</div><div class="text-muted small">Серверы в нескольких странах</div></div>
      </div>
    </div>
  </section>

  <section class="vv-wrap py-5">
    <h2 class="fs-1 mt-4">Три шага</h2>
    <div class="row g-4 mt-2 mb-4">
      <div class="col-md-4">
        <div class="vv-step">
          <div class="vv-mono" style="color: #3F7A12;">01</div>
          <div class="fw-semibold fs-5 mt-2">Вход</div>
          <p class="text-muted mt-2">Войдите в личный кабинет по логину и паролю.</p>
        </div>
      </div>
      <div class="col-md-4">
        <div class="vv-step">
          <div class="vv-mono" style="color: #3F7A12;">02</div>
          <div class="fw-semibold fs-5 mt-2">Тариф</div>
          <p class="text-muted mt-2">Выберите тариф — подписка появится в кабинете.</p>
        </div>
      </div>
      <div class="col-md-4">
        <div class="vv-step">
          <div class="vv-mono" style="color: #3F7A12;">03</div>
          <div class="fw-semibold fs-5 mt-2">Сервер</div>
          <p class="text-muted mt-2">Подключайтесь к серверу в нужной стране.</p>
        </div>
      </div>
    </div>
  </section>

  <footer class="vv-band vv-band-fill">
    <div class="vv-footer d-flex flex-wrap justify-content-between gap-3">
      <span>© 2026 VVULTURA VPN · учебный проект</span>
      <span class="d-flex gap-4">
        <router-link to="/tariffs">Тарифы</router-link>
        <router-link to="/servers">Серверы</router-link>
      </span>
    </div>
  </footer>
</template>

<style scoped>

</style>
