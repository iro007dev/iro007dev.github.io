import re,random,json,html,subprocess
D='/home/elvis/Projets/portfolio-otaku/'; B=D+'outils/otaku/'
src=subprocess.check_output(['git','-C',D,'show','363aa60:index.html'],text=True).replace('elvisali029-boop','iro007dev')
random.seed(7)
# lignes de force irrégulières
st=[];a=0
while a<356:
    a+=random.uniform(1.5,6.5); w=random.uniform(.25,1.5)
    st.append(f'transparent {a:.1f}deg,#14131a {a:.1f}deg {a+w:.1f}deg,transparent {a+w:.1f}deg'); a+=w
css=open(B+'style.css').read().replace('LIGNES','conic-gradient('+','.join(st)+')')
mots=re.search(r"const mots = (\[.*?\]);",src).group(1)
js=open(B+'script.js').read().replace('MOTS',mots)
SFX=dict(kitty='MIAOU !',estory='FLAP FLAP',zunga='CLING !',jimky='TAC TAC TAC',mangaka='SCRITCH',osselet='BOING !',kimy='DING DONG',apocalips='BOUM !',tokimy='TIC TAC',rice='TADAM !')
g=lambda p,s:(re.search(p,s,re.S) or [None,None])[1]
arts=re.findall(r'<article class="projet (\w+)[^>]*>(.*?)</article>',src,re.S)
assert len(arts)==10,len(arts)
out={};som=[]
for k,(c,x) in enumerate(arts):
    tag=g(r'<span class="tag[^>]*>(.*?)</span>',x); n,genre=tag.split(' · ',1)
    nom=g(r'<h3[^>]*>(.*?)</h3>',x); desc=g(r'</h3>\s*<p[^>]*>(.*?)</p>',x).replace('color:var(--accent);','')
    pts=g(r'<ul class="points[^>]*>(.*?)</ul>',x); ch=g(r'<div class="chiffres[^>]*>(.*?</div>)\s*</div>',x); pu=g(r'<div class="puces[^>]*>(.*?)</div>',x)
    btn=[re.sub(r' apparait| style="[^"]*"','',b) for b in re.findall(r'<a class="btn.*?</a>',x,re.S)]
    notes=re.findall(r'<p class="note[^>]*>(.*?)</p>',x,re.S)
    media=re.findall(r'<img[^>]*>|<video.*?</video>',x,re.S); fen=g(r'class="fenetre">(.*?)<',x) or nom
    tel=re.search(r'class="tel"[^>]*>\s*(<img[^>]*>)',x); ec=media[0]
    print(c,n,genre,nom,len(btn),len(notes),len(media),bool(tel))
    media=[m if 'loading=' in m or '<video' in m else m.replace('<img','<img loading="lazy"') for m in media]
    ec=media[0]; tel=media[1] if tel else None
    sfx=f'<button type="button" class="sfx" aria-label="Attraper le bruit : {SFX[c]}">'+''.join('&nbsp;' if l==' ' else f'<i style="--i:{i}" aria-hidden="true">{l}</i>' for i,l in enumerate(SFX[c]))+'</button>'
    idd=re.search(r'<article class="projet '+c+r'[^>]*id="([^"]+)"',src); idd=idd[1] if idd else c
    nb=lambda t:re.sub(r' (?=[:;?!»])|(?<=«) ','\u00a0',t)
    desc,pts,notes=nb(desc),nb(pts),[nb(q) for q in notes]
    if c=='rice': idd='mon-bureau'
    large=tel is None; inv=k%2==1
    scene=lambda cl,d:f'''<div class="case scene {cl}{' avec-tel' if tel else ''}" style="--d:{d}s">
          <div class="trame"></div><div class="force"></div>
          <div class="inclinable">
            <div class="ecran"><div class="barre" aria-hidden="true">{fen}</div>{ec}</div>
            {f'<div class="tel">{tel}</div>' if tel else ''}
          </div>
          {sfx}
        </div>'''
    tete=lambda cl,d:f'''<div class="case tete {cl}" style="--d:{d}s">
          <span class="tag">{n} · {genre}</span>
          <h3 class="infos-titre">{nom}</h3>
          <p>{desc}</p>
        </div>'''
    det=lambda cl,d:f'<div class="case details {cl}" style="--d:{d}s"><ul class="points">{pts}</ul></div>'
    fin=lambda cl,d:f'''<div class="case fin {cl}" style="--d:{d}s">
          <div class="chiffres">{ch}</div>
          <div class="puces">{pu}</div>
          {f'<div class="liens">{"".join(btn)}</div>' if btn else ''}
          {''.join(f'<p class="note">{q}</p>' for q in notes)}
        </div>'''
    if large: cs=[scene('c12',0),tete('gauche c6',0),det('droite c6',.1),fin('c12',0)]
    elif inv: cs=[scene('gauche contre c7',0),tete('droite contre c5',.12),det('gauche c6',0),fin('droite c6',.1)]
    else: cs=[tete('gauche c5',0),scene('droite c7',.12),det('gauche contre c6',0),fin('droite contre c6',.1)]
    pn=html.escape(nom); 
    out[c]=f'''      <article class="projet {c}{' large' if large else ''}" id="{idd}" data-n="{n}" data-nom="{pn}" data-cle="{'rice' if c=='rice' else nom.lower().replace(' ','-')}" data-genre="{html.escape(genre)}">
        '''+'\n        '.join(cs)+'\n      </article>'
    vue=g(r'poster="([^"]+)"',ec) or g(r'src="([^"]+)"',ec)
    som.append(f'        <li><a class="{c}" href="#{idd}" data-vue="{vue}"><span class="n" aria-hidden="true">Ch. {int(n)}</span><b>{nom}</b><span class="genre">{genre}</span></a></li>')
ap=g(r'<div class="apropos">\s*<div>(.*?)</div>',src).replace(' class="apparait"','')
ap=re.sub(r' style="--d:[^"]*"','',ap)
ct=re.findall(r'<div class="carte apparait"[^>]*>\s*(<svg.*?</svg>)\s*<h4>(.*?)</h4><p>(.*?)</p>',src,re.S); assert len(ct)==4
ct='\n'.join(f'          <div class="case" style="--d:{i*.1:.1f}s">{a}<h3>{b}</h3><p>{c}</p></div>' for i,(a,b,c) in enumerate(ct))
piste=g(r'<div class="piste">(.*?)</div>',src)
acts=re.sub(r' apparait| style="[^"]*"','',g(r'<section class="contact".*?(<div class="actions.*?</div>)',src))
hact=g(r'(<div class="actions">.*?</div>)',src)
infos={c:(g(r'id="([^"]+)"',out[c]),g(r'data-nom="([^"]+)"',out[c]),re.search(r'href="#[^"]+" data-vue="([^"]+)"',som[k])[1]) for k,(c,_) in enumerate(arts)}
vitrine='<div class="vitrine">'+''.join(f'<a class="{c}" style="--i:{i}" href="#{infos[c][0]}"><span class="vue"><img src="{infos[c][2]}" alt=""><b>{infos[c][1]}</b></span></a>' for i,c in enumerate(['apocalips','estory','osselet','kitty']))+'</div>'
body=f'''<body>
<nav aria-label="Navigation">
  <a class="logo" href="#haut"><img src="https://avatars.githubusercontent.com/u/320657140?s=400" onerror="this.onerror=null;this.src='images/photo.webp'" alt="" width="28" height="28">Iro007</a>
  <a href="#projets">Projets</a>
  <a href="#rice" class="cache">Rice</a>
  <a href="#apropos" class="cache">À propos</a>
  <a href="#contact">Contact</a>
  <div class="etat"><b class="chap" id="chapitre"></b><span id="score" title="Clique sur les bruits dans les cases">0/10 bruits</span><span class="cache">Goma <span id="heure"></span></span><button type="button" id="theme" aria-label="Changer entre le mode jour et le mode nuit">nuit</button></div>
  <div class="progress" id="progress"></div>
</nav>

<header class="hero" id="haut">
  <canvas id="lignes" aria-hidden="true"></canvas>
  <div class="wrap">
    <div>
      <div class="badge">Goma, RDC · Travaille à distance</div>
      <h1><span class="ligne"><span class="salut">Bonjour, je suis</span></span> <span class="ligne"><span class="nom">Iro<i>007</i></span></span></h1>
      <p class="intro">Développeur web et mobile. Messagerie, lecture, jeu vidéo, tontines : tourne la page, tout est dedans.</p>
      {hact}
    </div>
    <div class="portrait">
      <div class="cadre"><img src="https://avatars.githubusercontent.com/u/320657140?s=400" onerror="this.onerror=null;this.src='images/photo.webp'" alt="Photo de profil d'Iro007" width="400" height="400"></div>
      <div class="bulle"><span>Je construis <span id="tape"></span><span class="curseur"></span></span></div>
    </div>
  </div>
  {vitrine}
</header>

<div class="bandeau" aria-hidden="true"><div class="piste">{piste}</div></div>

<main>
  <section class="bloc" id="projets">
    <div class="wrap">
      <h2 class="titre">Au sommaire</h2>
      <p class="chapeau">Une messagerie, une place de marché, une plateforme de lecture, des tontines, un studio d'animation, un jeu vidéo, des widgets pour Linux et mon propre assistant IA.</p>
      <p class="chapeau"><b>Petit jeu :</b> un bruit se cache dans chaque chapitre. Clique sur les 10 pour débloquer le mode super.</p>
      <ol class="sommaire">
{chr(10).join(som)}
      </ol>

{chr(10).join(out[c] for c,_ in arts if c!='rice')}
    </div>
  </section>

  <section class="bloc" id="rice">
    <div class="wrap">
      <h2 class="titre">Mon bureau,<br>codé à la main.</h2>
{out['rice'].replace('<article class="projet','<article style="margin-top:84px" class="projet',1)}
    </div>
  </section>

  <section class="bloc" id="apropos">
    <div class="wrap">
      <h2 class="titre">Du code pensé<br>pour le terrain.</h2>
      <div class="apropos">
        <div>{ap}</div>
        <div class="yonkoma">
{ct}
        </div>
      </div>
      <div class="terminal">
        <div class="barre">iro007@goma</div>
        <div class="sortie" id="sortie" role="log" tabindex="0" aria-label="Sortie du terminal"></div>
        <form class="saisie" id="invite"><label for="champ">~ ❯</label><input id="champ" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="help" enterkeyhint="send"></form>
        <div class="raccourcis"><button type="button">help</button><button type="button">cat jimky</button><button type="button">open apocalips</button><button type="button">theme</button></div>
      </div>
    </div>
  </section>

  <section class="contact" id="contact">
    <div class="force" aria-hidden="true"></div>
    <div class="wrap">
      <div>
        <h2 class="titre">Un projet en tête ?<br><span>Parlons-en.</span></h2>
        <p>Une boutique en ligne, une messagerie, une appli, une idée : écris-moi, où que vous soyez.</p>
        {acts}
        <p class="coord">elvisali029@gmail.com &nbsp;·&nbsp; Discord : iro0070882</p>
      </div>
      <div class="suivre" aria-hidden="true">À suivre</div>
    </div>
  </section>
</main>

<footer><div class="wrap"><span>© 2026 Iro007</span><span>Basé à Goma · Travaille à distance</span></div></footer>
<div class="annonce" id="annonce" role="status"></div>
<div class="apercu" id="apercu" aria-hidden="true"><img alt="" src="images/kitty-ordi.webp" loading="lazy"></div>

<script>
{js}</script>
'''.replace("écris-moi, où que vous soyez","écrivez-moi, où que vous soyez")
head=src[:src.index('<link href="https://fonts.googleapis.com/css2?family=Shippori')].replace('content="#0b0b12"','content="#0f1118"')
head+='''<link href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=M+PLUS+1+Code:wght@500&family=Zen+Kaku+Gothic+New:wght@500;700&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
<script>
  document.documentElement.classList.add('js');
  try { if (localStorage.getItem('theme') === 'nuit') document.documentElement.classList.add('nuit'); } catch {}
</script>
'''
tail=src[src.index('  <!-- Statistiques visiteurs'):]
page=head+'<style>\n'+css+'</style>\n</head>\n'+body+'\n'+tail
# Tomiko (ch. 11) : ajoutée après le nouveau design, donc absente de 363aa60. Sa planche : tomiko-planche.html
def met(avant,apres):
    global page
    assert page.count(avant)==1,(page.count(avant),avant); page=page.replace(avant,apres)
MOT='COUCOU !'
sfx=f'<button type="button" class="sfx" aria-label="Attraper le bruit : {MOT}">'+''.join('&nbsp;' if l==' ' else f'<i style="--i:{i}" aria-hidden="true">{l}</i>' for i,l in enumerate(MOT))+'</button>'
i=page.index('</article>',page.index('id="mon-bureau"'))+len('</article>\n')
page=page[:i]+re.sub(r' (?=[:;?!»])|(?<=«) ','\u00a0',open(B+'tomiko.html').read()).replace('SFX',sfx)+page[i:]
i=page.index('</li>',page.index('<li><a class="rice"'))+len('</li>\n')
page=page[:i]+'        <li><a class="tomiko" href="#tomiko" data-vue="images/tomiko-assise.webp"><span class="n" aria-hidden="true">Ch. 11</span><b>Tomiko</b><span class="genre">Mascotte · IA · Linux</span></a></li>\n'+page[i:]
met('Clique sur les 10 pour','Clique sur les 12 pour')
met('0/10 bruits','0/12 bruits')
met('Et mon bureau Linux (Hyprland), codé à la main.','Mon bureau Linux (Hyprland), codé à la main. Et Tomiko, la mascotte qui y vit.')
met('et mon bureau Linux codé à la main.">','mon bureau Linux codé à la main, et Tomiko, sa mascotte.">')
# Hibiki (ch. 12), après Tomiko
MOT='DOUM TAC !'
sfx=f'<button type="button" class="sfx" aria-label="Attraper le bruit : {MOT}">'+''.join('&nbsp;' if l==' ' else f'<i style="--i:{i}" aria-hidden="true">{l}</i>' for i,l in enumerate(MOT))+'</button>'
i=page.index('</article>',page.index('id="tomiko"'))+len('</article>\n')
page=page[:i]+re.sub(r' (?=[:;?!»])|(?<=«) ','\u00a0',open(B+'hibiki.html').read()).replace('SFX',sfx)+page[i:]
i=page.index('</li>',page.index('<li><a class="tomiko"'))+len('</li>\n')
page=page[:i]+'        <li><a class="hibiki" href="#hibiki" data-vue="images/hibiki-ordi.webp"><span class="n" aria-hidden="true">Ch. 12</span><b>Hibiki</b><span class="genre">Musique · Linux</span></a></li>\n'+page[i:]
met("des widgets pour Linux et mon propre assistant IA.</p>","des widgets et un lecteur de musique pour Linux, et mon propre assistant IA.</p>")
i=page.index('    { "@type": "SoftwareApplication", "name": "Jimky"')
page=page[:i]+'    { "@type": "SoftwareApplication", "name": "Hibiki", "url": "https://github.com/iro007dev/hibiki", "applicationCategory": "MultimediaApplication", "operatingSystem": "Linux", "license": "https://www.gnu.org/licenses/gpl-3.0.html", "description": "Lecteur de musique hors ligne pour Linux, avec paroles synchronisées et un style de disque japonais et de manga. Logiciel libre.", "author": { "@type": "Person", "name": "Iro007" } },\n'+page[i:]
open(D+'index.html','w').write(page)
# contrôle : aucun mot des projets perdu
txt=lambda s:set(re.findall(r'\w+',html.unescape(re.sub(r'<(script|style).*?</\1>|<[^>]+>',' ',s,flags=re.S))))
print('mots absents :',sorted(txt(src)-txt(open(D+'index.html').read())))
