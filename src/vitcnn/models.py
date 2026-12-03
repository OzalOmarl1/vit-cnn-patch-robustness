"""Model definitions (prereg 2.2). Own code; no third-party model code copied.

- ResNet-18, CIFAR variant [he2016resnet]: 3x3 stem (stride 1), no max-pool,
  stages 64-128-256-512 (stride 2 in stages 2-4), global average pooling.
- Small ViT [dosovitskiy2021vit]: patch 4 (8x8 = 64 tokens) + class token,
  learned position embedding, pre-norm, GELU, MLP ratio 4, head dim 64,
  no dropout.

Both models take inputs in [0, 1] and normalise internally (prereg 4.1).
Only deterministic-capable ops are used (DV3): pooling is `mean((2, 3))`,
attention is written out explicitly (no fused SDPA kernels).
"""
from __future__ import annotations

import math

import torch
import torch.nn as nn
import torch.nn.functional as F


class Normalize(nn.Module):
    def __init__(self, mean: list[float], std: list[float]):
        super().__init__()
        self.register_buffer("mean", torch.tensor(mean, dtype=torch.float32).view(1, 3, 1, 1))
        self.register_buffer("std", torch.tensor(std, dtype=torch.float32).view(1, 3, 1, 1))

    def forward(self, x):
        return (x - self.mean) / self.std


class BasicBlock(nn.Module):
    def __init__(self, cin: int, cout: int, stride: int):
        super().__init__()
        self.conv1 = nn.Conv2d(cin, cout, 3, stride, 1, bias=False)
        self.bn1 = nn.BatchNorm2d(cout)
        self.conv2 = nn.Conv2d(cout, cout, 3, 1, 1, bias=False)
        self.bn2 = nn.BatchNorm2d(cout)
        self.shortcut = nn.Sequential()
        if stride != 1 or cin != cout:
            self.shortcut = nn.Sequential(nn.Conv2d(cin, cout, 1, stride, bias=False), nn.BatchNorm2d(cout))

    def forward(self, x):
        out = F.relu(self.bn1(self.conv1(x)))
        out = self.bn2(self.conv2(out))
        return F.relu(out + self.shortcut(x))


class ResNet18CIFAR(nn.Module):
    def __init__(self, mean, std, num_classes: int = 10):
        super().__init__()
        self.norm = Normalize(mean, std)
        self.conv1 = nn.Conv2d(3, 64, 3, 1, 1, bias=False)
        self.bn1 = nn.BatchNorm2d(64)
        layers, cin = [], 64
        for cout, stride in ((64, 1), (128, 2), (256, 2), (512, 2)):
            layers += [BasicBlock(cin, cout, stride), BasicBlock(cout, cout, 1)]
            cin = cout
        self.layers = nn.Sequential(*layers)
        self.fc = nn.Linear(512, num_classes)

    def forward(self, x):
        x = F.relu(self.bn1(self.conv1(self.norm(x))))
        x = self.layers(x)
        return self.fc(x.mean(dim=(2, 3)))


class Attention(nn.Module):
    def __init__(self, dim: int, heads: int):
        super().__init__()
        self.heads, self.head_dim = heads, dim // heads
        self.qkv = nn.Linear(dim, 3 * dim)
        self.proj = nn.Linear(dim, dim)

    def forward(self, x):
        b, n, d = x.shape
        qkv = self.qkv(x).reshape(b, n, 3, self.heads, self.head_dim).permute(2, 0, 3, 1, 4)
        q, k, v = qkv[0], qkv[1], qkv[2]
        attn = (q @ k.transpose(-2, -1)) * (1.0 / math.sqrt(self.head_dim))
        attn = attn.softmax(dim=-1)
        out = (attn @ v).transpose(1, 2).reshape(b, n, d)
        return self.proj(out)


class Block(nn.Module):
    def __init__(self, dim: int, heads: int, mlp_ratio: int = 4):
        super().__init__()
        self.norm1 = nn.LayerNorm(dim)
        self.attn = Attention(dim, heads)
        self.norm2 = nn.LayerNorm(dim)
        self.mlp = nn.Sequential(nn.Linear(dim, mlp_ratio * dim), nn.GELU(), nn.Linear(mlp_ratio * dim, dim))

    def forward(self, x):
        x = x + self.attn(self.norm1(x))
        return x + self.mlp(self.norm2(x))


class ViT(nn.Module):
    def __init__(self, mean, std, depth: int, width: int, patch: int = 4, img: int = 32,
                 num_classes: int = 10, head_dim: int = 64, mlp_ratio: int = 4):
        super().__init__()
        if width % head_dim:
            raise ValueError("width must be a multiple of head_dim")
        self.norm_in = Normalize(mean, std)
        self.patch_embed = nn.Conv2d(3, width, patch, patch)
        n_tokens = (img // patch) ** 2
        self.cls_token = nn.Parameter(torch.zeros(1, 1, width))
        self.pos_embed = nn.Parameter(torch.zeros(1, n_tokens + 1, width))
        self.blocks = nn.Sequential(*[Block(width, width // head_dim, mlp_ratio) for _ in range(depth)])
        self.norm = nn.LayerNorm(width)
        self.head = nn.Linear(width, num_classes)
        self._init()

    def _init(self):
        # timm-style ViT init: trunc normal(0.02) for linear weights, tokens and
        # position embedding; zero biases; LayerNorm weight 1, bias 0.
        nn.init.trunc_normal_(self.pos_embed, std=0.02)
        nn.init.trunc_normal_(self.cls_token, std=0.02)
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.trunc_normal_(m.weight, std=0.02)
                if m.bias is not None:
                    nn.init.zeros_(m.bias)
            elif isinstance(m, nn.LayerNorm):
                nn.init.ones_(m.weight)
                nn.init.zeros_(m.bias)

    def forward(self, x):
        x = self.patch_embed(self.norm_in(x)).flatten(2).transpose(1, 2)
        x = torch.cat([self.cls_token.expand(x.shape[0], -1, -1), x], dim=1) + self.pos_embed
        x = self.norm(self.blocks(x))
        return self.head(x[:, 0])


NO_WEIGHT_DECAY_NAMES = ("pos_embed", "cls_token")


def count_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


def build_model(arch: str, mean, std, vit_depth: int | None = None, vit_width: int | None = None) -> nn.Module:
    if arch == "resnet18":
        return ResNet18CIFAR(mean, std)
    if arch == "vit":
        return ViT(mean, std, depth=vit_depth, width=vit_width)
    raise ValueError(arch)


def select_vit_size(target_params: int, depths=(6, 7, 8, 9, 10, 12), widths=(256, 320, 384),
                    tolerance: float = 0.15) -> dict:
    """Prereg 2.2 size rule: closest parameter count to ResNet-18; must be within
    +-15 %; ties broken towards the shallower model. Parameter count only."""
    rows = []
    for d in depths:
        for w in widths:
            n = count_params(ViT([0.0] * 3, [1.0] * 3, depth=d, width=w))
            rows.append({"depth": d, "width": w, "params": n, "rel_diff": (n - target_params) / target_params})
    rows.sort(key=lambda r: (abs(r["params"] - target_params), r["depth"]))
    best = rows[0]
    if abs(best["rel_diff"]) > tolerance:
        raise RuntimeError("no ViT size within the +-15 % parameter tolerance")
    return {"selected": best, "grid": sorted(rows, key=lambda r: (r["depth"], r["width"]))}
