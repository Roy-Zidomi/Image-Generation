"""Lightweight fakes of torch / diffusers / transformers / google.colab for CPU-only tests.

They mimic the parts of the real APIs the notebooks use and are STRICT about keyword arguments:
the allowed __call__ kwargs below were extracted from diffusers 0.43.0 source, so a typo such as
`num_inference_step=` or `mask=` fails the test instead of failing on Colab.
Real-model behaviour that matters for correctness is mimicked too: the inpaint pipeline returns
512x512 when height/width are not passed (that is what squashes non-square outpainting canvases).
"""
from __future__ import annotations

import contextlib
import sys
import types

import numpy as np
from PIL import Image

CALLS: list[dict] = []

SD_TXT2IMG_KW = {'prompt', 'height', 'width', 'num_inference_steps', 'timesteps', 'sigmas', 'guidance_scale',
                 'negative_prompt', 'num_images_per_prompt', 'eta', 'generator', 'latents', 'prompt_embeds',
                 'negative_prompt_embeds', 'ip_adapter_image', 'ip_adapter_image_embeds', 'output_type',
                 'return_dict', 'cross_attention_kwargs', 'guidance_rescale', 'clip_skip', 'callback_on_step_end',
                 'callback_on_step_end_tensor_inputs'}
SD_IMG2IMG_KW = {'prompt', 'image', 'strength', 'num_inference_steps', 'timesteps', 'sigmas', 'guidance_scale',
                 'negative_prompt', 'num_images_per_prompt', 'eta', 'generator', 'prompt_embeds',
                 'negative_prompt_embeds', 'ip_adapter_image', 'ip_adapter_image_embeds', 'output_type',
                 'return_dict', 'cross_attention_kwargs', 'clip_skip', 'callback_on_step_end',
                 'callback_on_step_end_tensor_inputs'}
SD_INPAINT_KW = {'prompt', 'image', 'mask_image', 'masked_image_latents', 'height', 'width', 'padding_mask_crop',
                 'strength', 'num_inference_steps', 'timesteps', 'sigmas', 'guidance_scale', 'negative_prompt',
                 'num_images_per_prompt', 'eta', 'generator', 'latents', 'prompt_embeds', 'negative_prompt_embeds',
                 'ip_adapter_image', 'ip_adapter_image_embeds', 'output_type', 'return_dict',
                 'cross_attention_kwargs', 'clip_skip', 'callback_on_step_end', 'callback_on_step_end_tensor_inputs'}


# ------------------------------------------------------------------ torch
class FakeTensor:
    def __init__(self, arr):
        self.arr = np.asarray(arr, dtype=np.float32)

    @property
    def ndim(self):
        return self.arr.ndim

    @property
    def shape(self):
        return self.arr.shape

    def __getitem__(self, k):
        return FakeTensor(self.arr[k])

    def float(self):
        return self

    def cpu(self):
        return self

    def numpy(self):
        return self.arr

    def to(self, *a, **k):
        return self


class FakeGenerator:
    def __init__(self, device="cpu"):
        self.device = str(device)
        self.seed = None

    def manual_seed(self, s):
        self.seed = int(s)
        return self


class FakeCuda:
    events: list[str] = []

    @staticmethod
    def is_available():
        return True

    @staticmethod
    def empty_cache():
        FakeCuda.events.append("empty_cache")

    @staticmethod
    def get_device_name(i=0):
        return "Fake Tesla T4"


def make_torch():
    t = types.ModuleType("torch")
    t.float16 = "float16"
    t.float32 = "float32"
    t.Generator = FakeGenerator
    t.cuda = FakeCuda
    t.no_grad = contextlib.nullcontext
    t.inference_mode = contextlib.nullcontext
    t.sigmoid = lambda x: FakeTensor(1.0 / (1.0 + np.exp(-x.arr)))
    t.device = lambda x: x
    t.__version__ = "0.0-fake"
    return t


# ------------------------------------------------------------------ diffusers
class _Sched:
    def __init__(self, **cfg):
        self.config = dict(cfg)

    @classmethod
    def from_config(cls, config, **kwargs):
        cfg = dict(config)
        cfg.update(kwargs)
        cfg["_class_name"] = cls.__name__
        return cls(**cfg)


class PNDMScheduler(_Sched):
    pass


class EulerAncestralDiscreteScheduler(_Sched):
    pass


class DPMSolverMultistepScheduler(_Sched):
    pass


class DDIMScheduler(_Sched):
    pass


class FakeTokenizer:
    model_max_length = 77

    def __call__(self, text, add_special_tokens=True, truncation=True, **kw):
        n = len(text.replace(",", " , ").split())
        return {"input_ids": list(range(n + (2 if add_special_tokens else 0)))}


class FakeOutput:
    def __init__(self, images):
        self.images = images
        self.nsfw_content_detected = [False] * len(images)


def _noise_image(w, h, seed):
    rng = np.random.default_rng(seed if seed is not None else 0)
    return Image.fromarray(rng.integers(0, 255, (h, w, 3), dtype=np.uint8))


class _Pipe:
    ALLOWED: set[str] = set()
    UNET_IN = 4

    def __init__(self, model_id, **kw):
        self.model_id = model_id
        self.load_kwargs = kw
        self.scheduler = PNDMScheduler(beta_schedule="scaled_linear", clip_sample=False, steps_offset=1,
                                       set_alpha_to_one=False, _class_name="PNDMScheduler")
        self.tokenizer = FakeTokenizer()
        self.unet = types.SimpleNamespace(config=types.SimpleNamespace(in_channels=self.UNET_IN, sample_size=64))
        self.device = "cpu"
        self.components = {}

    @classmethod
    def from_pretrained(cls, model_id, **kw):
        CALLS.append({"cls": cls.__name__, "op": "from_pretrained", "model_id": model_id, "kw": kw})
        return cls(model_id, **kw)

    def to(self, device):
        self.device = device
        return self

    def set_progress_bar_config(self, **kw):
        pass

    def enable_attention_slicing(self, *a, **k):
        pass

    def _record(self, kw):
        bad = set(kw) - self.ALLOWED
        if bad:
            raise TypeError(f"{type(self).__name__}.__call__() got unexpected keyword argument(s): {sorted(bad)}")
        gen = kw.get("generator")
        CALLS.append({"cls": type(self).__name__, "op": "call", "kw": kw,
                      "seed": getattr(gen, "seed", None), "scheduler": type(self.scheduler).__name__})


class StableDiffusionPipeline(_Pipe):
    ALLOWED = SD_TXT2IMG_KW

    def __call__(self, **kw):
        self._record(kw)
        n = kw.get("num_images_per_prompt") or 1
        w, h = kw.get("width") or 512, kw.get("height") or 512
        seed = getattr(kw.get("generator"), "seed", 0)
        return FakeOutput([_noise_image(w, h, (seed or 0) + i) for i in range(n)])


class StableDiffusionImg2ImgPipeline(_Pipe):
    ALLOWED = SD_IMG2IMG_KW

    def __call__(self, **kw):
        self._record(kw)
        img = kw["image"]
        assert 0 < kw.get("strength", 0.8) <= 1
        return FakeOutput([img.copy()])


class StableDiffusionInpaintPipeline(_Pipe):
    ALLOWED = SD_INPAINT_KW
    UNET_IN = 9

    def __call__(self, **kw):
        self._record(kw)
        img, mask = kw["image"], kw["mask_image"]
        assert img.size == mask.size, "image & mask_image harus berukuran sama"
        w, h = kw.get("width") or 512, kw.get("height") or 512   # real default: 512x512 (squash!)
        assert w % 8 == 0 and h % 8 == 0
        seed = getattr(kw.get("generator"), "seed", 0)
        return FakeOutput([_noise_image(w, h, seed)])


def make_diffusers():
    d = types.ModuleType("diffusers")
    for c in [StableDiffusionPipeline, StableDiffusionImg2ImgPipeline, StableDiffusionInpaintPipeline,
              EulerAncestralDiscreteScheduler, DPMSolverMultistepScheduler, DDIMScheduler, PNDMScheduler]:
        setattr(d, c.__name__, c)
    return d


# ------------------------------------------------------------------ transformers
class _Batch(dict):
    def to(self, device):
        return self


class CLIPSegProcessor:
    @classmethod
    def from_pretrained(cls, model_id):
        CALLS.append({"cls": cls.__name__, "op": "from_pretrained", "model_id": model_id, "kw": {}})
        return cls()

    def __call__(self, text=None, images=None, padding=None, return_tensors=None, **kw):
        assert isinstance(text, list) and isinstance(images, list) and len(text) == len(images)
        return _Batch(input_ids=[[1, 2, 3]], pixel_values=[[0.0]])


class CLIPSegForImageSegmentation:
    @classmethod
    def from_pretrained(cls, model_id):
        CALLS.append({"cls": cls.__name__, "op": "from_pretrained", "model_id": model_id, "kw": {}})
        return cls()

    def to(self, device):
        return self

    def eval(self):
        return self

    def __call__(self, **inputs):
        # Mimics the REAL behaviour on 2D illustrations (run A on a T4, reproduced on CPU with transformers 4.57 and
        # 5.27): logits are negative everywhere (peak about -3.75, sigmoid about 0.02); the object only shows up as a
        # relative bump. A fixed absolute threshold therefore yields an empty mask.
        yy, xx = np.mgrid[0:352, 0:352]
        blob = np.exp(-(((xx - 270) ** 2 + (yy - 80) ** 2) / (2 * 40.0 ** 2))) * 4.5 - 8.25   # "planet" top-right
        return types.SimpleNamespace(logits=FakeTensor(blob[None, ...]))   # (1, 352, 352) like transformers 5.x


def make_transformers():
    t = types.ModuleType("transformers")
    t.CLIPSegProcessor = CLIPSegProcessor
    t.CLIPSegForImageSegmentation = CLIPSegForImageSegmentation
    return t


def install(monkeypatch=None):
    """Put the fakes in sys.modules (use pytest's monkeypatch when available so they are removed afterwards)."""
    mods = {"torch": make_torch(), "diffusers": make_diffusers(), "transformers": make_transformers()}
    CALLS.clear()
    FakeCuda.events.clear()
    for name, mod in mods.items():
        if monkeypatch is not None:
            monkeypatch.setitem(sys.modules, name, mod)
        else:
            sys.modules[name] = mod
    return mods
