(() => {
  'use strict';
  const languages = ['zh-CN','zh-TW','en','ja','ko','ru','es','fr'];
  const storageKey = 'ovital.language';
  function match(input) {
    const code = String(input || '').toLowerCase().replace(/_/g, '-');
    if (/^zh(-|$)/.test(code)) return /^zh-(hant|tw|hk|mo)(-|$)/.test(code) ? 'zh-TW' : 'zh-CN';
    return languages.find(x => x === code.split('-')[0]);
  }
  const requested = match(new URLSearchParams(location.search).get('lang'));
  let saved;
  try { saved = match(localStorage.getItem(storageKey)); } catch {}
  const language = requested || saved || [...(navigator.languages || []),navigator.language].map(match).find(Boolean) || 'zh-CN';
  const chooser = document.getElementById('locale');
  const label = document.getElementById('localeLabel');
  function setLabel(code) {
    chooser.value = code;
    label.textContent = code === 'zh-CN' ? '简中' : code === 'zh-TW' ? '繁中' : code.toUpperCase();
    chooser.title = chooser.selectedOptions[0].textContent;
  }
  setLabel(language);
  chooser.addEventListener('change', () => {
    const url = new URL(location.href);
    url.searchParams.set('lang', chooser.value);
    try { localStorage.setItem(storageKey, chooser.value); } catch {}
    location.assign(url.href);
  });
  window.ovitalText = value => value;
  if (language === 'zh-CN') return;

  const phrase = /[一-鿿]+(?:[，、：；！？。][一-鿿]+)*/g;
  const skip = 'script,style,pre,code,textarea,[translate=no],[contenteditable],#groupSelect option:not([value=""])';
  const attrs = ['placeholder','aria-label','title','alt'];
  const pack = document.createElement('script');
  pack.onerror = () => { setLabel('zh-CN'); document.documentElement.lang = 'zh-CN'; };
  window.ovitalInstall = (code, strings) => {
    if (code !== language) return;
    const lookup = key => Object.prototype.hasOwnProperty.call(strings,key) && strings[key] || key;
    function translate(value) {
      if (!value || !/[一-鿿]/.test(value)) return value;
      const clean = value.trim();
      if (lookup(clean) !== clean) return value.replace(clean, () => lookup(clean));
      const localized = value.replace(phrase, (key, i, raw) => {
        const text = lookup(key);
        if (text === key || ['zh-TW','ja'].includes(code)) return text;
        const gap = /[A-Za-z0-9]/;
        return (gap.test(raw[i-1] || '') ? ' ' : '') + text + (gap.test(raw[i+key.length] || '') ? ' ' : '');
      });
      return ['zh-TW','ja'].includes(code) ? localized : localized.replace(/：/g,': ').replace(/，/g,', ').replace(/。/g,'. ').replace(/（/g,' (').replace(/）/g,')');
    }
    window.ovitalText = translate;
    document.documentElement.lang = code;
    function localize(node) {
      if (node.nodeType === 3) {
        if (!node.parentElement || node.parentElement.closest(skip)) return;
        const value = translate(node.data);
        if (node.data !== value) node.data = value;
        return;
      }
      if (node.nodeType !== 1 || node.closest(skip)) return;
      for (const name of attrs) {
        const value = node.getAttribute(name);
        if (value && /[一-鿿]/.test(value)) node.setAttribute(name, translate(value));
      }
      if (node.tagName === 'OPTION' && !node.hasAttribute('value')) node.value = node.textContent;
      for (const child of node.childNodes) localize(child);
    }
    const observer = new MutationObserver(changes => {
      // Avoid translating newly written Japanese or Traditional Chinese twice.
      observer.disconnect();
      try {
        const targets = new Set();
        for (const change of changes) {
          if (change.type === 'childList') {
            for (const n of change.addedNodes) targets.add(n);
          } else if (change.type === 'attributes') {
            const el = change.target, key = change.attributeName;
            const raw = el.getAttribute(key);
            if (raw && !el.closest(skip)) el.setAttribute(key, translate(raw));
          } else targets.add(change.target);
        }
        for (const n of targets) {
          if (!n.isConnected) continue;
          let p = n.parentNode;
          while (p && !targets.has(p)) p = p.parentNode;
          if (!p) localize(n);
        }
      } finally { watch(); }
    });
    function watch() {
      observer.observe(document.body,{subtree:true,childList:true,characterData:true,attributeFilter:attrs});
    }
    function start() {
      if (typeof window.render === 'function') window.render();
      document.title = translate(document.title);
      localize(document.body);
      watch();
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',start,{once:true});
    else start();
  };
  const root = location.pathname.endsWith('/dist/quality.html') ? '../docs/' : './';
  pack.src = root + 'i18n/' + language + '.js?v=1';
  document.head.append(pack);
})();
