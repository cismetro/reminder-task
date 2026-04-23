/* ─────────────────────────────────────────────
   STR-ReminderTask — app.js
   ───────────────────────────────────────────── */

// ── WebSocket / Real-time Alerts ──────────────
let socket;
let snoozeTargetId = null;
let pendingAlerts  = 0;

document.addEventListener('DOMContentLoaded', () => {
  initSocket();
  initCalendar();
  autoFadeAlerts();
});

function initSocket() {
  try {
    socket = io({ transports: ['websocket', 'polling'] });

    socket.on('connect', () => console.log('[STR] Socket conectado'));

    socket.on('reminder_alert', (reminder) => {
      pendingAlerts++;
      updateNotifBadge();
      showToast(reminder);
      playAlertSound(reminder);
      if (Notification.permission === 'granted') sendBrowserNotif(reminder);
    });

    socket.on('disconnect', () => console.warn('[STR] Socket desconectado'));
  } catch(e) {
    console.warn('[STR] Socket.IO não disponível:', e);
  }

  // Request browser notification permission
  if ('Notification' in window && Notification.permission === 'default') {
    Notification.requestPermission();
  }
}

// ── Toast ─────────────────────────────────────
function showToast(reminder) {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.innerHTML = `
    <div class="toast-icon"><i class="fa-solid fa-bell"></i></div>
    <div class="toast-body">
      <div class="toast-title">${escHtml(reminder.title)}</div>
      <div class="toast-msg">
        ${escHtml(reminder.category)} · ${escHtml(reminder.priority)}
        <br>${formatDt(reminder.remind_at)}
      </div>
    </div>
    <button class="toast-close" onclick="dismissToast(this)">×</button>
  `;
  container.appendChild(toast);

  // The toast will now persist until manually closed
}

function dismissToast(btn) {
  const toast = btn.closest ? btn.closest('.toast') : btn;
  if (!toast) return;
  toast.classList.add('toast-out');
  setTimeout(() => toast.remove(), 300);
}

// ── Sound ─────────────────────────────────────
function playAlertSound(reminder) {
  if (reminder && reminder.sound) {
    try {
      const audio = new Audio('/static/sounds/' + reminder.sound);
      audio.play().catch(e => {
        console.warn('Audio.play failed, falling back to synth beep:', e);
        synthBeep();
      });
      return;
    } catch(e) {
      synthBeep();
    }
  } else {
    synthBeep();
  }
}

function synthBeep() {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.connect(gain);
    gain.connect(ctx.destination);

    osc.type = 'sine';
    osc.frequency.setValueAtTime(880, ctx.currentTime);
    osc.frequency.exponentialRampToValueAtTime(440, ctx.currentTime + 0.5);
    gain.gain.setValueAtTime(0.3, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.8);

    osc.start(ctx.currentTime);
    osc.stop(ctx.currentTime + 0.8);
  } catch(e) {
    console.warn('[STR] AudioContext não disponível:', e);
  }
}

// ── Browser Notification ──────────────────────
function sendBrowserNotif(reminder) {
  new Notification('⏰ ' + reminder.title, {
    body: `${reminder.category} · ${reminder.priority}\n${reminder.remind_at}`,
    icon: '/static/img/logo.png',
    tag:  'str-reminder-' + reminder.id,
    requireInteraction: true // <--- Faz com que o aviso do Windows não suma até o usuário clicar nela!
  });
}

// ── Badge ─────────────────────────────────────
function updateNotifBadge() {
  const badge = document.getElementById('notifCount');
  
  if (!badge) return;
  if (pendingAlerts > 0) {
    badge.style.display = 'grid';
    badge.textContent   = pendingAlerts;
  } else {
    badge.style.display = 'none';
  }
}

document.getElementById('notifBell')?.addEventListener('click', () => {
  pendingAlerts = 0;
  updateNotifBadge();
});

// ── Snooze ────────────────────────────────────
function openSnooze(id) {
  snoozeTargetId = id;
  document.getElementById('snoozeModal').style.display = 'grid';
}
function closeSnooze() {
  document.getElementById('snoozeModal').style.display = 'none';
  snoozeTargetId = null;
}
async function confirmSnooze(minutes) {
  if (!snoozeTargetId) return;
  try {
    const res = await fetch(`/reminder/${snoozeTargetId}/snooze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ minutes }),
    });
    if (res.ok) {
      closeSnooze();
      showQuickToast(`Lembrete adiado por ${minutes} minuto${minutes!==1?'s':''}`, 'success');
    }
  } catch(e) {
    showQuickToast('Erro ao adiar lembrete', 'danger');
  }
}

// ── Complete ──────────────────────────────────
async function completeReminder(id) {
  try {
    const res = await fetch(`/reminder/${id}/complete`, { method: 'POST' });
    if (res.ok) {
      const card = document.querySelector(`[data-id="${id}"]`);
      if (card) {
        card.style.transition = 'opacity .3s, transform .3s';
        card.style.opacity = '0';
        card.style.transform = 'translateX(-20px)';
        setTimeout(() => { card.remove(); }, 300);
      }
      showQuickToast('Lembrete concluído!', 'success');
    }
  } catch(e) {
    showQuickToast('Erro ao concluir', 'danger');
  }
}

// ── Quick Toast (without reminder obj) ───────
function showQuickToast(msg, type='info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;
  const icons = { success:'fa-circle-check', danger:'fa-circle-xmark', info:'fa-circle-info' };
  const colors = { success:'#79b24a', danger:'#e81d51', info:'#4fc9c4' };
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.style.borderLeftColor = colors[type] || colors.info;
  toast.innerHTML = `
    <div class="toast-icon" style="color:${colors[type]}"><i class="fa-solid ${icons[type]||icons.info}"></i></div>
    <div class="toast-body"><div class="toast-title">${escHtml(msg)}</div></div>
    <button class="toast-close" onclick="dismissToast(this)">×</button>
  `;
  container.appendChild(toast);
  setTimeout(() => dismissToast(toast.querySelector('.toast-close')), 4000);
}

// ── Sidebar Toggle ────────────────────────────
function toggleSidebar() {
  document.getElementById('sidebar')?.classList.toggle('open');
}

// ── Auto-fade flash alerts ────────────────────
function autoFadeAlerts() {
  document.querySelectorAll('.alert').forEach(el => {
    setTimeout(() => el.remove(), 5000);
  });
}

// ── Calendar View ─────────────────────────────
function initCalendar() {
  const grid = document.getElementById('calendarGrid');
  if (!grid) return;

  const data = (typeof remindersData !== 'undefined') ? remindersData : [];
  const now  = new Date();
  const year = now.getFullYear();
  const month= now.getMonth();

  const monthNames = ['Janeiro','Fevereiro','Março','Abril','Maio','Junho','Julho','Agosto','Setembro','Outubro','Novembro','Dezembro'];
  const dayNames   = ['Dom','Seg','Ter','Qua','Qui','Sex','Sáb'];

  const firstDay  = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month+1, 0).getDate();

  let html = `
    <div class="cal-header">
      <span class="cal-month">${monthNames[month]} ${year}</span>
    </div>
    <div class="cal-grid">
      ${dayNames.map(d=>`<div class="cal-dow">${d}</div>`).join('')}
  `;

  // blank cells
  for(let i=0;i<firstDay;i++) html += '<div class="cal-cell empty"></div>';

  for(let d=1;d<=daysInMonth;d++) {
    const dateStr = `${year}-${String(month+1).padStart(2,'0')}-${String(d).padStart(2,'0')}`;
    const dayEvents = data.filter(r => r.remind_at && r.remind_at.startsWith(dateStr));
    const isToday = d===now.getDate();
    html += `<div class="cal-cell ${isToday?'today':''}">
      <span class="cal-day">${d}</span>
      ${dayEvents.map(r=>`<div class="cal-event" style="background:${r.color||'#4fc9c4'}" title="${escHtml(r.title)}">${escHtml(r.title.substring(0,14))}</div>`).join('')}
    </div>`;
  }
  html += '</div>';
  grid.innerHTML = html;

  // Inline calendar CSS
  const style = document.createElement('style');
  style.textContent = `
    .cal-header { text-align:center; margin-bottom:16px; }
    .cal-month  { font-size:1.1rem; font-weight:700; color:var(--primary); }
    .cal-grid   { display:grid; grid-template-columns:repeat(7,1fr); gap:4px; }
    .cal-dow    { text-align:center; font-size:.72rem; font-weight:700; color:var(--text-muted); padding:6px 0; }
    .cal-cell   { min-height:70px; background:var(--bg2); border-radius:8px; padding:6px; border:1px solid var(--border); }
    .cal-cell.empty { background:transparent; border-color:transparent; }
    .cal-cell.today { border-color:var(--primary); }
    .cal-day    { font-size:.78rem; font-weight:700; color:var(--text-dim); display:block; margin-bottom:4px; }
    .cal-cell.today .cal-day { color:var(--primary); }
    .cal-event  { font-size:.68rem; padding:2px 5px; border-radius:4px; color:#fff; margin-bottom:2px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
  `;
  document.head.appendChild(style);
}

// ── Helpers ───────────────────────────────────
function escHtml(str) {
  if(!str) return '';
  return String(str)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;')
    .replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function formatDt(dt) {
  if(!dt) return '';
  const d = new Date(dt);
  return d.toLocaleString('pt-BR');
}
