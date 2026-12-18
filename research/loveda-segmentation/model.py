"""ResNet (OS16), DeepLabV3+ variants and controls for seven-class LoveDA."""
import torch
from torch import nn
from torch.nn import functional as F
from torchvision import models

ABLATIONS = ('A0', 'A1', 'A2', 'A3', 'A4', 'A5')
MODELS = ABLATIONS + ('FCN', 'PSP', 'V3')
CLASSES = ('background', 'building', 'road', 'water', 'barren', 'forest', 'agriculture')


def resize(x, shape):
    return F.interpolate(x, size=shape, mode='bilinear', align_corners=False)


def norm(channels):
    return nn.GroupNorm(min(8, channels), channels)


class Depthwise3x3(nn.Conv2d):
    """Exact nine-offset cross-correlation for small CPU grids (avoids grouped kernel dispatch)."""
    def forward(self, x):
        if x.device.type != 'cpu' or self.groups < 512 or max(x.shape[-2:]) > 16:
            return super().forward(x)
        dilation = self.dilation[0]
        height, width = x.shape[-2:]
        padded = F.pad(x, (dilation,) * 4)
        weights = self.weight[:, 0]
        out = padded[:, :, :height, :width] * weights[:, 0, 0, None, None]
        for i, j in ((0,1), (0,2), (1,0), (1,1), (1,2), (2,0), (2,1), (2,2)):
            y, left = i * dilation, j * dilation
            patch = padded[:, :, y:y+height, left:left+width]
            out = out + patch * weights[:, i, j, None, None]
        return out


def conv(inp, out, kernel=1, rate=1, groups=1):
    operator = Depthwise3x3 if kernel == 3 and inp == out == groups else nn.Conv2d
    return nn.Sequential(operator(inp, out, kernel, padding=rate * (kernel // 2),
                                   dilation=rate, groups=groups, bias=False),
                         norm(out), nn.ReLU(inplace=True))


def separable(inp, out, rate=1):
    return nn.Sequential(conv(inp, inp, 3, rate, inp), conv(inp, out))


class Encoder(nn.Module):
    def __init__(self, depth=101, weights=None):
        super().__init__()
        factory = {50: models.resnet50, 101: models.resnet101}[depth]
        net = factory(weights=None, replace_stride_with_dilation=[False, False, True])
        if weights:
            net.load_state_dict(torch.load(weights, map_location='cpu', weights_only=True))
        self.stem = nn.Sequential(net.conv1, net.bn1, net.relu, net.maxpool)
        self.layer1, self.layer2 = net.layer1, net.layer2
        self.layer3, self.layer4 = net.layer3, net.layer4

    def forward(self, x):
        low = self.layer1(self.stem(x))
        mid = self.layer2(low)
        high = self.layer4(self.layer3(mid))
        return low, mid, high


class Strip(nn.Module):
    def __init__(self, width):
        super().__init__()
        self.project = conv(2048, width)
        self.vertical = nn.Conv2d(width, width, (3, 1), padding=(1, 0), groups=width)
        self.horizontal = nn.Conv2d(width, width, (1, 3), padding=(0, 1), groups=width)

    def forward(self, x):
        f = self.project(x)
        gate = self.vertical(f.mean(3, keepdim=True)) + self.horizontal(f.mean(2, keepdim=True))
        return f * gate.sigmoid()


class Context(nn.Module):
    def __init__(self, width, rates, variant):
        super().__init__()
        strip = variant in ('A1', 'A2', 'A3', 'A5')
        self.local = conv(2048, width)
        self.atrous = nn.ModuleList(separable(2048, width, rate) for rate in rates)
        self.global_pool = conv(2048, width)
        self.strip = Strip(width) if strip else None
        k = 6 if strip else 5
        self.scale = nn.Conv2d(k * width, k, 1) if variant in ('A2','A3','A5') else None
        self.mix = conv(k * width, width)
        self.se = None
        if variant in ('A3', 'A5'):
            bottleneck = max(4, width // 16)
            self.se = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Conv2d(width, bottleneck, 1),
                                    nn.ReLU(), nn.Conv2d(bottleneck, width, 1), nn.Sigmoid())

    def forward(self, high):
        branches = [self.local(high)] + [layer(high) for layer in self.atrous]
        branches.append(self.global_pool(high.mean((2, 3), keepdim=True)).expand_as(branches[0]))
        if self.strip is not None:
            branches.append(self.strip(high))
        joined = torch.cat(branches, 1)
        if self.scale is not None:
            weights = self.scale(joined).softmax(1).split(1, dim=1)
            joined = torch.cat([a * f for a, f in zip(weights, branches)], 1)
        z = self.mix(joined)
        return z if self.se is None else z * self.se(z)


class SegHead(nn.Module):
    def __init__(self, variant='A0', width=256, rates=(6,12,18)):
        super().__init__()
        if variant not in MODELS:
            raise ValueError(variant)
        self.variant = variant
        self.cff = variant in ('A4', 'A5')
        if variant == 'FCN':
            self.context = conv(2048, width, 3)
        elif variant == 'PSP':
            self.scales = nn.ModuleList(nn.Sequential(nn.AdaptiveAvgPool2d(n), conv(2048,width))
                                        for n in (1,2,3,6))
            self.context = conv(2048 + 4 * width, width)
        else:
            self.context = Context(width, rates, variant)
        if variant in ABLATIONS:
            low_width = 48 if width >= 128 else 16
            self.low = conv(256, low_width)
            if self.cff:
                self.mid = conv(512, low_width)
                self.gate = nn.Conv2d(width, 1, 3, padding=1)
            decoder_in = width + low_width * (2 if self.cff else 1)
            self.decode = nn.Sequential(separable(decoder_in, width), separable(width, width))
        self.classify = nn.Conv2d(width, 7, 1)

    def forward(self, features, shape):
        low, mid, high = features
        if self.variant == 'PSP':
            high = torch.cat([high] + [resize(m(high), high.shape[-2:]) for m in self.scales], 1)
        z = self.context(high)
        if self.variant in ABLATIONS:
            z = resize(z, low.shape[-2:])
            detail = self.low(low)
            if self.cff:
                gate = self.gate(z).sigmoid()
                detail = torch.cat([detail * gate, resize(self.mid(mid), low.shape[-2:]) * gate], 1)
            z = self.decode(torch.cat([z, detail], 1))
        return resize(self.classify(z), shape)


def loss_fn(logits, target, dice_weight=0.5):
    valid = target != 255
    if not valid.any():
        return logits.sum() * 0
    ce = F.cross_entropy(logits, target, ignore_index=255)
    if not dice_weight:
        return ce
    p = logits.float().softmax(1) * valid[:, None]
    g = F.one_hot(target.masked_fill(~valid, 0), 7).permute(0,3,1,2) * valid[:, None]
    axes = (0,2,3)
    dice = (2 * (p * g).sum(axes) + 1e-6) / (p.sum(axes) + g.sum(axes) + 1e-6)
    return ce + dice_weight * (1 - dice.mean())
