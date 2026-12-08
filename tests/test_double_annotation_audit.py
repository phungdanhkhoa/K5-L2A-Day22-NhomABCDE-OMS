"""Unit tests for the double-annotation audit tool in src/double_annotation_audit.py."""

from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image

from oms_lab.xmlio import write_images_xml
from src.double_annotation_audit import compare_oms, compare_poses, main


ROOT = Path(__file__).resolve().parents[1]
THRESHOLDS_PATH = ROOT / "config/thresholds.yaml"


def _make_points(overrides: dict[int, tuple[str, float | None, float | None]] | None = None) -> list[dict]:
    overrides = overrides or {}
    pts = []
    for pid in range(1, 18):
        if pid in overrides:
            state, x, y = overrides[pid]
        else:
            state, x, y = ("visible", 100.0 + pid * 5.0, 200.0 + pid * 3.0)
        pts.append({"id": pid, "state": state, "x": x, "y": y})
    return pts


def test_oms_comparison_detects_attr_diffs_and_unmatched(tmp_path):
    primary_xml = tmp_path / "primary_oms.xml"
    indep_xml = tmp_path / "indep_oms.xml"

    write_images_xml(
        [
            {
                "name": "d22_wa08.jpg",
                "width": 960,
                "height": 640,
                "boxes": [
                    {
                        "label": "person",
                        "bbox": [100.0, 200.0, 350.0, 550.0],
                        "occluded": False,
                        "attributes": {"seat": "S3", "age": "child", "belt": "unknown", "can_review": "true"},
                    },
                    {
                        "label": "item",
                        "bbox": [550.0, 300.0, 700.0, 450.0],
                        "occluded": False,
                        "attributes": {"seat": "S5"},
                    },
                ],
                "poses": [],
            }
        ],
        primary_xml,
    )
    write_images_xml(
        [
            {
                "name": "d22_wa08.jpg",
                "width": 960,
                "height": 640,
                "boxes": [
                    {
                        "label": "person",
                        "bbox": [100.0, 200.0, 350.0, 550.0],
                        "occluded": True,
                        "attributes": {"seat": "S3", "age": "child", "belt": "not_fastened", "can_review": "true"},
                    },
                    {
                        "label": "child_seat",
                        "bbox": [600.0, 200.0, 800.0, 500.0],
                        "occluded": False,
                        "attributes": {"seat": "S5"},
                    },
                ],
                "poses": [],
            }
        ],
        indep_xml,
    )

    from oms_lab.normalize import normalize_xml
    import yaml

    thr = yaml.safe_load(THRESHOLDS_PATH.read_text(encoding="utf-8"))
    report = compare_oms(normalize_xml(primary_xml), normalize_xml(indep_xml), thr)
    summary = report["summary"]
    assert summary["n_images_compared"] == 1
    assert summary["n_matched"] == 1
    assert summary["n_unmatched_primary"] == 1
    assert summary["n_unmatched_independent"] == 1
    assert summary["attr_diff_counts"]["belt"] == 1
    assert summary["attr_diff_counts"]["occluded"] == 1
    pair = report["images"][0]["matched"][0]
    assert pair["iou"] == 1.0
    assert pair["diffs"]["belt"] == {"primary": "unknown", "independent": "not_fastened"}
    assert pair["diffs"]["occluded"] == {"primary": False, "independent": True}


def test_pose_comparison_computes_euclidean_dist_and_state_diffs(tmp_path):
    primary_pose = tmp_path / "primary_pose.xml"
    indep_pose = tmp_path / "indep_pose.xml"

    write_images_xml(
        [
            {
                "name": "d22_wa08.jpg",
                "width": 960,
                "height": 640,
                "boxes": [],
                "poses": [
                    {
                        "label": "person",
                        "attributes": {"seat": "S3"},
                        "points": _make_points({
                            1: ("visible", 260.0, 330.0),
                            4: ("visible", 300.0, 300.0),
                            5: ("outside", None, None),
                        }),
                    }
                ],
            }
        ],
        primary_pose,
    )
    write_images_xml(
        [
            {
                "name": "d22_wa08.jpg",
                "width": 960,
                "height": 640,
                "boxes": [],
                "poses": [
                    {
                        "label": "person",
                        "attributes": {"seat": "S3"},
                        "points": _make_points({
                            1: ("visible", 263.0, 334.0),  # 5.0 px away
                            4: ("occluded", 310.0, 300.0),  # state diff, 10.0 px
                            5: ("occluded", 230.0, 340.0),  # outside vs occluded
                        }),
                    }
                ],
            }
        ],
        indep_pose,
    )

    from oms_lab.normalize import normalize_xml
    import yaml

    thr = yaml.safe_load(THRESHOLDS_PATH.read_text(encoding="utf-8"))
    report = compare_poses(normalize_xml(primary_pose), normalize_xml(indep_pose), thr)
    assert report["status"] == "compared"
    assert report["summary"]["n_matched_skeletons"] == 1
    sk = report["skeletons"][0]
    assert sk["n_state_diff"] == 2
    kp1 = sk["keypoints"][0]
    assert kp1["id"] == 1
    assert math.isclose(kp1["euclidean_dist_px"], 5.0, abs_tol=1e-4)
    assert kp1["within_tol"] is True
    kp4 = sk["keypoints"][3]
    assert kp4["state_diff"] is True
    assert math.isclose(kp4["euclidean_dist_px"], 10.0, abs_tol=1e-4)
    kp5 = sk["keypoints"][4]
    assert kp5["state_diff"] is True
    assert kp5["euclidean_dist_px"] is None

    # Graceful when primary_pose is omitted
    missing_primary = compare_poses(None, normalize_xml(indep_pose), thr)
    assert missing_primary["status"] == "primary_pose_not_provided"
    assert missing_primary["summary"]["n_independent_skeletons"] == 1


def test_cli_generates_reports_and_overlays(tmp_path):
    images_dir = tmp_path / "images"
    images_dir.mkdir()
    # Dark image (mean ~ 10) + bright image (mean ~ 200)
    Image.new("RGB", (960, 640), color=(10, 10, 10)).save(images_dir / "d22_wa05.jpg")
    Image.new("RGB", (960, 640), color=(200, 200, 200)).save(images_dir / "d22_wa08.jpg")

    p_oms = tmp_path / "p_oms.xml"
    i_oms = tmp_path / "i_oms.xml"
    p_pose = tmp_path / "p_pose.xml"
    i_pose = tmp_path / "i_pose.xml"

    write_images_xml(
        [
            {
                "name": "d22_wa05.jpg",
                "width": 960,
                "height": 640,
                "boxes": [{"label": "child_seat", "bbox": [10, 300, 350, 620], "occluded": True, "attributes": {"seat": "S3"}}],
                "poses": [],
            },
            {
                "name": "d22_wa08.jpg",
                "width": 960,
                "height": 640,
                "boxes": [{"label": "person", "bbox": [90, 240, 360, 555], "occluded": False, "attributes": {"seat": "S3", "age": "child", "belt": "unknown", "can_review": "true"}}],
                "poses": [],
            },
        ],
        p_oms,
    )
    write_images_xml(
        [
            {
                "name": "d22_wa08.jpg",
                "width": 960,
                "height": 640,
                "boxes": [{"label": "person", "bbox": [95, 245, 365, 558], "occluded": False, "attributes": {"seat": "S3", "age": "child", "belt": "not_fastened", "can_review": "true"}}],
                "poses": [],
            }
        ],
        i_oms,
    )
    write_images_xml(
        [{"name": "d22_wa08.jpg", "width": 960, "height": 640, "boxes": [], "poses": [{"label": "person", "attributes": {"seat": "S3"}, "points": _make_points()}]}],
        p_pose,
    )
    write_images_xml(
        [{"name": "d22_wa08.jpg", "width": 960, "height": 640, "boxes": [], "poses": [{"label": "person", "attributes": {"seat": "S3"}, "points": _make_points()}]}],
        i_pose,
    )

    diff_out = tmp_path / "diff"
    overlay_out = tmp_path / "overlays"
    rc = main([
        "--primary-oms", str(p_oms),
        "--indep-oms", str(i_oms),
        "--primary-pose", str(p_pose),
        "--indep-pose", str(i_pose),
        "--manifest", str(tmp_path / "missing_manifest.jsonl"),
        "--images-dir", str(images_dir),
        "--thresholds", str(THRESHOLDS_PATH),
        "--diff-out", str(diff_out),
        "--overlay-out", str(overlay_out),
    ])
    assert rc == 0
    assert (diff_out / "diff_report.json").is_file()
    assert (diff_out / "diff_report.md").is_file()
    payload = json.loads((diff_out / "diff_report.json").read_text(encoding="utf-8"))
    assert payload["oms"]["summary"]["n_matched"] == 1
    assert payload["pose"]["summary"]["n_matched_skeletons"] == 1

    assert (overlay_out / "primary/d22_wa05.png").is_file()
    assert (overlay_out / "primary/d22_wa08.png").is_file()
    assert (overlay_out / "shadow_lifted/d22_wa05_lifted.png").is_file()
    assert not (overlay_out / "shadow_lifted/d22_wa08_lifted.png").exists()
    assert (overlay_out / "compare/d22_wa08_compare.png").is_file()
