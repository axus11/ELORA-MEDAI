(() => {
const navButtons = [...document.querySelectorAll('.nav-link[data-page]')];
  const pages = [...document.querySelectorAll('.page-section')];
  const title = document.getElementById('pageTitle');
  const titles = {
    overview: 'Dashboard Overview', patient: 'Patient Inquiry & Handover',
    cases: 'Clinical Case Workflow', evidence: 'Evidence / Research',
    pharmacy: 'Pharmacy Price List', laboratory: 'Laboratory & Imaging Prices',
    settings: 'Language, Data Import & Safety'
  };
  const sidebar = document.getElementById('sidebar');

  function showPage(name) {
    pages.forEach(page => page.classList.toggle('active', page.id === `page-${name}`));
    navButtons.forEach(button => button.classList.toggle('active', button.dataset.page === name));
    title.textContent = titles[name] || titles.overview;
    sidebar.classList.remove('open');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  navButtons.forEach(button => button.addEventListener('click', () => showPage(button.dataset.page)));
  document.querySelectorAll('[data-goto]').forEach(button => button.addEventListener('click', () => showPage(button.dataset.goto)));

  document.getElementById('mobileMenu')?.addEventListener('click', () => sidebar.classList.toggle('open'));

  function setLanguage(language) {
    document.documentElement.lang = language;
    document.querySelectorAll('[data-en][data-am]').forEach(element => {
      element.textContent = element.dataset[language] || element.dataset.en;
    });
    document.querySelectorAll('[data-set-lang]').forEach(button => {
      button.classList.toggle('selected', button.dataset.setLang === language);
    });
    const toggle = document.getElementById('languageToggle');
    toggle.querySelectorAll('span').forEach((span, index) => {
      span.classList.toggle('lang-active', (language === 'en' && index === 0) || (language === 'am' && index === 1));
    });
  }

  document.getElementById('languageToggle')?.addEventListener('click', () => {
    setLanguage(document.documentElement.lang === 'en' ? 'am' : 'en');
  });
  document.querySelectorAll('[data-set-lang]').forEach(button => {
    button.addEventListener('click', () => setLanguage(button.dataset.setLang));
  });

  const date = new Date();
  document.getElementById('todayDate').textContent = date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' }).toUpperCase();

  document.getElementById('dataFile')?.addEventListener('change', async event => {
    const file = event.target.files?.[0];
    const output = document.getElementById('fileResult');
    if (!file) { output.textContent = 'No file selected.'; return; }
    try {
      const text = await file.text();
      if (file.name.toLowerCase().endsWith('.json')) {
        const parsed = JSON.parse(text);
        const count = Array.isArray(parsed) ? parsed.length : Object.keys(parsed).length;
        output.textContent = `Valid JSON preview: ${count} top-level ${Array.isArray(parsed) ? 'records' : 'fields'}. Not uploaded.`;
      } else {
        const rows = text.split(/\r?\n/).filter(line => line.trim());
        if (!rows.length || !rows[0].includes(',')) throw new Error('CSV header row not detected');
        output.textContent = `CSV preview: ${Math.max(0, rows.length - 1)} data rows detected. Not uploaded.`;
      }
    } catch (error) {
      output.textContent = `File check failed: ${error.message}`;
    }
  });
})();
