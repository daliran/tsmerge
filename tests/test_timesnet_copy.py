"""The copied TimesNet (third_party/) builds and runs for both tasks (ED-0039)."""

from types import SimpleNamespace

import pytest
import torch

from third_party.time_series_library.models.TimesNet import Model


@pytest.mark.parametrize(
    ("task", "read", "predicted"),
    [("long_term_forecast", 96, 24), ("anomaly_detection", 100, 0)],
)
def test_output_shape(task: str, read: int, predicted: int) -> None:
    channels = 7
    model = Model(
        SimpleNamespace(
            task_name=task,
            seq_len=read,
            label_len=0,
            pred_len=predicted,
            enc_in=channels,
            c_out=channels,
            d_model=8,
            d_ff=8,
            e_layers=1,
            top_k=2,
            num_kernels=2,
            embed="timeF",
            freq="h",
            dropout=0.1,
        )
    )
    output = model(torch.randn(2, read, channels), None, None, None)
    assert output.shape == (2, predicted or read, channels)
