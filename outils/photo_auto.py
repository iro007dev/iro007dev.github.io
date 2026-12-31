"""Si la photo de profil GitHub a changé, refait les images du portfolio qui la contiennent.

Usage : python3 outils/photo_auto.py [image]   (sans image : télécharge celle de GitHub)
"""
import base64, io, re, sys, urllib.request
from pathlib import Path
from PIL import Image, ImageChops, ImageStat

URL = 'https://avatars.githubusercontent.com/u/320657140?s=460'
R = Path(__file__).resolve().parent.parent
PHOTO, PARTAGE, BANNIERE = R/'images/photo.webp', R/'images/partage.png', R/'readme/banniere.svg'

if len(sys.argv) > 1:
    brut = Path(sys.argv[1]).read_bytes()
else:
    brut = urllib.request.urlopen(URL, timeout=30).read()
im = Image.open(io.BytesIO(brut)).convert('RGBA')
fond = Image.new('RGBA', im.size, 'white')
fond.alpha_composite(im)
photo = fond.convert('RGB')
petite = photo.resize((400, 400), Image.LANCZOS)

# On compare les images, pas les fichiers : une simple recompression ne compte pas.
mini = lambda i: i.convert('RGB').resize((50, 50), Image.BOX)
ecart = max(ImageStat.Stat(ImageChops.difference(mini(petite), mini(Image.open(PHOTO)))).mean)
print(f'écart : {ecart:.2f}')
if ecart < 2:
    print('photo inchangée')
    sys.exit()

tampon = io.BytesIO()
petite.save(tampon, 'WEBP', quality=90)
donnees = tampon.getvalue()

# Bannière du profil : l'image est incluse dans le SVG.
svg, n = re.subn(r'data:image/webp;base64,[A-Za-z0-9+/=]+',
                 'data:image/webp;base64,' + base64.b64encode(donnees).decode(),
                 BANNIERE.read_text())
assert n == 1, f'{n} images dans la bannière'

# Image de partage : photo dans le cadre, puis la bulle remise par-dessus.
partage = Image.open(PARTAGE).convert('RGB')
bulle = partage.crop((730, 324, 1014, 407))
partage.paste(photo.resize((292, 292), Image.LANCZOS), (778, 73))
partage.paste(bulle, (730, 324))

PHOTO.write_bytes(donnees)
BANNIERE.write_text(svg)
partage.save(PARTAGE, optimize=True)
print('photo mise à jour')
