const $ = sel => document.querySelector(sel);

const ingestBtn = $('#ingestBtn');
const resetBtn  = $('#resetBtn');
const ingestInfo= $('#ingestInfo');
const askBtn    = $('#askBtn');
const askInfo   = $('#askInfo');

async function postJSON(url, body) {
  const r = await fetch(url, {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

ingestBtn.onclick = async () => {
  const files = $('#files').files;
  if (!files || files.length === 0) {
    ingestInfo.textContent = 'اختر ملفات أولاً';
    return;
  }
  ingestBtn.disabled = true;
  ingestInfo.textContent = 'جاري الرفع والفهرسة...';

  const fd = new FormData();
  for (const f of files) fd.append('files', f, f.name);

  try {
    const r = await fetch('http://127.0.0.1:8000/ingest', { method: 'POST', body: fd });
    const j = await r.json();
    ingestInfo.textContent = `تمت إضافة ${j.added ?? 0} مقطع` + (j.warnings?.length ? `، تحذيرات: ${j.warnings.join(' | ')}` : '');
  } catch (e) {
    ingestInfo.textContent = 'فشل الرفع: ' + e.message;
  } finally {
    ingestBtn.disabled = false;
  }
};

resetBtn.onclick = async () => {
  resetBtn.disabled = true;
  ingestInfo.textContent = 'يجري تفريغ الفهرس...';
  try {
    await fetch('http://127.0.0.1:8000/reset', { method: 'POST' });
    ingestInfo.textContent = 'تم التفريغ';
  } catch(e) {
    ingestInfo.textContent = 'فشل التفريغ: ' + e.message;
  } finally {
    resetBtn.disabled = false;
  }
};

askBtn.onclick = async () => {
  const question = $('#q').value.trim();
  if (!question) { askInfo.textContent = 'اكتب سؤالاً'; return; }

  askBtn.disabled = true;
  askInfo.textContent = '...';
  $('#answer').textContent = '';
  $('#ctx').textContent    = '';

  try {
    const j = await postJSON('http://127.0.0.1:8000/query', { question, k: 6, temperature: 0.1 });
    $('#answer').textContent = j.answer || '';
    const ctxLines = (j.contexts || []).map(c => {
      const src = (c.meta && c.meta.source) || '?';
      const pg  = (c.meta && (c.meta.page ?? 'بدون صفحة'));
      const head= `[${src} | ${pg}]`;
      return `${head}\n${(c.text || '').slice(0, 900)}\n`;
    });
    $('#ctx').textContent = ctxLines.join('\n');
    askInfo.textContent = 'تم';
  } catch (e) {
    askInfo.textContent = 'فشل الاستعلام: ' + e.message;
  } finally {
    askBtn.disabled = false;
  }
};

// basic health check on load
(async () => {
  try {
    const r = await fetch('http://127.0.0.1:8000/health');
    const j = await r.json();
    ingestInfo.textContent = `جاهز – وثائق: ${j.docs}, مقاطع متاحة: ${j.index_size}`;
  } catch(e) {
    ingestInfo.textContent = 'الخادم غير متصل؟ افتح 8000';
  }
})();
