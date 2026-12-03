"""Thread-count invariance check (2026-11-12): hash the first 10 batches of the
training data pipeline (CPU augmentation) under the current OMP/MKL thread
settings. Same construction as src/vitcnn/train.py. Run it with different
OMP_NUM_THREADS values; equal hashes mean the setting does not change data."""
import hashlib, sys, time
import torch
from torch.utils.data import DataLoader, RandomSampler
sys.path.insert(0, "src")
from vitcnn.data import load_train
from vitcnn.recipes import TrainTransform
from vitcnn.seeding import seed_everything, hash_int
from vitcnn.train import ArrayDataset
x, y = load_train()
h = hashlib.sha256()
seed_everything(12345)
g = torch.Generator().manual_seed(hash_int("order|12345", 8))
ds = ArrayDataset(x, y, TrainTransform(True))
dl = DataLoader(ds, batch_size=512, sampler=RandomSampler(ds, generator=g), drop_last=True, num_workers=0)
t = time.perf_counter()
for i, (xb, yb) in enumerate(dl):
    h.update(xb.numpy().tobytes()); h.update(yb.numpy().tobytes())
    if i == 9:
        break
print(f"threads={torch.get_num_threads()} sha={h.hexdigest()[:16]} sec={time.perf_counter()-t:.1f}")
