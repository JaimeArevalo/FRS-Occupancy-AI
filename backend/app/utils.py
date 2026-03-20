from PIL import Image, ImageStat
from typing import List


def pick_clearest_image(paths: List[str]) -> str:
	if not paths:
		raise ValueError("No image paths provided")
	best = paths[0]
	best_score = -1.0
	for p in paths:
		try:
			with Image.open(p) as img:
				img = img.convert("L")
				stat = ImageStat.Stat(img)
				brightness = stat.mean[0]
				resolution = img.width * img.height
				score = brightness * 0.5 + (resolution / 1_000_000) * 0.5
				if score > best_score:
					best_score = score
					best = p
		except Exception:
			continue
	return best


