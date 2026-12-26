from pathlib import Path
import base64, os, subprocess, zipfile

ROOT=Path.cwd()
ASSET_DIR=ROOT/'tools/assets/shreya_cinematic'
RES=ROOT/'android-project/app/src/main/res/drawable-nodpi'
JAVA=ROOT/'android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java'
ASSET_DIR.mkdir(parents=True, exist_ok=True)
RES.mkdir(parents=True, exist_ok=True)

# Bootstrap once from the generated five-scene artwork. The checked-in assets
# make every later build deterministic and independent of this temporary URL.
if not (ASSET_DIR/'scene_0.jpg').exists():
    encoded=(ASSET_DIR/'scenes.zip.b64').read_text().strip()
    archive=ASSET_DIR/'scenes.zip'
    archive.write_bytes(base64.b64decode(encoded))
    with zipfile.ZipFile(archive) as z:
        z.extractall(ASSET_DIR)

for i in range(5):
    source=ASSET_DIR/f'scene_{i}.jpg'
    if not source.exists() or source.stat().st_size<2000:
        raise SystemExit(f'Missing or invalid cinematic scene {i}')
    (RES/f'cadence_cinematic_scene_{i}.jpg').write_bytes(source.read_bytes())

s=JAVA.read_text()
for i in range(6):
    s=s.replace(f'R.drawable.cadence_pixel_scene_{i}',f'R.drawable.cadence_cinematic_scene_{i}')
# The opening beat is the rainy rooftop. The five chapters use their own
# bedroom, balcony, rooftop, library and sunset environments.
s=s.replace('bg.setImageResource(R.drawable.cadence_cinematic_scene_0);bg.setAlpha(.96f);',
            'bg.setImageResource(R.drawable.cadence_cinematic_scene_2);bg.setAlpha(.96f);')
# Preserve the helper declaration; change only its call sites.
helper='private android.widget.FrameLayout shreyaPixelAvatarFrame('
s=s.replace(helper,'private android.widget.FrameLayout __KEEP_PIXEL_HELPER__(')
s=s.replace('shreyaPixelAvatarFrame(', 'shreyaAvatarFrame(')
s=s.replace('private android.widget.FrameLayout __KEEP_PIXEL_HELPER__(',helper)
s=s.replace('shreyaAvatarFrame(mood[step],68,76)','shreyaAvatarFrame(mood[step],142,158)')
s=s.replace('new FrameLayout.LayoutParams(dp(68),dp(76),Gravity.LEFT|Gravity.TOP)','new FrameLayout.LayoutParams(dp(142),dp(158),Gravity.LEFT|Gravity.TOP)')
s=s.replace('shreyaAvatarFrame(moods[scene[0]],76,84)','shreyaAvatarFrame(moods[scene[0]],148,166)')
s=s.replace('shreyaAvatarFrame(mood[step],68,76)','shreyaAvatarFrame(mood[step],142,158)')
s=s.replace('shreyaAvatarFrame(moods[scene[0]],76,84)','shreyaAvatarFrame(moods[scene[0]],148,166)')
s=s.replace('new FrameLayout.LayoutParams(dp(76),dp(84),Gravity.LEFT|Gravity.BOTTOM)',
            'new FrameLayout.LayoutParams(dp(148),dp(166),Gravity.LEFT|Gravity.BOTTOM)')
s=s.replace('actorLp.leftMargin=dp(12);actorLp.bottomMargin=dp(118);',
            'actorLp.leftMargin=dp(8);actorLp.bottomMargin=dp(104);')
s=s.replace('if(pixelated&&frameDrawable instanceof android.graphics.drawable.BitmapDrawable)((android.graphics.drawable.BitmapDrawable)frameDrawable).setFilterBitmap(false);',
            'if(frameDrawable instanceof android.graphics.drawable.BitmapDrawable)((android.graphics.drawable.BitmapDrawable)frameDrawable).setFilterBitmap(true);')
JAVA.write_text(s)

if s.count('shreyaPixelAvatarFrame(') != 1:
    raise SystemExit('Unexpected pixel helper references remain')
if 'R.drawable.cadence_pixel_scene_0' in s:
    raise SystemExit('The low-resolution pixel scene is still referenced')
print('Cinematic art installed: five detailed 600x900 scenes; original Shreya artwork retained at full resolution.')

# Persist the generated artwork in the redesign branch for repeatable builds.
subprocess.run(['git','add','tools/assets/shreya_cinematic'],check=True)
if subprocess.run(['git','diff','--cached','--quiet']).returncode != 0:
    subprocess.run(['git','config','user.name','github-actions[bot]'],check=True)
    subprocess.run(['git','config','user.email','41898282+github-actions[bot]@users.noreply.github.com'],check=True)
    subprocess.run(['git','commit','-m','Add detailed Shreya cinematic environments [skip ci]'],check=True)
    subprocess.run(['git','push','origin',f"HEAD:{os.environ['GITHUB_REF_NAME']}"],check=True)
