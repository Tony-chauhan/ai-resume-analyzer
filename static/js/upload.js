/* ═══════════════════════════════════════════════════════
   AI Resume Analyzer — File Upload & Drag-Drop
   Developed by: Dharmender Chauhan | Sqrock IT Solution
═══════════════════════════════════════════════════════ */

'use strict';

document.addEventListener('DOMContentLoaded', () => {
  const dropZone    = document.getElementById('dropZone');
  const fileInput   = document.getElementById('resumeInput');
  const dropContent = document.getElementById('dropContent');
  const dropPreview = document.getElementById('dropPreview');
  const fileNameEl  = document.getElementById('fileName');
  const fileSizeEl  = document.getElementById('fileSize');
  const removeBtn   = document.getElementById('removeFile');
  const analyzeBtn  = document.getElementById('analyzeBtn');
  const analyzeForm = document.getElementById('analyzeForm');

  if (!dropZone || !fileInput) return;

  // ── Click to open file picker ──────────────────────────────────────────
  dropZone.addEventListener('click', e => {
    if (e.target !== removeBtn && !removeBtn?.contains(e.target)) {
      fileInput.click();
    }
  });

  // ── File input change ──────────────────────────────────────────────────
  fileInput.addEventListener('change', () => {
    if (fileInput.files[0]) showPreview(fileInput.files[0]);
  });

  // ── Drag & Drop events ─────────────────────────────────────────────────
  ['dragenter', 'dragover'].forEach(evt => {
    dropZone.addEventListener(evt, e => {
      e.preventDefault();
      e.stopPropagation();
      dropZone.classList.add('drag-over');
    });
  });

  ['dragleave', 'drop'].forEach(evt => {
    dropZone.addEventListener(evt, e => {
      e.preventDefault();
      e.stopPropagation();
      dropZone.classList.remove('drag-over');
    });
  });

  dropZone.addEventListener('drop', e => {
    const files = e.dataTransfer?.files;
    if (files && files[0]) {
      if (isValidFile(files[0])) {
        // Transfer file to input
        const dt = new DataTransfer();
        dt.items.add(files[0]);
        fileInput.files = dt.files;
        showPreview(files[0]);
      } else {
        showError('Only PDF, DOCX, and TXT files are allowed.');
      }
    }
  });

  // ── Remove file ────────────────────────────────────────────────────────
  if (removeBtn) {
    removeBtn.addEventListener('click', e => {
      e.stopPropagation();
      fileInput.value = '';
      dropContent.style.display = '';
      dropPreview.style.display = 'none';
      if (analyzeBtn) analyzeBtn.disabled = true;
    });
  }

  // ── Form submit loading state ──────────────────────────────────────────
  if (analyzeForm) {
    analyzeForm.addEventListener('submit', e => {
      if (!fileInput.files[0]) {
        e.preventDefault();
        showError('Please select a resume file first.');
        return;
      }
      // Loading state
      const normalText  = analyzeBtn?.querySelector('.btn-normal-text');
      const loadingText = analyzeBtn?.querySelector('.btn-loading-text');
      if (normalText)  normalText.style.display  = 'none';
      if (loadingText) loadingText.style.display  = 'inline-flex';
      if (analyzeBtn)  analyzeBtn.disabled = true;
    });
  }

  // ── Helpers ────────────────────────────────────────────────────────────
  function isValidFile(file) {
    const allowed = ['application/pdf',
                     'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                     'text/plain'];
    const ext = file.name.split('.').pop().toLowerCase();
    return allowed.includes(file.type) || ['pdf','docx','txt'].includes(ext);
  }

  function showPreview(file) {
    if (!isValidFile(file)) {
      showError('Only PDF, DOCX, and TXT files are allowed (max 16 MB).');
      return;
    }
    if (file.size > 16 * 1024 * 1024) {
      showError('File size exceeds 16 MB limit.');
      return;
    }

    if (fileNameEl) fileNameEl.textContent = file.name;
    if (fileSizeEl) fileSizeEl.textContent = formatBytes(file.size);

    dropContent.style.display = 'none';
    dropPreview.style.display = 'flex';
    if (analyzeBtn) analyzeBtn.disabled = false;
  }

  function formatBytes(bytes) {
    if (bytes < 1024)           return bytes + ' B';
    if (bytes < 1024 * 1024)    return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
  }

  function showError(msg) {
    const el = document.createElement('div');
    el.className = 'flash-alert flash-error animate__animated animate__fadeInDown';
    el.innerHTML = `<i class="fas fa-exclamation-circle me-2"></i>${msg}
      <button class="flash-close" onclick="this.parentElement.remove()">
        <i class="fas fa-times"></i>
      </button>`;
    const container = document.getElementById('flashContainer')
      || Object.assign(document.createElement('div'), { id: 'flashContainer', className: 'flash-container' });
    if (!document.getElementById('flashContainer')) document.body.appendChild(container);
    container.prepend(el);
    setTimeout(() => el.remove(), 4000);
  }
});
