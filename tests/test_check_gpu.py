"""Tests for the GPU compatibility rule of scripts/cluster/check_gpu.py (ED-0004)."""

import importlib.util
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "cluster" / "check_gpu.py"
DEFAULTS = REPO / "scripts" / "cluster" / "defaults.sh"
_spec = importlib.util.spec_from_file_location("check_gpu", SCRIPT)
assert _spec is not None and _spec.loader is not None
check_gpu = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_gpu)

# The kernels of the project's PyTorch build (torch 2.14.1 + CUDA 12.6, ED-0001).
BUILD = ["sm_50", "sm_60", "sm_70", "sm_75", "sm_80", "sm_86", "sm_90"]


@pytest.mark.parametrize(
    ("gpu", "capability", "supported"),
    [
        ("GTX 1080", (6, 1), True),
        ("P100", (6, 0), True),
        ("RTX 2080 / 2080 Ti", (7, 5), True),
        ("RTX A5000 / A40", (8, 6), True),
        ("L40S", (8, 9), True),
        ("K80", (3, 7), False),
        ("RTX PRO 6000 Blackwell", (12, 0), False),
    ],
)
def test_cluster_gpus_against_the_project_build(gpu, capability, supported):
    assert check_gpu.is_supported(capability, BUILD) is supported, gpu


def test_ignores_ptx_and_suffixed_entries():
    assert not check_gpu.is_supported((9, 0), ["compute_90", "sm_90a"])
    assert check_gpu.is_supported((10, 0), ["sm_100"])


# The compute capability of each allowed GPU model in defaults.sh
# (https://developer.nvidia.com/cuda-gpus). A model added there must be added here.
CAPABILITIES = {
    "gpu_1080_8G": (6, 1),
    "gpu_2080_11G": (7, 5),
    "gpu_2080Ti_11G": (7, 5),
    "gpu_RTX5000_16G": (7, 5),
    "gpu_RTX6000_24G": (7, 5),
    "gpu_RTX_A5000_24G": (8, 6),
    "gpu_A40_45G": (8, 6),
    "gpu_L40S_45G": (8, 9),
}


def allowed_models() -> list[str]:
    script = f'source "{DEFAULTS}"; printf "%s\\n" "${{CLUSTER_GPU_FEATURES[@]}}"'
    out = subprocess.run(
        ["bash", "-c", script], capture_output=True, text=True, check=True
    ).stdout
    return out.split()


def test_every_allowed_model_has_a_known_capability():
    assert set(allowed_models()) <= set(CAPABILITIES)


def test_the_installed_build_runs_on_every_allowed_model():
    torch = pytest.importorskip("torch")
    if not torch.cuda.is_available():
        pytest.skip("CUDA isn't available: torch.cuda.get_arch_list() is empty")
    built = torch.cuda.get_arch_list()
    unsupported = [
        model
        for model in allowed_models()
        if not check_gpu.is_supported(CAPABILITIES[model], built)
    ]
    assert not unsupported, f"torch {torch.__version__} ({built}): {unsupported}"
