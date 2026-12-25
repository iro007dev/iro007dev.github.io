(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const calme = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const souris = matchMedia('(hover: hover)').matches;

  // Films : lecture seulement quand ils sont à l'écran
  $$('video.film').forEach(v => {
    if (calme) { v.removeAttribute('autoplay'); v.pause(); v.controls = true; return; }
    new IntersectionObserver(([e]) => { if (e.isIntersecting) v.play().catch(() => {}); else v.pause(); }, { threshold: .2 }).observe(v);
  });

  // Discord : copier le pseudo
  $$('.btn.discord').forEach(b => {
    const texte = b.innerHTML;
    b.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(b.dataset.pseudo); b.textContent = 'Pseudo copié'; }
      catch { b.textContent = b.dataset.pseudo; }
      setTimeout(() => { b.innerHTML = texte; }, 1800);
    });
  });

  // Jour / nuit
  const theme = () => {
    const n = document.documentElement.classList.toggle('nuit');
    try { localStorage.setItem('theme', n ? 'nuit' : 'jour'); } catch {}
    $('#theme').textContent = n ? 'jour' : 'nuit';
    return n;
  };
  if (document.documentElement.classList.contains('nuit')) $('#theme').textContent = 'jour';
  $('#theme').addEventListener('click', theme);

  // Heure de Goma dans la barre
  const heure = () => { $('#heure').textContent = new Intl.DateTimeFormat('fr-FR', { hour: '2-digit', minute: '2-digit', timeZone: 'Africa/Lubumbashi' }).format(new Date()); };
  heure(); setInterval(heure, 15000);

  // Bulle : texte qui s'écrit
  const mots = MOTS;
  const cible = $('#tape');
  if (calme) cible.textContent = mots[0];
  else {
    let m = 0, i = 0, efface = false;
    const pas = () => {
      const mot = mots[m];
      i += efface ? -1 : 1;
      cible.textContent = mot.slice(0, i);
      let attente = efface ? 25 : 60;
      if (!efface && i === mot.length) { efface = true; attente = 1900; }
      else if (efface && i === 0) { efface = false; m = (m + 1) % mots.length; attente = 250; }
      setTimeout(pas, attente);
    };
    setTimeout(pas, 1500);
  }

  // Compteurs (la valeur finale est déjà dans la page)
  const compte = el => {
    if (calme) return;
    const fin = +el.dataset.compte, plus = 'plus' in el.dataset ? '+' : '', t0 = performance.now();
    const tic = t => {
      const p = Math.min(1, Math.max(0, (t - t0) / 1200));
      el.textContent = Math.round(fin * (1 - (1 - p) ** 4)) + (p === 1 ? plus : '');
      if (p < 1) requestAnimationFrame(tic);
    };
    requestAnimationFrame(tic);
  };

  // Les cases s'ouvrent quand on arrive dessus
  const obs = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('vu');
    $$('[data-compte]', e.target).forEach(compte);
    obs.unobserve(e.target);
  }), { threshold: .18 });
  $$('.case').forEach(c => obs.observe(c));

  // Lignes de force de la couverture : dessinées à 12 images par seconde, comme un anime.
  // Elles s'agitent à l'ouverture, au défilement et au survol de la photo, puis se figent.
  const toile = $('#lignes'), ctx = toile.getContext('2d'), cadre = $('.portrait .cadre');
  let energie = 1, dernier = 0, boucle = false, visible = true;
  const rayons = Array.from({ length: 120 }, (_, i) => ({ a: (i + Math.random() * .9) / 120 * Math.PI * 2, l: .0012 + Math.random() * .006, r: Math.random() }));
  const dessine = () => {
    const L = toile.clientWidth, H = toile.clientHeight, d = Math.min(devicePixelRatio || 1, 2);
    if (toile.width !== Math.round(L * d) || toile.height !== Math.round(H * d)) { toile.width = Math.round(L * d); toile.height = Math.round(H * d); }
    ctx.setTransform(d, 0, 0, d, 0, 0); ctx.clearRect(0, 0, L, H);
    const b = cadre.parentElement.getBoundingClientRect(), t = toile.getBoundingClientRect();
    const x = b.left - t.left + b.width / 2, y = b.top - t.top + b.width / 2, R = Math.hypot(L, H), base = b.width * .66;
    ctx.fillStyle = document.documentElement.classList.contains('super') ? '#d9695f' : '#39415a';
    rayons.forEach(k => {
      const jeu = (Math.random() - .5) * energie, a = k.a + jeu * .05, r = base + k.r * R * .3 - energie * k.r * R * .16 + jeu * 60, l = k.l * (1 + energie * 1.4);
      ctx.beginPath(); ctx.moveTo(x + Math.cos(a) * r, y + Math.sin(a) * r);
      ctx.lineTo(x + Math.cos(a - l) * R, y + Math.sin(a - l) * R); ctx.lineTo(x + Math.cos(a + l) * R, y + Math.sin(a + l) * R); ctx.fill();
    });
  };
  const anime = t => {
    if (t - dernier > 83) { dernier = t; energie *= .86; if (energie < .02) energie = 0; if (visible) dessine(); }
    if (energie) requestAnimationFrame(anime); else boucle = false;
  };
  const agite = e => { if (calme || !visible) return; energie = Math.min(1, Math.max(energie, e)); if (!boucle) { boucle = true; requestAnimationFrame(anime); } };
  if (calme) energie = 0;
  dessine(); agite(1);
  addEventListener('resize', dessine);
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; }).observe(toile);
  cadre.addEventListener('pointerenter', () => agite(.9));

  // Barre : progression, lien actif, chapitre en cours
  const barre = $('#progress'), chap = $('#chapitre'), chapitres = $$('.projet');
  const liens = $$('nav a[href^="#"]:not(.logo)'), sections = liens.map(a => $(a.getAttribute('href')));
  let avant = scrollY, attend = false;
  const defile = () => {
    attend = false;
    const h = document.documentElement, v = Math.abs(scrollY - avant); avant = scrollY;
    if (v > 3) agite(Math.min(.6, v / 90));
    barre.style.transform = `scaleX(${h.scrollTop / (h.scrollHeight - h.clientHeight || 1)})`;
    let actif = -1; sections.forEach((s, k) => { if (s.getBoundingClientRect().top < innerHeight * .4) actif = k; });
    liens.forEach((a, k) => a.classList.toggle('on', k === actif));
    const c = chapitres.find(p => { const r = p.getBoundingClientRect(); return r.top < innerHeight * .5 && r.bottom > innerHeight * .5; });
    chap.textContent = c ? `Ch. ${+c.dataset.n} ${c.dataset.nom}` : '';
  };
  addEventListener('scroll', () => { if (!attend) { attend = true; requestAnimationFrame(defile); } }, { passive: true });
  defile();

  // Clavier : j / k pour passer d'un chapitre à l'autre
  addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey || e.target.closest('input, textarea') || !'jk'.includes(e.key)) return;
    const hauts = chapitres.map(c => c.getBoundingClientRect().top - 90);
    const i = e.key === 'j' ? hauts.findIndex(t => t > 10) : hauts.findLastIndex(t => t < -10);
    if (i >= 0) scrollBy({ top: hauts[i], behavior: calme ? 'auto' : 'smooth' });
  });

  // ─── Jeu : attraper les 10 bruits ───
  const eclats = (x, y, n = 14) => {
    if (calme) return;
    const tons = ['#efcb45', '#cf3a32', '#e9e8e4', '#7f8bb0'];
    for (let i = 0; i < n; i++) {
      const e = document.createElement('i'); e.className = 'eclat'; e.style.background = tons[i % tons.length]; document.body.append(e);
      const a = Math.random() * Math.PI * 2, d = 70 + Math.random() * 170, t = .5 + Math.random();
      e.animate([{ transform: `translate(${x - 13}px,${y - 13}px) scale(0)` }, { transform: `translate(${x - 13 + Math.cos(a) * d}px,${y - 13 + Math.sin(a) * d}px) rotate(${a * 80}deg) scale(${t})`, offset: .55 }, { transform: `translate(${x - 13 + Math.cos(a) * d * 1.15}px,${y + Math.sin(a) * d * 1.15 + 70}px) rotate(${a * 140}deg) scale(0)` }],
        { duration: 750, easing: 'cubic-bezier(.16,1,.3,1)' }).finished.finally(() => e.remove());
    }
  };
  const rejoue = (el, c) => { el.classList.remove(c); void el.offsetWidth; el.classList.add(c); };
  const boite = $('#annonce'); let minuterie;
  const annonce = t => { boite.textContent = t; boite.classList.add('la'); clearTimeout(minuterie); minuterie = setTimeout(() => boite.classList.remove('la'), 4200); };
  const bruits = $$('.sfx'), score = $('#score');
  const superMode = () => {
    const oui = document.documentElement.classList.toggle('super');
    if (oui) for (let i = 0; i < 6; i++) setTimeout(() => eclats(Math.random() * innerWidth, Math.random() * innerHeight, 12), i * 130);
    dessine(); agite(1); return oui;
  };
  bruits.forEach(b => b.addEventListener('click', () => {
    const r = b.getBoundingClientRect(), neuf = !b.classList.contains('pris');
    rejoue(b, 'joue'); eclats(r.left + r.width / 2, r.top + r.height / 2);
    if (b.closest('.apocalips')) rejoue($('main'), 'secoue');
    if (!neuf) return;
    b.classList.add('pris');
    const n = $$('.sfx.pris').length; score.textContent = `${n}/${bruits.length} bruits`;
    if (n === 1) annonce(`Premier bruit attrapé ! Il en reste ${bruits.length - 1}, un par chapitre.`);
    if (n === bruits.length) { if (!document.documentElement.classList.contains('super')) superMode(); annonce('Les 10 bruits ! Mode super débloqué : remonte voir la couverture.'); }
  }));
  // Clic sur la photo : un cri de BD au hasard
  const cris = ['POW !', 'BAM !', 'WOUSH !', 'HÉ HÉ !', 'ÇA CHATOUILLE !', 'ENCORE !']; let cri = 0;
  cadre.addEventListener('click', e => {
    agite(1); eclats(e.clientX, e.clientY, 10); rejoue(cadre.parentElement, 'secoue');
    const s = document.createElement('span'); s.className = 'cri'; s.textContent = cris[cri++ % cris.length]; document.body.append(s);
    s.style.left = Math.max(8, Math.min(e.clientX - s.offsetWidth / 2, innerWidth - s.offsetWidth - 8)) + 'px'; s.style.top = e.clientY - 80 + 'px';
    if (calme) return setTimeout(() => s.remove(), 900);
    s.animate([{ transform: 'scale(0) rotate(-25deg)' }, { transform: 'scale(1.15) rotate(6deg)', offset: .25 }, { transform: 'scale(1) rotate(-5deg)', offset: .7 }, { transform: 'translateY(-50px) scale(.8)', opacity: 0 }], { duration: 1000 }).finished.finally(() => s.remove());
  });

  // Terminal
  const sortie = $('#sortie'), champ = $('#champ');
  const projets = chapitres.map(c => ({ nom: c.dataset.nom, cle: c.dataset.cle, genre: c.dataset.genre, resume: $('.tete p', c).textContent.trim(), noeud: c }));
  const ecrit = (t, c) => { const l = document.createElement('div'); l.textContent = t; if (c) l.className = c; sortie.append(l); sortie.scrollTop = sortie.scrollHeight; };
  const trouve = n => projets.find(p => p.cle === n || p.nom.toLowerCase() === n);
  const va = el => el.scrollIntoView({ behavior: calme ? 'auto' : 'smooth', block: 'start' });
  const commandes = {
    help: () => ecrit('ls              les chapitres\ncat <projet>    le résumé\nopen <projet>   aller au chapitre\nwhoami          qui je suis\ncontact         me joindre\ntheme           jour ou nuit\nboum            à tes risques\nsuper           mode super\nclear           effacer'),
    ls: () => ecrit(projets.map(p => p.cle.padEnd(16) + p.genre).join('\n')),
    cat: a => { const p = trouve(a); p ? ecrit(p.resume) : ecrit(a ? `cat: ${a} : aucun chapitre de ce nom. Tape ls.` : 'cat: indique un projet, par exemple cat kitty', 'err'); },
    open: a => { const p = trouve(a); if (!p) return ecrit(a ? `open: ${a} : aucun chapitre de ce nom. Tape ls.` : 'open: indique un projet, par exemple open kitty', 'err'); ecrit(`Ouverture de ${p.nom}…`); champ.blur(); va(p.noeud); },
    whoami: () => ecrit('Iro007, développeur web et mobile à Goma (RDC). Travaille à distance.\nFlutter, React, Supabase. Bureau : CachyOS + Hyprland.'),
    contact: () => ecrit('elvisali029@gmail.com\nDiscord : iro0070882\ngithub.com/elvisali029-boop'),
    theme: () => ecrit(theme() ? 'Mode nuit.' : 'Mode jour.'),
    boum: () => { rejoue($('.terminal'), 'secoue'); eclats(innerWidth / 2, innerHeight / 2, 24); ecrit('BOUM ! Rien de cassé, promis.'); },
    super: () => ecrit(superMode() ? 'Mode super activé.' : 'Retour au calme.'),
    clear: () => sortie.replaceChildren(),
    sudo: () => ecrit('Refusé. Même Jimky n\'a pas droit à sudo.', 'err'),
  };
  const historique = []; let rang = 0;
  const lance = brut => {
    const l = brut.trim(); if (!l) return;
    historique.push(l); rang = historique.length;
    ecrit('❯ ' + l, 'cmd');
    const [c, ...r] = l.toLowerCase().split(/\s+/);
    Object.hasOwn(commandes, c) ? commandes[c](r.join(' ')) : ecrit(`${c} : commande inconnue. Tape help.`, 'err');
  };
  $('#invite').addEventListener('submit', e => { e.preventDefault(); lance(champ.value); champ.value = ''; });
  champ.addEventListener('keydown', e => {
    if (e.key === 'ArrowUp' && rang > 0) { champ.value = historique[--rang]; e.preventDefault(); }
    if (e.key === 'ArrowDown') { rang = Math.min(historique.length, rang + 1); champ.value = historique[rang] ?? ''; e.preventDefault(); }
  });
  $$('.raccourcis button').forEach(b => b.addEventListener('click', () => lance(b.textContent)));
  lance('whoami'); lance('ls');

  if (calme || !souris) return;

  // Aperçu qui suit la souris dans le sommaire
  const apercu = $('#apercu'), vue = $('img', apercu);
  let ax = 0, ay = 0, bx = 0, by = 0, la = false;
  const suit = () => { ax += (bx - ax) * .16; ay += (by - ay) * .16; apercu.style.transform = `translate(${ax}px,${ay}px) rotate(${Math.max(-8, Math.min(8, (bx - ax) * .06))}deg)`; if (la) requestAnimationFrame(suit); };
  const vise = e => { bx = Math.min(e.clientX + 26, innerWidth - 350); by = Math.min(Math.max(e.clientY - 110, 56), innerHeight - 225); };
  $$('.sommaire a').forEach(a => a.addEventListener('pointerenter', e => { vue.src = a.dataset.vue; vise(e); if (!la) { la = true; ax = bx; ay = by; requestAnimationFrame(suit); } apercu.classList.add('la'); }));
  $('.sommaire').addEventListener('pointermove', vise);
  $('.sommaire').addEventListener('pointerleave', () => { la = false; apercu.classList.remove('la'); });

  // Captures inclinées sous la souris
  $$('.scene').forEach(s => {
    const b = $('.inclinable', s);
    s.addEventListener('pointermove', e => { const r = s.getBoundingClientRect(); b.style.transform = `rotateY(${((e.clientX - r.left) / r.width - .5) * 9}deg) rotateX(${-((e.clientY - r.top) / r.height - .5) * 7}deg)`; });
    s.addEventListener('pointerleave', () => { b.style.transform = ''; });
  });
})();
