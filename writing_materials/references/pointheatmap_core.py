"""Fixed geometry, Gaussian supervision, focal loss, deterministic multi-peak decoding."""
import math

import torch
from torch import nn
from torch.nn import functional as F
from torchvision.models import resnet18

ORIGINAL_SIZE = 640
INPUT_SIZE = 512
HEATMAP_SIZE = 128
GRID_SCALE = 5.0
SIGMA = 2.0
RADIUS = 6
SCORE_FLOOR = 0.001
MAX_CANDIDATES = 100


def grid_point(x, y):
    # Half-up rounding is fixed explicitly, including points at coordinate 640.
    return tuple(min(127, max(0, math.floor(v / GRID_SCALE + 0.5))) for v in (x, y))


def make_heatmap(centers):
    target = torch.zeros(1, HEATMAP_SIZE, HEATMAP_SIZE)
    for x, y in centers:
        gx, gy = grid_point(x, y)
        left, right = max(0, gx - RADIUS), min(HEATMAP_SIZE, gx + RADIUS + 1)
        top, bottom = max(0, gy - RADIUS), min(HEATMAP_SIZE, gy + RADIUS + 1)
        dx = torch.arange(left, right, dtype=torch.float32) - gx
        dy = torch.arange(top, bottom, dtype=torch.float32) - gy
        gaussian = torch.exp(-(dy[:, None] ** 2 + dx[None, :] ** 2) / (2 * SIGMA ** 2))
        patch = target[0, top:bottom, left:right]
        target[0, top:bottom, left:right] = torch.maximum(patch, gaussian)
    return target


def focal_loss(logits, target):
    """Modified focal loss (alpha=2, beta=4), summed then normalized by peaks."""
    p = logits.sigmoid()
    positive = target.eq(1)
    negative = target.lt(1)
    pos_loss = -F.logsigmoid(logits) * (1 - p).pow(2) * positive
    neg_loss = -F.logsigmoid(-logits) * p.pow(2) * (1 - target).pow(4) * negative
    return (pos_loss.sum() + neg_loss.sum()) / positive.sum().clamp(min=1)


class PointHeatmap(nn.Module):
    def __init__(self):
        super().__init__()
        backbone = resnet18(weights=None)
        self.backbone = nn.Sequential(*list(backbone.children())[:-2])
        layers = []
        for incoming, outgoing in [(512, 256), (256, 128), (128, 64)]:
            layers.extend([
                nn.ConvTranspose2d(incoming, outgoing, 4, stride=2, padding=1, bias=False),
                nn.BatchNorm2d(outgoing), nn.ReLU(inplace=True),
            ])
        layers.extend([nn.Conv2d(64, 64, 3, padding=1), nn.ReLU(inplace=True), nn.Conv2d(64, 1, 1)])
        self.head = nn.Sequential(*layers)
        nn.init.constant_(self.head[-1].bias, -2.19)

    def load_backbone(self, weights_path):
        backbone = resnet18(weights=None)
        state = torch.load(weights_path, map_location="cpu", weights_only=True)
        backbone.load_state_dict(state, strict=True)
        self.backbone.load_state_dict(nn.Sequential(*list(backbone.children())[:-2]).state_dict())

    def forward(self, image):
        return self.head(self.backbone(image))


def decode(logits):
    """Return candidate lists for [B,1,128,128] logits, never use a target count."""
    if not torch.isfinite(logits).all():
        raise FloatingPointError("Nonfinite heatmap logits; prediction export stopped.")
    return decode_probabilities(logits.sigmoid())


def decode_probabilities(probabilities):
    pooled = F.max_pool2d(probabilities, kernel_size=3, stride=1, padding=1)
    masks = probabilities.eq(pooled) & probabilities.ge(SCORE_FLOOR)
    outputs = []
    for prob, mask in zip(probabilities[:, 0].detach().cpu(), masks[:, 0].detach().cpu()):
        # Flood-fill equal-valued candidate plateaus; select their lowest flat index.
        # A large constant heatmap is one plateau, not 100 artificial detections.
        remaining = set(torch.nonzero(mask.flatten(), as_tuple=False).flatten().tolist())
        candidates = []
        while remaining:
            start = min(remaining)
            remaining.remove(start)
            score = float(prob.flatten()[start])
            stack = [start]
            while stack:
                node = stack.pop()
                y, x = divmod(node, HEATMAP_SIZE)
                for yy in range(max(0, y - 1), min(HEATMAP_SIZE, y + 2)):
                    for xx in range(max(0, x - 1), min(HEATMAP_SIZE, x + 2)):
                        neighbor = yy * HEATMAP_SIZE + xx
                        if neighbor in remaining and float(prob[yy, xx]) == score:
                            remaining.remove(neighbor)
                            stack.append(neighbor)
            candidates.append((score, start))
        candidates.sort(key=lambda item: (-item[0], item[1]))
        outputs.append([
            {"x": (index % HEATMAP_SIZE) * GRID_SCALE,
             "y": (index // HEATMAP_SIZE) * GRID_SCALE, "score": score}
            for score, index in candidates[:MAX_CANDIDATES]
        ])
    return outputs
