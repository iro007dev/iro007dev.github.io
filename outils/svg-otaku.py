"""Images animées du profil GitHub, au style du portfolio (encre sombre, trame, cases).
Usage : python3 outils/svg-otaku.py   (depuis n'importe où ; écrit dans readme/)
Police : Dela Gothic One (licence OFL), incorporée en version latine."""
import base64, html, math, pathlib, random
R = pathlib.Path(__file__).resolve().parent.parent; out = R / 'readme'
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
img = lambda n: 'data:image/webp;base64,' + b64(R / 'images' / n)
FONTE = "@font-face{font-family:D;src:url(data:font/ttf;base64," + b64(R / 'outils/dela-latin.ttf') + ") format('truetype')}"
SANS = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"; MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
ENCRE, ARDOISE, TRAIT, CLAIR, JAUNE, GRIS = '#0f1118', '#1b2030', '#39415a', '#e9e8e4', '#efcb45', '#b5b8c6'
e = html.escape
BASE = FONTE + f'''
.t{{font-family:D,'Arial Black',{SANS}}} .s{{font-family:{SANS}}} .m{{font-family:{MONO}}}
.in{{animation:in .7s cubic-bezier(.16,1,.3,1) both}} @keyframes in{{from{{opacity:0;transform:translateY(18px)}}}}
.trace{{animation:trace .7s steps(8) both}} @keyframes trace{{from{{opacity:0;transform:scale(1.6)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}'''
TRAME = '<pattern id="p" width="8" height="8" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="1.3" fill="#4a5473"/></pattern>'

def rayons(cx, cy, r0, r1, n, coul, graine=3, larg=.006):
    g = random.Random(graine); d = ''
    for i in range(n):
        a = (i + g.random() * .9) / n * 2 * math.pi; l = .001 + g.random() * larg; r = r0 + g.random() * (r1 - r0) * .4
        p = lambda ang, ray: f'{cx + math.cos(ang) * ray:.0f} {cy + math.sin(ang) * ray:.0f}'
        d += f'M{p(a, r)}L{p(a - l, r1)}L{p(a + l, r1)}Z'
    return f'<path class="trace" style="transform-origin:{cx}px {cy}px" d="{d}" fill="{coul}"/>'

def ecrire(nom, w, h, corps, style='', defs=''):
    (out / nom).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>{BASE}{style}</style><defs>{TRAME}<clipPath id="k"><rect width="{w}" height="{h}"/></clipPath>{defs}</defs><g clip-path="url(#k)">{corps}</g></svg>', encoding='utf-8')

def fond(w, h, coupe, cx, cy, r0):
    pan = f'M{coupe + h * .55:.0f} 0H{w}V{h}H{coupe}Z'
    return f'<rect width="{w}" height="{h}" fill="{ENCRE}"/><path d="{pan}" fill="{ARDOISE}"/><path d="{pan}" fill="url(#p)" opacity=".6"/>' + rayons(cx, cy, r0, 1300, 100, TRAIT)

# Bannière
mots = ['des messageries.', 'une place de marché.', 'un jeu vidéo.', 'des applis mobiles.']
cycle = ''.join(f'<text class="s mot" style="animation-delay:{i * 3}s" x="1002" y="330" text-anchor="middle" font-size="19" font-weight="700" fill="{ENCRE}">Je construis {e(m)}</text>' for i, m in enumerate(mots))
ecrire('banniere.svg', 1200, 380, fond(1200, 380, 660, 980, 170, 190) + f'''
<g class="in" style="animation-delay:.1s"><rect x="60" y="62" width="392" height="32" fill="{CLAIR}"/><text class="m" x="74" y="84" font-size="16" font-weight="600" fill="{ENCRE}">Développeur web et mobile · Goma, RDC</text></g>
<text class="t in" style="animation-delay:.2s" x="58" y="152" font-size="38" fill="#fff">Salut, je suis</text>
<text class="t in" style="animation-delay:.32s" x="54" y="288" font-size="136" letter-spacing="-4" fill="#fff">Iro<tspan fill="{JAUNE}">007</tspan></text>
<text class="s in" style="animation-delay:.45s" x="60" y="338" font-size="20" font-weight="600" fill="{GRIS}">Messagerie, lecture, jeu vidéo, tontines : douze projets à découvrir.</text>
<g class="photo"><rect x="853" y="33" width="254" height="254" fill="{CLAIR}"/><rect x="856" y="36" width="248" height="248" fill="{ENCRE}"/><image href="{img('photo.webp')}" x="860" y="40" width="240" height="240"/></g>
<g class="in" style="animation-delay:.9s"><rect x="826" y="296" width="352" height="54" fill="#fff" stroke="{ENCRE}" stroke-width="3"/>{cycle}</g>''',
'''.photo{transform-origin:980px 160px;animation:choc .5s cubic-bezier(.2,1.5,.4,1) .5s both}@keyframes choc{from{opacity:0;transform:scale(1.25)}}
.mot{opacity:0;animation:mot 12s infinite}@keyframes mot{0%{opacity:0}2%,23%{opacity:1}25%,100%{opacity:0}}@media (prefers-reduced-motion:reduce){.mot:first-of-type{opacity:1}}''')

# Cartes : une planche par projet
def carte(fichier, nom, tag, accent, bruit, lignes, puces, tel=True, ecran=None, cadrage='xMidYMin slice'):
    txt = ''.join(f'<text class="s" x="48" y="{246 + 31 * i}" font-size="20" font-weight="{700 if i == 0 else 400}" fill="{"#fff" if i == 0 else GRIS}">{e(l)}</text>' for i, l in enumerate(lignes))
    taille = 60 if len(nom) < 11 else 46
    ew = 500 if tel else 560; eh = round(ew * .625); ex = 612; ey = 62 + (330 - eh) // 2
    t = f'''<g class="tel"><rect x="1026" y="190" width="132" height="258" rx="16" fill="{ENCRE}"/><image href="{img(fichier + '-tel.webp')}" x="1031" y="195" width="122" height="248" preserveAspectRatio="xMidYMin slice" clip-path="url(#tl)"/></g>''' if tel else ''
    b = ''.join(f'<tspan>{e(c)}</tspan>' for c in bruit)
    ecrire(fichier + '.svg', 1200, 480, f'''<rect width="1200" height="480" fill="{ENCRE}"/>
<path d="M4 4H590L524 476H4Z" fill="#1a1922" stroke="{CLAIR}" stroke-width="4"/>
<path d="M604 4H1196V476H538Z" fill="{accent}"/><g clip-path="url(#pan)">{rayons(870, 240, 260, 900, 80, 'rgba(15,17,24,.45)', 5, .02)}</g><path d="M604 4H1196V476H538Z" fill="none" stroke="{CLAIR}" stroke-width="4"/>
<g class="in"><rect x="48" y="66" width="{len(tag) * 9.7 + 24:.0f}" height="30" fill="{accent}"/><text class="m" x="60" y="87" font-size="16" font-weight="600" fill="{ENCRE}">{e(tag)}</text>
<text class="t" x="45" y="178" font-size="{taille}" letter-spacing="-1" fill="#fff">{e(nom)}</text>{txt}
<text class="m" x="48" y="408" font-size="15" font-weight="600" fill="{CLAIR}">{e('   '.join(puces)).replace('   ', '&#160;&#160;&#160;')}</text></g>
<g class="ec"><rect x="{ex + 9}" y="{ey + 9}" width="{ew}" height="{eh + 24}" fill="{ENCRE}" opacity=".85"/><rect x="{ex}" y="{ey}" width="{ew}" height="{eh + 24}" fill="{ENCRE}"/><image href="{img(ecran or fichier + '-ordi.webp')}" x="{ex + 4}" y="{ey + 20}" width="{ew - 8}" height="{eh}" preserveAspectRatio="{cadrage}"/></g>{t}
<g class="br"><text class="t" x="1172" y="66" text-anchor="end" font-size="50" fill="#fff" stroke="{ENCRE}" stroke-width="9" stroke-linejoin="round" paint-order="stroke" transform="rotate(-3 1172 66)">{b}</text></g>''',
    '''.ec{transform-origin:860px 240px;animation:ec .55s cubic-bezier(.16,1,.3,1) .2s both}@keyframes ec{from{opacity:0;transform:scale(1.2) rotate(-3deg)}}
.tel{animation:tel .6s cubic-bezier(.2,1.5,.4,1) .5s both}@keyframes tel{from{opacity:0;transform:translateY(80px)}}
.br{transform-origin:1040px 50px;animation:br .4s cubic-bezier(.2,1.5,.4,1) .8s both,vit 5s ease-in-out 2s infinite}@keyframes br{from{opacity:0;transform:scale(2.4) rotate(-14deg)}}@keyframes vit{0%,86%,100%{transform:none}90%{transform:scale(1.1) rotate(-3deg)}94%{transform:scale(.97) rotate(2deg)}}''',
    '<clipPath id="pan"><path d="M604 4H1196V476H538Z"/></clipPath><clipPath id="tl"><rect x="1031" y="195" width="122" height="248" rx="12"/></clipPath>')

carte('kitty', 'Kitty', '01 · Messagerie', '#7b9cf0', 'MIAOU !', ['Écris. Appelle. Partage.', 'Appels vidéo, groupes, statuts de 24 h,', 'sondages, position, 72 stickers maison.', 'La confidentialité est tenue par la base.'], ['React', 'TypeScript', 'Realtime', 'LiveKit', 'Web Push'])
carte('estory', 'Estory', '02 · Lecture et publication', '#ff7f5a', 'FLAP FLAP', ['Lis. Publie. Sois prévenu.', 'Mangas, webtoons, BD africaines, romans.', 'En direct, notifications push même site', 'fermé, et une vraie appli Android.'], ['React', 'TypeScript', 'Realtime', 'Web Push', 'Android'])
carte('zunga', 'Zunga', '03 · Tontines · Code ouvert', '#c4e04a', 'CLING !', ['Cotise. Reçois. Sans disputes.', "L'ordre est tiré au sort, chaque paiement", 'est confirmé par celui qui reçoit et noté', 'dans un registre que rien ne peut effacer.'], ['React', 'TypeScript', 'Supabase', 'PL/pgSQL', 'PGlite'])
carte('jimky', 'Jimky', '04 · IA · Terminal', '#4cc4fa', 'TAC TAC TAC', ['Mon assistant IA, dans le terminal.', 'Il vérifie dans la doc avant de répondre,', 'teste son code et me demande avant', 'de toucher à mon PC.'], ['Python', 'API Gemini', 'Rich', 'Linux'], tel=False)
carte('mangaka', 'Young Mangaka', "05 · Projet d'école · PHP", '#ff6680', 'SCRITCH', ['Dessine. Publie. Fais-toi lire.', 'Les jeunes mangakas publient leurs pages,', 'les lecteurs les lisent, commentent et', 'gardent leurs favoris. Sans framework.'], ['PHP 8', 'MariaDB', 'PDO', 'HTML', 'CSS', 'JavaScript'])
carte('osselet', 'Osselet', '06 · Animation 2D', '#ff9a26', 'BOING !', ['Anime. Dessine. Exporte.', 'Des personnages à os qu’on plie à la souris,', 'de l’image par image par-dessus, et un', 'export vidéo fait sur l’appareil.'], ['React', 'TypeScript', 'Canvas 2D', 'WebCodecs'])
carte('kimy', 'Kimy', '07 · Place de marché', '#3fce96', 'DING DONG', ['Tout, tout près de vous.', 'Produits, services et locations. L’argent', 'attend la remise du colis. Kimy, l’assistante,', 'discute, cherche et suit vos commandes.'], ['React', 'TypeScript', 'Express', 'PostgreSQL', 'Web Push'])
carte('apocalips', 'APOCALIPS', '08 · Jeu vidéo', '#f5a842', 'BOUM !', ['An 2087. Le dernier soldat.', 'Plateforme et tir en 2D : 6 niveaux,', 'des cinématiques, 4 difficultés. Gratuit,', 'en français, jouable sans internet.'], ['Godot 4', 'GDScript', 'Android', 'WebAssembly'], ecran='apocalips-film.webp')
carte('tokimy', 'Tokimy', '09 · Logiciel libre · Linux', '#ff9478', 'TIC TAC', ['L’heure passe derrière le décor.', 'Horloges et widgets pour Hyprland, réglés', 'à la souris, aux couleurs du fond d’écran.', 'Projet communautaire avec atheon006.'], ['Quickshell', 'QML', 'Python', 'GPL-3.0'], tel=False)
carte('rice', 'Mon bureau', '10 · Rice Linux · Hyprland', '#ee73b0', 'TADAM !', ['Mon bureau, codé à la main.', 'Widgets QML : météo, tâches, paroles,', "agenda, système, GitHub. Couleurs du fond", "d'écran, texte lisible sur 151 fonds."], ['Hyprland', 'Quickshell', 'QML', 'Lua', 'Python'], tel=False)
carte('tomiko', 'Tomiko', '11 · Mascotte · IA · Linux', '#b7a0f6', 'COUCOU !', ['La mascotte qui vit sur mon bureau.', 'Otaku, taquine, un peu râleuse. Elle', 'grimpe sur l’horloge, discute, danse', 'en rythme et commente mes animes.'], ['Quickshell', 'QML', 'Python', 'API Gemini', 'Whisper'], tel=False, ecran='tomiko-assise.webp', cadrage='xMidYMid meet')
carte('hibiki', 'Hibiki', '12 · Musique · Linux', '#74d2cf', 'DOUM TAC !', ['Ta musique, même sans internet.', 'Paroles synchronisées, vinyle qui tourne,', 'couleurs tirées du fond, compteur', 'd’écoutes. Style disque japonais et manga.'], ['Python', 'PyQt6', 'QML', 'SQLite', 'GPL-3.0'], tel=False)

# Bande des technologies
techs = ['React', 'TypeScript', 'Flutter', 'Supabase', 'PostgreSQL', 'PostGIS', 'Vite', 'MapLibre', 'LiveKit', 'Web Push', 'Capacitor', 'Vercel', 'Android', 'Hyprland']
x, it = 0, ''
for t in techs * 2: it += f'<text class="t" x="{x}" y="42" font-size="21" fill="{ENCRE}">{t}</text>'; x += len(t) * 16 + 52
ecrire('technos.svg', 1200, 64, f'<rect width="1200" height="64" fill="{CLAIR}"/><g class="pi">{it}</g>', f'.pi{{animation:pi 32s linear infinite}}@keyframes pi{{to{{transform:translateX(-{x // 2}px)}}}}')

# Titres de section
for f, n, mot, sous in [('apropos', '01', 'À propos', 'qui je suis, ce que je construis'), ('projets', '02', 'Projets', 'mes applis et mon bureau'), ('stack', '03', 'Stack', 'les outils de tous les jours'), ('chiffres', '04', 'En chiffres', 'ce qui tourne déjà'), ('contact', '05', 'Contact', 'on construit ensemble ?')]:
    ecrire(f'titre-{f}.svg', 1200, 104, f'<rect width="1200" height="104" fill="{ENCRE}"/><path d="M760 0H1200V104H703Z" fill="{ARDOISE}"/><path d="M760 0H1200V104H703Z" fill="url(#p)" opacity=".6"/><path d="M0 0H124L67 104H0Z" fill="{JAUNE}"/><text class="t" x="22" y="64" font-size="32" fill="{ENCRE}">{n}</text><text class="t in" x="140" y="69" font-size="46" letter-spacing="-1" fill="#fff">{e(mot)}</text><text class="s in" style="animation-delay:.2s" x="1172" y="60" text-anchor="end" font-size="19" font-weight="600" fill="{CLAIR}">{e(sous)}</text>')

# Terminal
lignes = [('cmd', 'whoami'), ('out', 'Iro007. Développeur web et mobile, basé à Goma (RDC).'), ('cmd', 'cat mission.txt'), ('out', 'Des applis qui tiennent le terrain : réseau qui coupe,'), ('out', 'téléphones modestes, paiement par mobile money.'),
          ('cmd', 'ls projets/'), ('dir', 'Kitty/  Estory/  Zunga/  Jimky/  Mangaka/'), ('dir', 'Osselet/  Kimy/  Apocalips/  Tokimy/  Rice/  Tomiko/  Hibiki/'), ('cmd', 'cat setup.txt'), ('out', 'CachyOS · Hyprland · widgets QML maison (Quickshell)'),
          ('cmd', 'cat stack.txt'), ('out', 'Flutter · React · TypeScript · Supabase · PostgreSQL · LiveKit'), ('cmd', 'echo $STATUT'), ('ok', "Ouvert aux collaborations. Toujours en train d'apprendre.")]
y, t, c = 88, .4, ''
inv = f'<tspan fill="{JAUNE}">~ ❯ </tspan>'
for i, (g, l) in enumerate(lignes):
    c += f'<text class="m ap" style="animation-delay:{t:.2f}s" x="36" y="{y}" font-size="19" xml:space="preserve" fill="{dict(cmd="#fff", out=GRIS, dir="#7b9cf0", ok="#3fce96")[g]}" font-weight="{400 if g == "out" else 700}">{inv if g == "cmd" else ""}{e(l)}</text>'
    t += .5 if g == 'cmd' else .25
    y += 30 + (12 if g != 'cmd' and i + 1 < len(lignes) and lignes[i + 1][0] == 'cmd' else 0)
y += 12
c += f'<g class="ap" style="animation-delay:{t:.2f}s"><text class="m" x="36" y="{y}" font-size="19" font-weight="700">{inv}</text><rect class="cu" x="86" y="{y - 17}" width="11" height="22" fill="{JAUNE}"/></g>'
h = y + 34
ecrire('terminal.svg', 1200, h, f'<rect x="2" y="2" width="1196" height="{h - 4}" fill="{ENCRE}" stroke="{CLAIR}" stroke-width="4"/><path d="M4 44H1196" stroke="{TRAIT}"/><text class="m" x="24" y="29" font-size="15" fill="{GRIS}">iro007@goma</text>{c}',
       '.ap{animation:ap .01s both}@keyframes ap{from{opacity:0}}.cu{animation:cu 1s steps(1) infinite}@keyframes cu{50%{opacity:0}}')

# Chiffres
c = ''
for i, (n, l, d, k) in enumerate([('5', 'applis en ligne', 'dont Kitty, Kimy et Estory', '#ff7f5a'), ('600+', 'tests de base de données', 'chaque règle vérifiée', '#7b9cf0'), ('18', 'quartiers de Goma', 'dessinés sur la carte', JAUNE), ('72', 'stickers originaux', 'dessinés pour Kitty', '#3fce96')]):
    x = i * 294; g, dr = (0 if i == 0 else 36), (0 if i == 3 else 36); p = f'M{x + g + 2} 2H{x + 316 - (0 if i < 3 else 0)}L{x + 316 - dr} 214H{x + 2}Z'
    c += f'<g class="in" style="animation-delay:{i * .12:.2f}s"><path d="{p}" fill="{ENCRE}" stroke="{CLAIR}" stroke-width="4"/><text class="t" x="{x + 46}" y="100" font-size="58" fill="{k}">{n}</text><text class="s" x="{x + 42}" y="144" font-size="18" font-weight="700" fill="#fff">{l}</text><text class="s" x="{x + 38}" y="172" font-size="16" fill="{GRIS}">{d}</text></g>'
ecrire('chiffres.svg', 1200, 216, c)

# Contact
ecrire('contact.svg', 1200, 300, fond(1200, 300, 700, 1000, 150, 200) + f'''<text class="t in" x="58" y="112" font-size="58" letter-spacing="-1" fill="#fff">Un projet en tête ?</text><text class="t in" style="animation-delay:.12s" x="58" y="180" font-size="58" letter-spacing="-1" fill="{JAUNE}">Parlons-en.</text>
<text class="s in" style="animation-delay:.24s" x="60" y="222" font-size="20" font-weight="600" fill="{GRIS}">Une boutique en ligne, une appli, une idée pour Goma.</text>
<g class="in" style="animation-delay:.5s"><rect x="896" y="118" width="216" height="64" fill="{JAUNE}"/><text class="s" x="926" y="157" font-size="21" font-weight="700" fill="{ENCRE}">M'écrire</text><path class="fl" d="M1044 150h26m-10-10 10 10-10 10" stroke="{ENCRE}" stroke-width="3" fill="none"/></g>''', '.fl{animation:fl 1.4s ease-in-out infinite}@keyframes fl{50%{transform:translateX(7px)}}')
print({p.name: p.stat().st_size // 1024 for p in out.glob('*.svg')})
