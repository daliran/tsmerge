# PyTorch pitfalls

The PyTorch traps that can silently corrupt training, evaluation or model merging, each checked against the PyTorch documentation or source and confirmed with a small local script.

- **Why this page exists:** this work compares weights across models (snapshots, task vectors, merges), so a weight that moves when it shouldn't, or a snapshot that isn't one, changes the results without raising an error.
- **Scope:** this page holds the pitfalls for now; the patterns the code uses are added here together with the first training and merging code.
- **Versions:** every pitfall was confirmed locally with torch 2.14.1 (CUDA (Compute Unified Device Architecture) 12.6 build, the project's version); links point to the stable documentation.
- **Related:** the concepts behind weight decay are in [Training neural networks](../research/knowledge/learning/training-neural-networks.md#weight-decay-l2-regularization-and-adamw); the determinism settings every run applies are in [runs.md](runs.md#configjson-what-the-run-computed-with).

## 1. Weight decay moves weights whose gradient is zero

**What goes wrong:** a weight meant to stay frozen but still handed to the optimizer shrinks at every step, as long as its gradient is a tensor of zeros. If it was trained before, Adam's running averages keep moving it too.

**Why:**

- AdamW (Adam with decoupled weight decay) first shrinks every weight, "θ_t ← θ_{t−1} − γλθ_{t−1}" (γ the learning rate, λ the weight decay), independently of the gradient; in the source, `param.mul_(1 - lr * weight_decay)` in `torch/optim/adam.py`.
- SGD (stochastic gradient descent) and Adam (adaptive moment estimation) with `weight_decay` add λθ to the gradient (`grad.add(param, alpha=weight_decay)`), so a zero gradient becomes a nonzero one.
- Only a gradient of `None` is skipped: the optimizers collect parameters with `if p.grad is not None`. The `zero_grad` documentation says it: optimizers "have a different behavior if the gradient is 0 or None (in one case it does the step with a gradient of 0 and in the other it skips the step altogether)".
- `zero_grad(set_to_none=False)` fills gradients with zeros instead of `None`, so it turns a skipped step into a decaying one. The default is `set_to_none=True`.

**What to do:** freeze before building the optimizer, and give the optimizer only the trainable parameters.

```python
model.backbone.requires_grad_(False)
optimizer = torch.optim.AdamW(
    [p for p in model.parameters() if p.requires_grad], lr=lr, weight_decay=wd
)
optimizer.zero_grad()  # default set_to_none=True: never set_to_none=False
```

Turning `requires_grad` off after training has started isn't enough on its own: a gradient already filled with zeros stays a tensor, and the step runs.

**Confirmed locally:** one step with learning rate 0.1 and weight decay 0.1 on a weight of 1.0 with a zero gradient gives 0.99 (AdamW, SGD) and 0.90 (Adam); with a `None` gradient it stays 1.0. A layer frozen after one training step, with `zero_grad(set_to_none=False)`, still changed at the next step.

Sources: [AdamW][adamw], [Optimizer.zero_grad][zero-grad], [torch/optim/adam.py][src-adam], [torch/optim/sgd.py][src-sgd].

## 2. `state_dict()` holds references, not copies

**What goes wrong:** a "snapshot" kept as `model.state_dict()` changes as training continues, or when another model's weights are loaded into the same module. A pre-trained snapshot taken this way silently becomes the fine-tuned model, and a task vector computed from it is zero.

**Why:** "The returned object is a shallow copy. It contains references to the module's parameters and buffers." `load_state_dict` copies values into those same tensors, so it changes an uncloned snapshot too.

**What to do:**

```python
snapshot = {k: v.detach().clone() for k, v in model.state_dict().items()}
# or: snapshot = copy.deepcopy(model.state_dict())
```

**Confirmed locally:** after one optimizer step the uncloned `state_dict` equals the updated weights and shares their memory; the cloned and the deep-copied ones keep the old values. After `a.load_state_dict(b.state_dict())`, an uncloned snapshot of `a` equals `b`.

Source: [Module.state_dict][module-state-dict].

## 3. `.to("cpu")` and `.cpu()` don't copy a tensor already on the CPU

**What goes wrong:** a "CPU snapshot" made with `.cpu()` or `.to("cpu")` is a real copy only when the model is on the GPU (graphics processing unit). When the model runs on the CPU (central processing unit), as in local tests, the snapshot shares memory with the model and changes with it: the same code behaves differently on the two devices.

**Why:**

- `Tensor.to`: "If the self Tensor already has the correct torch.dtype and torch.device, then self is returned."
- `Tensor.cpu`: "If this object is already in CPU memory, then no copy is performed and the original object is returned."
- `Module.to` changes the module in place and returns the same module.

**What to do:** clone explicitly whenever a copy is meant, or pass `copy=True` ("a new Tensor is created even when the Tensor already matches the desired conversion").

```python
snapshot = {k: v.detach().to("cpu", copy=True) for k, v in model.state_dict().items()}
```

**Confirmed locally:** `t.to("cpu") is t` and `t.cpu() is t` are both `True` for a CPU tensor, `t.to("cpu", copy=True) is t` is `False`, and a `.cpu()` snapshot of a CPU model changed when the model's weights did.

Sources: [Tensor.to][tensor-to], [Tensor.cpu][tensor-cpu].

## 4. `model.eval()` is separate from `torch.no_grad()`

**What goes wrong:** a model evaluated in training mode gives random dropout outputs, and batch normalization uses the batch's statistics and updates its running statistics. A forward pass for a diagnostic, an anomaly score or a check after merging, run in training mode, both gives wrong numbers and changes the model's buffers.

**Why:**

- Modules start in training mode; `eval()` "is equivalent with `self.train(False)`" and affects modules such as "Dropout, BatchNorm".
- "Evaluation mode is not a mechanism to locally disable gradient computation", and the reverse holds too: `inference_mode` "does NOT automatically set the model to evaluation mode"; `no_grad` doesn't either.
- Batch normalization updates its running statistics whenever `self.training` is true (`torch/nn/modules/batchnorm.py`), with or without gradients.

**What to do:** set the mode explicitly at the start of every training and every evaluation phase, and use both.

```python
model.eval()
with torch.inference_mode():
    scores = model(x)
model.train()  # before training resumes
```

**Confirmed locally:** under `no_grad` and under `inference_mode`, a dropout layer in training mode still zeroed half its inputs and `model.training` stayed `True`; after `eval()` the output equaled the input. A batch normalization layer in training mode updated `running_mean` under `no_grad`.

Sources: [Module.eval][module-eval], [inference_mode][inference-mode], [Autograd mechanics, Evaluation Mode][autograd-notes].

## 5. `state_dict` holds buffers too, some of them integers

**What goes wrong:** arithmetic over a whole `state_dict` (averaging, task vectors, scaling) also touches buffers, which are not trained weights: batch normalization's `running_mean` and `running_var`, and its integer counter `num_batches_tracked`. Float arithmetic on the integer buffer either fails or is silently truncated when loaded back.

**Why:**

- "Both parameters and persistent buffers (e.g. running averages) are included" in `state_dict`; "BatchNorm's running_mean is not a parameter, but is part of the module's state".
- `named_parameters()` lists only the parameters.
- `num_batches_tracked` is `torch.int64`. An in-place float operation on it raises an error; an out-of-place one returns a float, which `load_state_dict` copies back into the integer buffer, truncating it.

**What to do:** compute task vectors and merges over the parameters (or a declared set of keys), and decide for each buffer what it should hold.

```python
names = {n for n, _ in model.named_parameters()}
task_vector = {n: finetuned[n] - pretrained[n] for n in names}
buffers = {n for n in model.state_dict() if n not in names}  # handle explicitly
```

**Confirmed locally:** a `Linear` plus `BatchNorm1d` model has 7 `state_dict` keys and 4 parameters. Averaging two state dicts whose `num_batches_tracked` are 0 and 3 gives 1.5, loaded back as 1; `mul_(0.5)` on the buffer raises "result type Float can't be cast to the desired output type Long".

Sources: [Module.state_dict][module-state-dict], [Module.register_buffer][module-register-buffer], [BatchNorm1d][batchnorm1d].

## 6. `load_state_dict(strict=False)` hides missing and unexpected keys

**What goes wrong:** with `strict=False`, keys missing from the state dict keep the module's current values (e.g. a fresh random initialization) and unexpected keys are dropped, with no error and no warning.

**Why:** `strict` (default `True`) decides "whether to strictly enforce that the keys in state_dict match the keys returned by this module's state_dict function". The method returns a named tuple whose `missing_keys` lists keys "expected by this module but missing from the provided state_dict" and whose `unexpected_keys` lists those "not expected by this module". A shape mismatch still raises an error, even with `strict=False`.

**What to do:** keep the default `strict=True`. Where `strict=False` is really needed (e.g. loading a backbone without its head), check the result against the keys you expect to differ.

```python
result = model.load_state_dict(state, strict=False)
assert set(result.missing_keys) == expected_missing and not result.unexpected_keys
```

**Confirmed locally:** loading `{"weight", "extra"}` into a `Linear` raised an error with `strict=True`, and with `strict=False` returned `missing_keys=['bias']`, `unexpected_keys=['extra']` silently.

Source: [Module.load_state_dict][module-load-state-dict].

## 7. Changing parameters in place needs `torch.no_grad()`

**What goes wrong:** writing merged or scaled weights into a model's parameters in place fails; written out of place (`p = p + delta`), the result is a new tensor recorded by autograd, not a change to the model.

**Why:** an in-place operation on a leaf tensor that requires gradients raises "a leaf Variable that requires grad is being used in an in-place operation" (`torch/csrc/autograd/VariableTypeUtils.h`). Autograd documents its in-place support as "a hard matter, and we discourage their use in most cases".

**What to do:** change weights in place only inside `torch.no_grad()`, or build a new state dict and load it with `load_state_dict`.

```python
with torch.no_grad():
    for name, p in model.named_parameters():
        p.copy_(merged[name])
```

**Confirmed locally:** `add_` and `copy_` on an `nn.Parameter` raised that error; inside `no_grad` they worked and left no `grad_fn`; `p * 1` outside `no_grad` produced a tensor with a `grad_fn`.

Sources: [Autograd mechanics, In-place operations with autograd][autograd-notes], [no_grad][no-grad].

## 8. Gradients accumulate across backward passes

**What goes wrong:** without resetting gradients at every step, each step uses the sum of all gradients since the last reset, so the effective step grows silently.

**Why:** `Tensor.backward` "accumulates gradients in the leaves - you might need to zero .grad attributes or set them to None before calling it".

**What to do:** call `optimizer.zero_grad()` once per step, before `backward()` (and see [pitfall 1](#1-weight-decay-moves-weights-whose-gradient-is-zero) for `set_to_none`).

**Confirmed locally:** two backward passes on the same input without a reset gave exactly twice the gradient of one.

Source: [Tensor.backward][tensor-backward].

## 9. TimesNet's output depends on the other windows of the batch

The copied TimesNet ([third_party/](../../third_party/time_series_library/README.md)) picks the strongest periods from the average over the batch (`FFT_for_Period`, `models/TimesNet.py`). The same window can therefore get another output in another batch, even in `eval()` mode.

**What to do:** evaluate every model with the same batch size and the windows in the same order, never shuffled.

## Sources

Read on 2026-12-02. Documentation pages are the stable version (2.15 on that day); quotes were also checked against the docstrings of the installed torch 2.14.1.

- PyTorch documentation:
  - [torch.optim.AdamW][adamw]: the decoupled weight decay step.
  - [Optimizer.zero_grad][zero-grad]: `set_to_none`, and a step with a gradient of 0 against `None`.
  - [torch.nn.Module][module-state-dict]: `state_dict`, `load_state_dict`, `eval`, `register_buffer`.
  - [torch.Tensor.to][tensor-to], [torch.Tensor.cpu][tensor-cpu], [torch.Tensor.backward][tensor-backward].
  - [torch.nn.BatchNorm1d][batchnorm1d], [torch.no_grad][no-grad], [torch.inference_mode][inference-mode].
  - [Autograd mechanics][autograd-notes]: evaluation mode, in-place operations with autograd.
- PyTorch source:
  - [torch/optim/adam.py][src-adam] (tag v2.14.1): the weight decay step of Adam and AdamW; parameters with a `None` gradient skipped.
  - [torch/optim/sgd.py][src-sgd] (tag v2.14.1): the weight decay term of SGD; parameters with a `None` gradient skipped.

[adamw]: https://docs.pytorch.org/docs/stable/generated/torch.optim.AdamW.html
[zero-grad]: https://docs.pytorch.org/docs/stable/generated/torch.optim.Optimizer.zero_grad.html
[module-state-dict]: https://docs.pytorch.org/docs/stable/generated/torch.nn.Module.html#torch.nn.Module.state_dict
[module-load-state-dict]: https://docs.pytorch.org/docs/stable/generated/torch.nn.Module.html#torch.nn.Module.load_state_dict
[module-eval]: https://docs.pytorch.org/docs/stable/generated/torch.nn.Module.html#torch.nn.Module.eval
[module-register-buffer]: https://docs.pytorch.org/docs/stable/generated/torch.nn.Module.html#torch.nn.Module.register_buffer
[tensor-to]: https://docs.pytorch.org/docs/stable/generated/torch.Tensor.to.html
[tensor-cpu]: https://docs.pytorch.org/docs/stable/generated/torch.Tensor.cpu.html
[tensor-backward]: https://docs.pytorch.org/docs/stable/generated/torch.Tensor.backward.html
[batchnorm1d]: https://docs.pytorch.org/docs/stable/generated/torch.nn.BatchNorm1d.html
[no-grad]: https://docs.pytorch.org/docs/stable/generated/torch.no_grad.html
[inference-mode]: https://docs.pytorch.org/docs/stable/generated/torch.autograd.grad_mode.inference_mode.html
[autograd-notes]: https://docs.pytorch.org/docs/stable/notes/autograd.html
[src-adam]: https://github.com/pytorch/pytorch/blob/v2.14.1/torch/optim/adam.py
[src-sgd]: https://github.com/pytorch/pytorch/blob/v2.14.1/torch/optim/sgd.py
