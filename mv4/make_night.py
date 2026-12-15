import numpy as np
A='assets'
from PIL import Image
sky = np.zeros((512, 512, 3), np.float32)
yy = np.linspace(0, 1, 512)[:, None]
sky[:] = (np.array([0.10, 0.16, 0.33]) * (1 - yy) + np.array([0.02, 0.03, 0.08]) * yy)[:, None, :].reshape(512, 1, 3)[::-1]
rng = np.random.default_rng(3)
for _ in range(260):
    x, y = rng.integers(0, 512), rng.integers(330, 512)
    c = np.array([1.0, 0.8, 0.45]) * rng.uniform(0.5, 1.2)
    sky[y:y+3, x:x+2] = c
sky[380:, :] *= 0.35; sky[380:, :] += 0.0
for _ in range(140):
    x, y = rng.integers(0, 512), rng.integers(385, 512)
    sky[y:y+3, x:x+3] = np.array([1.0, 0.75, 0.35]) * rng.uniform(0.6, 1.3)
Image.fromarray((np.clip(sky, 0, 1) * 255).astype(np.uint8)).save(A + '/night.png')
