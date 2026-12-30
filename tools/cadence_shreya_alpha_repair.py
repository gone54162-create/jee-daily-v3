from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

asset = Path("app/src/main/res/drawable-nodpi/shreya_companion.png")
if not asset.exists():
    raise SystemExit(f"Shreya source artwork not found: {asset}")

image = Image.open(asset).convert("RGBA")
rgba = np.asarray(image)
rgb, old_alpha = rgba[:, :, :3], rgba[:, :, 3]
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
hue, saturation, value = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

# The supplied PNG contains a checkerboard matte and a damaged alpha channel.
# Rebuild the silhouette from the original purple artwork; do not redraw the mascot.
labels = np.full(old_alpha.shape, cv2.GC_PR_BGD, np.uint8)
purple = (hue >= 115) & (hue <= 175) & (saturation > 45) & (value > 35)
labels[purple] = cv2.GC_FGD
labels[old_alpha > 80] = cv2.GC_PR_FGD
labels[(old_alpha == 0) & (saturation < 45)] = cv2.GC_BGD
labels[:3, :] = labels[-3:, :] = labels[:, :3] = labels[:, -3:] = cv2.GC_BGD

background_model = np.zeros((1, 65), np.float64)
foreground_model = np.zeros((1, 65), np.float64)
bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
cv2.grabCut(bgr, labels, None, background_model, foreground_model, 8, cv2.GC_INIT_WITH_MASK)
mask = ((labels == cv2.GC_FGD) | (labels == cv2.GC_PR_FGD)).astype(np.uint8)

# Keep only the mascot, discard disconnected checkerboard flecks.
count, components, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
if count <= 1:
    raise SystemExit("Could not recover Shreya's silhouette")
mask = (components == (1 + np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)

# Remove neutral checkerboard pixels connected to the image edge, retaining
# enclosed white eye highlights and other facial details.
neutral = ((saturation < 65) & (value > 35)).astype(np.uint8)
_, neutral_labels, _, _ = cv2.connectedComponentsWithStats(neutral, 8)
border_labels = np.unique(np.concatenate((
    neutral_labels[0, :], neutral_labels[-1, :],
    neutral_labels[:, 0], neutral_labels[:, -1]
)))
exterior_matte = np.isin(neutral_labels, border_labels) & (neutral > 0)
mask[exterior_matte] = 0

mask = cv2.morphologyEx(
    mask, cv2.MORPH_CLOSE,
    cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
)
new_alpha = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 0.65)
new_alpha = np.clip(new_alpha * 255, 0, 255).astype(np.uint8)

# Extend foreground colour beneath translucent edges to prevent grey halos.
core = new_alpha > 245
if not core.any():
    raise SystemExit("Recovered Shreya alpha mask is empty")
_, nearest_indices = ndimage.distance_transform_edt(~core, return_indices=True)
nearest_rgb = rgb[nearest_indices[0], nearest_indices[1]]
clean_rgb = rgb.copy()
edge = (new_alpha > 0) & (new_alpha < 245)
clean_rgb[edge] = nearest_rgb[edge]

repaired = Image.fromarray(np.dstack((clean_rgb, new_alpha)), "RGBA")
repaired = repaired.resize((1110, 1152), Image.Resampling.LANCZOS)
repaired.save(asset, optimize=True)

# Guard against accidentally shipping the old broken low-resolution image.
check = Image.open(asset).convert("RGBA")
alpha = np.asarray(check)[:, :, 3]
if check.size != (1110, 1152) or int((alpha == 0).sum()) < 1000:
    raise SystemExit("Shreya artwork repair verification failed")
print("Recovered original Shreya artwork, rebuilt transparency, removed checkerboard matte, and exported 2x PNG. Verified alpha and dimensions.")
