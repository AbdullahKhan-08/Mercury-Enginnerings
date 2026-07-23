// Generic modal open/close
function openModal(id){ document.getElementById(id).classList.add('open'); }
function closeModal(id){ document.getElementById(id).classList.remove('open'); }

// Currency formatter (PKR style grouping)
function fmt(n){ return "Rs. " + (n || 0).toLocaleString('en-PK'); }

// Live Total Cost / Profit calculation for project cost breakdown forms
function initCostCalculator(scopeSelector){
  const scope = document.querySelector(scopeSelector) || document;
  const costInputs = scope.querySelectorAll('.cost');
  const tpcInput = scope.querySelector('.tpc');
  const totalCostEl = scope.querySelector('.total-cost-out');
  const profitEl = scope.querySelector('.profit-out');

  function recalc(){
    let total = 0;
    costInputs.forEach(c => total += Number(c.value || 0));
    const tpc = Number((tpcInput && tpcInput.value) || 0);
    if (totalCostEl) totalCostEl.textContent = fmt(total);
    if (profitEl) profitEl.textContent = fmt(tpc - total);
  }

  costInputs.forEach(el => el.addEventListener('input', recalc));
  if (tpcInput) tpcInput.addEventListener('input', recalc);
  recalc();
}

// Dropzone demo interactivity (visual only — no real upload in this static prototype)
function initDropzone(zoneId, fileInputId, statusId){
  const zone = document.getElementById(zoneId);
  const input = document.getElementById(fileInputId);
  const status = document.getElementById(statusId);
  if (!zone) return;

  zone.addEventListener('click', () => input && input.click());
  ['dragenter','dragover'].forEach(evt =>
    zone.addEventListener(evt, e => { e.preventDefault(); zone.classList.add('dragover'); })
  );
  ['dragleave','drop'].forEach(evt =>
    zone.addEventListener(evt, e => { e.preventDefault(); zone.classList.remove('dragover'); })
  );
  zone.addEventListener('drop', e => {
    const file = e.dataTransfer.files[0];
    if (file && status) status.textContent = "Selected: " + file.name;
  });
  if (input){
    input.addEventListener('change', () => {
      if (input.files[0] && status) status.textContent = "Selected: " + input.files[0].name;
    });
  }
}
function openCreateModal(cfg){
  const form = document.getElementById(cfg.formId);
  form.action = cfg.url;
  form.reset();
  if (cfg.titleId) document.getElementById(cfg.titleId).textContent = cfg.title;
  form.querySelectorAll('.cost, .tpc').forEach(f => f.dispatchEvent(new Event('input', { bubbles: true })));
  openModal(cfg.modalId);
}

function openEditModal(cfg){
  const form = document.getElementById(cfg.formId);
  form.action = cfg.url;
  Object.keys(cfg.values).forEach(key => {
    const field = form.querySelector(`[name="${key}"]`);
    if (field) field.value = cfg.values[key];
  });
  form.querySelectorAll('.cost, .tpc').forEach(f => f.dispatchEvent(new Event('input', { bubbles: true })));
  if (cfg.titleId) document.getElementById(cfg.titleId).textContent = cfg.title;
  openModal(cfg.modalId);
}

document.addEventListener('DOMContentLoaded', () => {
  const params = new URLSearchParams(window.location.search);
  const highlight = params.get('highlight');
  if (highlight) {
    const row = document.getElementById('client-row-' + highlight) || document.getElementById('salesperson-row-' + highlight);
    if (row) {
      row.classList.add('row-highlight');
      row.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }
});
function toggleQuickAddSalesperson(){
  const box = document.getElementById('quickAddSalespersonBox');
  box.style.display = box.style.display === 'none' ? 'flex' : 'none';
}

async function quickAddSalesperson(){
  const nameInput = document.getElementById('quickSpName');
  const name = nameInput.value.trim();
  if (!name) return;

  const csrfToken = document.querySelector('#projectForm [name=csrfmiddlewaretoken]').value;
  const formData = new FormData();
  formData.append('name', name);

  const res = await fetch('/salespersons/quick-add/', {
    method: 'POST',
    headers: { 'X-CSRFToken': csrfToken },
    body: formData,
  });
  if (res.ok){
    const data = await res.json();
    const select = document.getElementById('salespersonQuickSelect');
    const opt = document.createElement('option');
    opt.value = data.id;
    opt.textContent = data.name;
    opt.selected = true;
    select.appendChild(opt);
    nameInput.value = '';
    document.getElementById('quickAddSalespersonBox').style.display = 'none';
  } else {
    alert('Could not add salesperson.');
  }
}