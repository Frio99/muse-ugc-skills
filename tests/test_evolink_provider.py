"""Offline contract tests: no key, upload, or paid generation required."""
import json
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/muse-ugc-video/scripts"))
import evolink
import gen_image
import gen_video


class EvoLinkProviderTests(unittest.TestCase):
    @patch.object(evolink, "upload", side_effect=["https://example.test/one.png", "https://example.test/two.png"])
    def test_image_body_preserves_reference_order_and_quality(self, upload):
        self.assertEqual(evolink.image_body("prompt", ["one.png", "two.png"], "9:16", "2K"), {
            "model": "gemini-3-pro-image-preview", "prompt": "prompt", "size": "9:16", "quality": "2K",
            "image_urls": ["https://example.test/one.png", "https://example.test/two.png"],
        })
        self.assertEqual(upload.call_count, 2)

    @patch.object(evolink, "upload", return_value="https://example.test/frame.png")
    def test_video_routes(self, upload):
        text = evolink.video_body("prompt", None, 7)
        self.assertEqual(text, {"model": "muse-video-2-text-to-video", "prompt": "prompt",
                               "duration": 7, "aspect_ratio": "9:16", "quality": "720p"})
        upload.assert_not_called()
        image = evolink.video_body("prompt", "frame.png", 7)
        self.assertEqual(image["model"], "muse-video-2-image-to-video")
        self.assertEqual(image["image_urls"], ["https://example.test/frame.png"])
        for bad in (3, 31, 7.0, "7", True):
            with self.assertRaises(ValueError):
                evolink.video_body("prompt", "frame.png", bad)

    @patch.object(evolink, "request", return_value={"success": True, "data": {"file_url": "https://example.test/frame.png"}})
    def test_upload_contract(self, request):
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp) / "photo.png"
            p.write_bytes(b"fixture")
            self.assertEqual(evolink.upload(p), "https://example.test/frame.png")
        request.assert_called_once_with("POST", evolink.FILES_BASE, "/api/v1/files/upload/base64",
                                        {"base64_data": "data:image/png;base64,Zml4dHVyZQ=="})

    @patch.object(evolink, "request", return_value={"id": "task-id"})
    def test_submit_and_task_detail_paths(self, request):
        self.assertEqual(evolink.submit("videos", {"prompt": "x"}), "task-id")
        request.assert_called_once_with("POST", evolink.API_BASE, "/v1/videos/generations", {"prompt": "x"})
        evolink.task_detail("task-id")
        request.assert_called_with("GET", evolink.API_BASE, "/v1/tasks/task-id")

    @patch.object(evolink, "task_detail", side_effect=[{"status": "processing"}, {"status": "completed", "results": ["https://example.test/result.mp4"]}])
    @patch.object(evolink.time, "sleep")
    def test_poll_and_extract(self, sleep, detail):
        self.assertEqual(evolink.wait("task-id"), "https://example.test/result.mp4")
        self.assertEqual(detail.call_count, 2)
        self.assertEqual(evolink.result_url({"result_data": [{"url": "https://example.test/result.png"}]}), "https://example.test/result.png")

    @patch.object(evolink, "task_detail", return_value={"status": "failed"})
    def test_failed_task_is_not_resubmitted(self, detail):
        with self.assertRaisesRegex(RuntimeError, "failed"):
            evolink.wait("task-id")
        detail.assert_called_once()

    @patch.object(evolink, "submit", return_value="task-id")
    @patch.object(evolink, "wait", return_value="https://example.test/result.png")
    @patch.object(evolink, "download", return_value=(b"fixture", "image/png"))
    def test_image_cli_entrypoint(self, download, wait, submit):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "master.png"
            with patch.object(gen_image, "setting", return_value="evolink"), patch.object(sys, "argv", ["gen_image.py", "--prompt", "test", "-o", str(out)]):
                gen_image.main()
            self.assertEqual(out.read_bytes(), b"fixture")
        submit.assert_called_once()

    @patch.object(evolink, "submit", return_value="task-id")
    @patch.object(evolink, "task_detail", return_value={"status": "completed", "results": ["https://example.test/result.mp4"]})
    @patch.object(evolink, "download", return_value=(b"x"*10000, "video/mp4"))
    @patch.object(gen_video.time, "sleep")
    def test_video_cli_entrypoint_and_skip_existing(self, sleep, download, detail, submit):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            jobs = root / "batch.json"
            jobs.write_text(json.dumps([{"id": "A01", "prompt": "test", "duration": 7}]))
            with patch.object(gen_video, "setting", return_value="evolink"), patch.object(sys, "argv", ["gen_video.py", str(jobs), str(root)]):
                gen_video.main()
                gen_video.main()
            self.assertEqual((root / "A01.mp4").read_bytes(), b"x"*10000)
        submit.assert_called_once()

    @patch.object(gen_image, "generate_one", return_value=pathlib.Path("master.png"))
    def test_legacy_image_provider_preserved(self, generate):
        with patch.object(gen_image, "setting", return_value="gemini"), patch.object(sys, "argv", ["gen_image.py", "--prompt", "test", "-o", "master.png"]):
            gen_image.main()
        self.assertEqual(generate.call_args.args[0]["generationConfig"]["imageConfig"]["imageSize"], "2K")

    @patch.object(gen_video, "call", side_effect=[{"id": "local-task"}, {"status": "completed", "result": {"url": "http://localhost/v1/media/a.mp4"}}])
    @patch.object(gen_video, "download")
    @patch.object(gen_video.time, "sleep")
    def test_legacy_video_provider_preserved(self, sleep, download, call):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            jobs = root / "batch.json"
            jobs.write_text(json.dumps([{"id": "A01", "prompt": "test", "duration": 7}]))
            with patch.object(gen_video, "setting", return_value="muse2api"), patch.object(sys, "argv", ["gen_video.py", str(jobs), str(root)]):
                gen_video.main()
        self.assertEqual(call.call_args_list[0].args, ("POST", "/v1/videos", {"prompt": "test", "duration": 7, "aspect_ratio": "9:16"}))
        download.assert_called_once()

    @patch.object(evolink, "submit", side_effect=RuntimeError("no task id"))
    def test_failed_video_submission_exits_nonzero(self, submit):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            jobs = root / "batch.json"
            jobs.write_text(json.dumps([{"id": "A01", "prompt": "test", "duration": 7}]))
            with patch.object(gen_video, "setting", return_value="evolink"), patch.object(sys, "argv", ["gen_video.py", str(jobs), str(root)]):
                with self.assertRaises(SystemExit):
                    gen_video.main()
        submit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
