# ML Intern session E-ML: independent greedy re-check of the Seed 0 C-GRPO adapter

Set the chat budget to $5 before sending. Paste everything below the line.

---

Independently re-check one number from my C-GRPO reproduction (arXiv 2611.05591). Use one HF Job on `a100-large` (budget $5 all-in), then a `cpu-basic` step for the analysis. Do not train anything.

**Model:** base `Qwen/Qwen2.5-7B-Instruct` at revision `a09a35458c702b33eeacc393d103063234e8bc28`, bf16, plus the LoRA adapter in folder `cgrpo/` of the model repo `T0X1N/repro-2611.05591-cgrpo-qwen2.5-7b-lora` (private, my account). Load with `PeftModel.from_pretrained(base, <local snapshot>/cgrpo)`.

**Data:** `openai/gsm8k`, config `main`, split `test`, revision `740312add88f781978c0658806c59bc2815b9866`, all 1,319 items in dataset order.

**Prompt (no chat template, plain text):**
```
Solve the following math word problem.
Show your reasoning step by step, then write the final numeric answer after '####'.

Problem: {question}
Answer:
```

**Decoding:** greedy (`do_sample=False`), `max_new_tokens=256`, batch size 16, left padding, pad token = eos token. Fixed batch size and padding side for the whole run.

**Scoring:** the official C-GRPO verifier `verify_gsm8k(pred_text, gold_text)` from `verifier.py` of `github.com/AryaFayyazi/CGRPO` at commit `dd4af76dc38a` (copy that one file; MIT licence). An item is correct if it returns 1.

**Report:** greedy accuracy over 1,319 items; the share of completions that reach 256 new tokens; wall-clock and $ spent. My Modal run measured greedy accuracy **77.03%** (1,016 / 1,319). Say whether yours is within 1 percentage point of that. If not, list the first 10 item indices where we disagree with both completions, so I can see whether it is numerics (bf16 / batch effects) or a protocol difference.

Save per-item results (index, completion, extracted answer, correct) as a private dataset `T0X1N/repro-2611.05591-cgrpo-mlintern-check` and give me the link. Keep the trace of this session; I will publish it with the submission.
