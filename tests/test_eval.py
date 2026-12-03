"""Testes do pipeline de avaliação. Nenhum teste chama uma API (provider falso).

    .venv\\Scripts\\python -m unittest discover -s tests -v
"""
import asyncio
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts", "eval"))

import common  # noqa: E402
import make_jobs  # noqa: E402
import providers  # noqa: E402
import run as runmod  # noqa: E402
from parse import parse_answer  # noqa: E402

MANIFEST = make_jobs.DEFAULT_MANIFEST


class TestParse(unittest.TestCase):
    def test_spec_cases(self):
        cases = [("Left.", "forced_lr", "left"), (" right", "forced_lr", "right"), ("**Yes**", "yesno", "yes"),
                 ("The table is to the left", "forced_lr", "invalid"), ("I cannot tell", "forced_lr", "invalid"),
                 ("", "forced_lr", "invalid"), ("Left or right?", "forced_lr", "invalid"),
                 ("Below", "forced_ab", "below"), ("under", "forced_ab", "invalid"), (None, "yesno", "invalid")]
        for text, form, want in cases:
            self.assertEqual(parse_answer(text, form)[0], want, (text, form))

    def test_reasons_and_lenient(self):
        self.assertEqual(parse_answer("The table is to the left", "forced_lr")[1:], ("first_word_not_label", "left"))
        self.assertEqual(parse_answer("Left or right?", "forced_lr")[1], "both_labels")
        self.assertEqual(parse_answer("", "forced_lr")[1], "empty")

    def test_lenient_only_for_text_only(self):
        from parse import parse_record
        base = {"form": "forced_lr", "final_text": "No image, so typically the answer is left."}
        self.assertEqual(parse_record({**base, "image_variant": "none"})[:2], ("left", "lenient_text_only"))
        self.assertEqual(parse_record({**base, "image_variant": "orig"})[0], "invalid")
        self.assertEqual(parse_record({**base, "image_variant": "flip"})[0], "invalid")
        both = {"form": "forced_lr", "final_text": "A is left of B, so B is right of A", "image_variant": "none"}
        self.assertEqual(parse_record(both)[0], "invalid")
        trunc = {**base, "image_variant": "none", "truncated": True}
        self.assertEqual(parse_record(trunc)[0], "invalid")

    def test_last_line_rule(self):
        from parse import parse_record
        rec = lambda t, form="forced_lr", var="orig": parse_record({"form": form, "final_text": t, "image_variant": var})
        self.assertEqual(rec("The glass is to the right of the plate.\n\n**right**")[:2], ("right", "last_line"))
        self.assertEqual(rec("Left of it, not right.\n\nleft")[:2], ("left", "last_line"))   # both_labels + última linha
        self.assertEqual(rec("Sphere at left.\n\nyes", "yesno")[:2], ("yes", "last_line"))
        self.assertEqual(rec("It is on the left.\nAnswer: left")[0], "invalid")   # última linha com 2 palavras
        self.assertEqual(rec("It is on the left.\n\nup")[0], "invalid")           # não é rótulo da forma
        self.assertEqual(rec("Right.")[:2], ("right", "ok"))                      # estrito tem prioridade
        self.assertEqual(rec("It is left.\n\nright", var="none")[:2], ("right", "last_line"))  # antes do tolerante

    def test_label_sets_are_per_form(self):
        self.assertEqual(parse_answer("yes", "forced_lr")[0], "invalid")
        self.assertEqual(parse_answer("left", "yesno")[0], "invalid")


@unittest.skipUnless(os.path.exists(MANIFEST), "manifest ausente")
class TestGold(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.man = common.read_jsonl(MANIFEST)
        cls.build = os.path.dirname(MANIFEST)

    def test_whole_manifest_passes_assertions(self):
        for m in self.man:
            make_jobs.check_item(m)

    def test_flip_gold_is_swapped_lateral_unchanged_vertical(self):
        for m in self.man:
            js = {(j["form"], j["image_variant"]): j for j in make_jobs.jobs_for_item(m, self.build, with_images=False)}
            for (form, var), j in js.items():
                if var == "flip":
                    o = js[(form, "orig")]["gold"]
                    want = common.SWAP[o] if m["kind"] == "lateral" else o
                    self.assertEqual(j["gold"], want, j["job_id"])
                if var == "none":
                    self.assertEqual(j["gold"], js[(form, "orig")]["gold"])
            self.assertEqual(len(js), 9 if m["kind"] == "lateral" else 6)

    def test_corrupted_record_is_rejected(self):
        m = dict(next(x for x in self.man if x["kind"] == "lateral"))
        m["gt_flip"] = m["gt_orig"]
        with self.assertRaises(AssertionError):
            make_jobs.check_item(m)

    def test_pilot_sample_composition_and_determinism(self):
        a = make_jobs.sample_pilot(self.man, make_jobs.PLANS["pilot"], 42)
        b = make_jobs.sample_pilot(self.man, make_jobs.PLANS["pilot"], 42)
        self.assertEqual([m["item_id"] for m in a], [m["item_id"] for m in b])
        ids = [m["item_id"] for m in a]
        self.assertEqual(len(ids), 30); self.assertEqual(len(set(ids)), 30)
        count = lambda p, k="lateral": sum(m["item_id"].startswith(p) and m["kind"] == k for m in a)
        self.assertEqual((count("emb_"), count("smqa_"), count("clv_"), count("rsh_")), (7, 7, 6, 4))
        self.assertEqual(sum(m["kind"] == "control_vertical" for m in a), 6)


class TestCacheKey(unittest.TestCase):
    def test_key_changes_with_inputs(self):
        job = {"job_id": "x|forced_lr|orig", "prompt": "p", "image_sha256": "a"}
        p = {"effort": "medium"}
        k = common.cache_key("m", job, p, 0)
        self.assertEqual(k, common.cache_key("m", dict(job), dict(p), 0))
        self.assertNotEqual(k, common.cache_key("m2", job, p, 0))
        self.assertNotEqual(k, common.cache_key("m", {**job, "image_sha256": "b"}, p, 0))
        self.assertNotEqual(k, common.cache_key("m", job, {"effort": "high"}, 0))
        self.assertNotEqual(k, common.cache_key("m", job, p, 1))


class FakeProvider:
    calls = 0

    def __init__(self, m):
        self.m = m

    async def call(self, prompt, png):
        FakeProvider.calls += 1
        await asyncio.sleep(0)
        word = "yes" if "yes or no" in prompt else ("above" if "above or below" in prompt else "left")
        return {"final_text": word.capitalize() + ".", "stop_reason": "end_turn", "truncated": False, "refusal": False,
                "refusal_category": None, "input_tokens": 1000, "output_tokens": 300, "reasoning_tokens": 295,
                "thinking_blocks": 1, "reasoning_summary": "fake", "provider_model": "fake", "request_id": None}


@unittest.skipUnless(os.path.exists(MANIFEST), "manifest ausente")
class TestRunnerWithFakeProvider(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="xr4pai_test_")
        man = common.read_jsonl(MANIFEST)
        items = make_jobs.sample_pilot(man, make_jobs.PLANS["pilot"], 42)[:4]
        self.jobs = [j for m in items for j in make_jobs.jobs_for_item(m, os.path.dirname(MANIFEST))]
        self.m = {**common.load_models_config()["haiku-5-5"], "max_concurrency": 3}
        self._orig = providers.make_provider
        providers.make_provider = lambda m: FakeProvider(m)
        FakeProvider.calls = 0

    def tearDown(self):
        providers.make_provider = self._orig
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run(self, cap):
        asyncio.run(runmod.real_run(self.tmp, {"haiku-5-5": self.m}, self.jobs, 1, cap))
        return json.load(open(os.path.join(self.tmp, "last_run.json")))

    def test_cache_second_run_makes_zero_calls(self):
        first = self._run(10.0)
        self.assertEqual(first["models"]["haiku-5-5"]["new_calls"], len(self.jobs))
        n = FakeProvider.calls
        second = self._run(10.0)
        self.assertEqual(second["models"]["haiku-5-5"]["new_calls"], 0)
        self.assertEqual(FakeProvider.calls, n)

    def test_budget_cap_stops_cleanly_and_resumes(self):
        cap = 0.0063   # ~3 reservas de pior caso (4096 tokens de saída) -> para no meio dos 36 jobs
        info = self._run(cap)
        self.assertTrue(info["stopped_by_budget"])
        self.assertLessEqual(info["spent_usd"], cap)
        done = info["models"]["haiku-5-5"]["new_calls"]
        self.assertGreater(done, 0); self.assertLess(done, len(self.jobs))
        info2 = self._run(10.0)
        self.assertEqual(info2["models"]["haiku-5-5"]["new_calls"], len(self.jobs) - done)


if __name__ == "__main__":
    unittest.main()
