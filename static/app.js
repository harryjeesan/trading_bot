/* ── DASHBOARD JS — TradePilot ── */

// ── Clock ──
function updateClock() {
  const now = new Date();
  document.getElementById('clock').textContent =
    now.toLocaleTimeString('en-US', { hour12: false }) + ' LOCAL';
}
setInterval(updateClock, 1000);
updateClock();

// ── Stats ──
let stats = { signals: 0, executed: 0, held: 0, rejected: 0 };

function updateStats() {
  document.getElementById('stat-signals').textContent  = stats.signals;
  document.getElementById('stat-executed').textContent = stats.executed;
  document.getElementById('stat-held').textContent     = stats.held;
  document.getElementById('stat-rejected').textContent = stats.rejected;
}

// ── Live Log Terminal ──
const terminal = document.getElementById('log-terminal');
let logsEmpty = true;

function addLog(type, message) {
  if (logsEmpty) { terminal.innerHTML = ''; logsEmpty = false; }
  const now = new Date().toLocaleTimeString('en-US', { hour12: false });
  const badges = { buy:'badge-buy', hold:'badge-hold', reject:'badge-reject', info:'badge-info', error:'badge-error' };
  const labels = { buy:'BUY', hold:'HOLD', reject:'REJECT', info:'INFO', error:'ERROR' };
  const line = document.createElement('div');
  line.className = 'log-line';
  line.innerHTML = `
    <span class="log-time">${now}</span>
    <span class="log-badge ${badges[type] || 'badge-info'}">${labels[type] || type.toUpperCase()}</span>
    <span class="log-msg">${message}</span>`;
  terminal.appendChild(line);
  terminal.scrollTop = terminal.scrollHeight;
}

document.getElementById('clear-logs-btn').addEventListener('click', () => {
  terminal.innerHTML = '<div class="terminal-placeholder">Waiting for TradingView signals…</div>';
  logsEmpty = true;
});

// ── Server-Sent Events — Real-time log stream from Flask ──
const evtSource = new EventSource('/stream');
evtSource.onmessage = (e) => {
  const data = JSON.parse(e.data);
  if (data.type === 'log') {
    addLog(data.level, data.message);
    // Update stats
    if (data.level === 'buy')    { stats.signals++; stats.executed++; }
    if (data.level === 'hold')   { stats.signals++; stats.held++; }
    if (data.level === 'reject') { stats.signals++; stats.rejected++; }
    updateStats();
  }
  if (data.type === 'status') {
    const dot   = document.getElementById('status-dot');
    const label = document.getElementById('status-label');
    if (data.online) {
      dot.classList.add('online');
      label.textContent = 'Bot Online';
    } else {
      dot.classList.remove('online');
      label.textContent = 'Bot Offline';
    }
  }
};
evtSource.onerror = () => {
  document.getElementById('status-dot').classList.remove('online');
  document.getElementById('status-label').textContent = 'Reconnecting…';
};

// ── Paper Mode Warning ──
document.getElementById('paper-mode').addEventListener('change', (e) => {
  document.getElementById('paper-warning').style.display = e.target.checked ? 'none' : 'block';
});

// ── Save Settings ──
document.getElementById('settings-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const btn      = document.getElementById('save-btn');
  const label    = document.getElementById('save-label');
  const spinner  = document.getElementById('save-spinner');
  const feedback = document.getElementById('save-feedback');

  btn.disabled   = true;
  label.style.display   = 'none';
  spinner.style.display = 'block';
  feedback.textContent  = '';

  const form = e.target;
  const payload = {
    ai_provider:   form.ai_provider.value,
    api_key:       form.api_key.value,
    max_buy_price: parseFloat(form.max_buy_price.value) || null,
    min_sell_price:parseFloat(form.min_sell_price.value) || null,
    quantity:      parseInt(form.quantity.value) || 10,
    ai_copilot:    form.ai_copilot.checked,
    news_module:   form.news_module.checked,
    alpaca_key:    form.alpaca_key.value,
    alpaca_secret: form.alpaca_secret.value,
    paper_mode:    form.paper_mode.checked,
  };

  try {
    const res = await fetch('/settings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    feedback.textContent = data.ok ? '✅ Settings saved!' : '❌ ' + data.error;
    feedback.className   = 'save-feedback ' + (data.ok ? 'success' : 'error');
  } catch (err) {
    feedback.textContent = '❌ Could not connect to server.';
    feedback.className   = 'save-feedback error';
  } finally {
    btn.disabled          = false;
    label.style.display   = 'block';
    spinner.style.display = 'none';
    setTimeout(() => { feedback.textContent = ''; }, 4000);
  }
});

// ── Copy Webhook URL ──
function copyWebhook() {
  const url = document.getElementById('webhook-url').textContent;
  navigator.clipboard.writeText(url).then(() => {
    const btn = document.getElementById('copy-webhook-btn');
    btn.textContent = 'Copied!';
    setTimeout(() => { btn.textContent = 'Copy'; }, 2000);
  });
}

// ── Load Settings from Server ──
async function loadSettings() {
  try {
    const res = await fetch('/settings');
    const data = await res.json();
    
    const form = document.getElementById('settings-form');
    form.ai_provider.value = data.ai_provider || 'gemini';
    if (data.api_key) {
      form.api_key.value = data.api_key;
    }
    if (data.max_buy_price !== null && data.max_buy_price !== undefined) {
      form.max_buy_price.value = data.max_buy_price;
    }
    if (data.min_sell_price !== null && data.min_sell_price !== undefined) {
      form.min_sell_price.value = data.min_sell_price;
    }
    form.quantity.value = data.quantity || 10;
    form.ai_copilot.checked = !!data.ai_copilot;
    form.news_module.checked = !!data.news_module;
    if (data.alpaca_key) {
      form.alpaca_key.value = data.alpaca_key;
    }
    if (data.alpaca_secret) {
      form.alpaca_secret.value = data.alpaca_secret;
    }
    form.paper_mode.checked = !!data.paper_mode;
    
    // Toggle paper trading warning based on loaded mode
    document.getElementById('paper-warning').style.display = data.paper_mode ? 'none' : 'block';
  } catch (err) {
    console.error('Error loading settings:', err);
  }
}

// ── Set online status on load ──
addLog('info', 'Dashboard loaded. Bot server is running.');
document.getElementById('status-dot').classList.add('online');
document.getElementById('status-label').textContent = 'Bot Online';
loadSettings();
