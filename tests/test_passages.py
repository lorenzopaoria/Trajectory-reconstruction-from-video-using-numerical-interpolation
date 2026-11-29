import unittest
from pathlib import Path
import shutil
import subprocess
import tempfile
from unittest.mock import patch

import numpy as np

from src.course_report import verify_clips
from src.passage_clips import candidates_for_track, encoding_options, motion_metrics, render_clip


class PassageSelectionTests(unittest.TestCase):
    def test_cpu_encoder_does_not_require_nvenc(self):
        options = encoding_options("libx264")
        self.assertEqual(options[:2], ["-c:v", "libx264"])
        self.assertIn("-crf", options)
        self.assertNotIn("-rc", options)

    def test_nvenc_encoder_preserves_gpu_settings(self):
        options = encoding_options("h264_nvenc")
        self.assertEqual(options[:2], ["-c:v", "h264_nvenc"])
        self.assertIn("-cq", options)

    def test_unknown_encoder_is_rejected(self):
        with self.assertRaises(ValueError):
            encoding_options("unknown")

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg tools required")
    def test_cpu_clip_can_be_encoded_and_verified(self):
        encoders = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], check=True,
                                  capture_output=True, text=True)
        if "libx264" not in encoders.stdout:
            self.skipTest("FFmpeg was built without libx264")
        rows = [{"frame": i, "timestamp_s": i / 30} for i in range(2)]
        reference = {i: {"x": 40 + i, "y": 60, "x_min": 30 + i, "y_min": 40,
                         "x_max": 50 + i, "y_max": 60} for i in range(2)}
        event = {"crop_xyxy": [0, 0, 100, 100], "start_frame": 0, "end_frame": 1,
                 "filename": "test.mp4", "clip_id": "test", "video_id": "synthetic",
                 "track_id": "1", "frame_count": 2}
        frames = [(row, np.zeros((100, 100, 3), dtype=np.uint8)) for row in rows]
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as folder:
            output = Path(folder)
            with patch("src.passage_clips.clip_frames", return_value=iter(frames)):
                clip = render_clip(event, rows, reference, {}, set(), {}, ["s1"], output,
                                   encoder_name="libx264")
            self.assertEqual(clip["encoder"], "libx264")
            self.assertTrue((output / "test.jpg").is_file())
            checks = verify_clips(output, [clip])
            self.assertEqual(checks[0]["decoded_frames"], 2)
            self.assertTrue(checks[0]["checksum_ok"])

    def test_stationary_jitter_is_not_a_vehicle_passage(self):
        t = np.arange(240) / 30
        positions = np.array([100, 150]) + np.random.default_rng(4).normal(0, 0.5, (len(t), 2))
        motion = motion_metrics(t, positions, np.full(len(t), 50.0))
        self.assertLess(motion["displacement_widths"], 0.05)
        self.assertLess(motion["moving_fraction"], 0.2)

    def test_constant_motion_is_identified(self):
        t = np.arange(240) / 30
        positions = np.column_stack((100 + 20 * t, 200 + 5 * t))
        motion = motion_metrics(t, positions, np.full(len(t), 40.0))
        self.assertGreater(motion["displacement_px"], 150)
        self.assertEqual(motion["moving_fraction"], 1.0)
        self.assertAlmostEqual(motion["directional_coherence"], 1.0)

    def test_no_clip_spans_a_naturally_missing_interval(self):
        frames = np.r_[np.arange(130), np.arange(180, 310)]
        rows = [{"frame": int(f), "timestamp_s": float(f / 30), "x": 100 + f,
                 "y": 200, "x_min": 80 + f, "x_max": 120 + f, "y_min": 170, "y_max": 200}
                for f in frames]
        config = {"minimum_seconds": 6, "target_seconds": 8, "candidate_stride_seconds": 2,
                  "minimum_masked_samples": 1, "minimum_median_height_px": 10,
                  "minimum_displacement_px": 10, "minimum_displacement_widths": 0.1,
                  "minimum_moving_fraction": 0.5, "minimum_directional_coherence": 0.5}
        candidates = candidates_for_track("test", "1", rows, set(frames), config, (800, 600))
        self.assertEqual(candidates, [])


if __name__ == "__main__":
    unittest.main()
