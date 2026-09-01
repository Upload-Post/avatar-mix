import importlib.util
import pathlib
import tempfile
import unittest
from unittest import mock


MODULE_PATH = pathlib.Path(__file__).parents[1] / "scripts" / "make_bg.py"
SPEC = importlib.util.spec_from_file_location("make_bg", MODULE_PATH)
make_bg = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(make_bg)


class AtlasBackgroundTests(unittest.TestCase):
    def test_prompt_prefers_explicit_scene_prompt(self):
        scene = {"bg_visual": {"atlas_prompt": "A precise custom scene"}}
        self.assertEqual(make_bg.atlas_prompt(scene, {}), "A precise custom scene")

    def test_prompt_uses_scene_and_brand_context(self):
        scene = {
            "narration": "fallback",
            "bg_visual": {"headline": "Fast publishing", "bullets": ["One workflow"]},
        }
        cfg = {"brand": {"bg_color": "#111111", "accent": "#22cc88"}}
        prompt = make_bg.atlas_prompt(scene, cfg)
        self.assertIn("Fast publishing", prompt)
        self.assertIn("One workflow", prompt)
        self.assertIn("#111111", prompt)
        self.assertIn("no readable text", prompt)

    @mock.patch.object(make_bg.time, "monotonic", side_effect=[0, 0, 1])
    @mock.patch.object(make_bg, "atlas_request")
    def test_poll_uses_get_until_completed(self, request, _monotonic):
        request.side_effect = [
            {"data": {"status": "processing"}},
            {"data": {"status": "completed", "outputs": ["https://example.com/bg.png"]}},
        ]
        sleeps = []
        result = make_bg.poll_atlas("prediction/id", "key", 30, sleeper=sleeps.append)
        self.assertEqual(result, "https://example.com/bg.png")
        self.assertEqual(sleeps, [2])
        self.assertEqual(request.call_count, 2)
        self.assertEqual(request.call_args_list[0].args[:2], (
            "GET", "/model/prediction/prediction%2Fid"
        ))

    @mock.patch.object(make_bg, "run")
    @mock.patch.object(make_bg, "download_atlas_image")
    @mock.patch.object(make_bg, "poll_atlas", return_value="https://example.com/bg.png")
    @mock.patch.object(make_bg, "atlas_request", return_value={"data": {"id": "prediction-1"}})
    def test_generation_submits_once(self, request, poll, download, run):
        scene = {"id": 3, "duration": 1.0, "bg_visual": {"headline": "Launch"}}
        with tempfile.TemporaryDirectory() as work:
            output = make_bg.gen_atlas(scene, {}, work, "key", "model-id", 90)

        self.assertTrue(output.endswith("bg/3.mp4"))
        request.assert_called_once()
        method, path, _key, payload = request.call_args.args[:4]
        self.assertEqual((method, path), ("POST", "/model/generateImage"))
        self.assertEqual(payload["model"], "model-id")
        self.assertEqual(payload["size"], "2848*1600")
        poll.assert_called_once_with("prediction-1", "key", 90)
        download.assert_called_once()
        run.assert_called_once()


if __name__ == "__main__":
    unittest.main()
