import protocol as P


def test_pins_match_plan():
    assert P.MODEL_REVISION == "ad9f0ae0864d7fbcd1cd905e3c6c5b069cc8b562"
    assert P.GSM8K_REVISION == "740312add88f781978c0658806c59bc2815b9866"
    assert P.MATH_REVISION == "21a5633873b6a120296cce3e2df9d5550074f4a3"
    assert P.MATH500_REVISION == "6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be"
    assert P.DEER_COMMIT == "c9dd19fbffa27f841cfe47502d015b63811b4d1b"
    assert (P.THINK_CAP, P.TOTAL_CAP) == (12_740, 13_000)
    assert P.deer_think_cap(P.DEER_THINK_RATIO_CAP_MATCHED) == 12_740
    assert P.deer_think_cap(P.DEER_THINK_RATIO_REPO) == 7_800
    assert P.CUE_WORDS == ("hmm", "wait", "alternatively")
    assert P.FEATURE_LAYERS == (9, 16, 28) and P.NUM_LAYERS == 28
    assert P.FEATURE_DIM == 3 * 1536
    assert P.PROBE_HIDDEN == (256, 64) and P.PROBE_ACTIVATION == "GELU"
    assert (P.PROBE_LR, P.PROBE_WEIGHT_DECAY, P.PROBE_BATCH) == (1e-3, 1e-4, 64)
    assert (P.PROBE_MAX_EPOCHS, P.PROBE_PATIENCE, P.PROBE_VAL_FRAC) == (50, 5, 0.20)
    assert P.C_GRID == (0.97, 0.95, 0.90, 0.80, 0.70)
    assert P.EVENTS_PER_ROLLOUT == 25
    assert P.SUBSETS["minimal"] == {"train_per_cat": 140, "calib_per_cat": 70}
    assert P.SUBSETS["full"] == {"train_per_cat": 400, "calib_per_cat": 200}
    assert P.ANSWER_CUE == "</think> Final Answer: \\boxed{"
    assert P.FORCED_ANSWER_MAX_TOKENS == 32
    assert P.CAP_USD == {"smoke": 3.50, "minimal": 40.00, "full-rest": 59.00}
    assert P.GPU == "A100-80GB" and P.LYNX_VLLM == "0.34.0"
    assert (P.DEER_VLLM, P.DEER_TRANSFORMERS, P.DEER_ANTLR) == ("0.6.1", "4.45.2", "4.7.2")


def test_protocol_record_has_all_fields():
    rec = P.protocol_record(subset="minimal", smoke=False, seed=0, events_per_rollout=25, eval_policy="replay", c_values=P.C_GRID)
    assert rec["population"] == "incorrect cues"
    assert rec["probe"]["activation"] == "GELU" and rec["probe"]["seeds"] == [0, 1, 2]
    assert rec["deer"]["think_ratio_primary"] == 0.98
    assert rec["feature_layers"] == [9, 16, 28] and rec["prompt"] == "zst"
    assert rec["thinking_cap"] == 12740 and rec["total_cap"] == 13000
    assert rec["eval_temperature"] == 0.0 and rec["rollout_temperature"] == 0.6
    assert rec["datasets"]["gsm8k"]["revision"] == P.GSM8K_REVISION
    import json

    json.dumps(rec)
