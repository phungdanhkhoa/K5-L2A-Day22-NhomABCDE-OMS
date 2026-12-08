"""Bonus double-annotation audit tool for OMS boxes and Pose 17 skeletons.

Compares Primary CVAT 1.1 annotations against Independent double-annotation XMLs,
writes structured JSON + Markdown diff reports, and renders visual overlay PNGs
(including shadow-lifted variants for dark cabin frames and side-by-side comparisons).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont

from oms_lab.match import match_boxes
from oms_lab.normalize import load_manifest_by_name, normalize_xml
from oms_lab.qc import pose_scope
from oms_lab.schema import POSE_IDS, iou_pass_threshold, short_side

SKELETON_EDGES: tuple[tuple[int, int], ...] = (
    (1, 2), (1, 3), (2, 4), (3, 5),
    (6, 7), (6, 8), (8, 10), (7, 9), (9, 11),
    (6, 12), (7, 13), (12, 13),
    (12, 14), (14, 16), (13, 15), (15, 17),
)

BOX_COLORS: dict[str, tuple[int, int, int]] = {
    "person": (0, 229, 255),      # cyan
    "child_seat": (196, 113, 255),  # purple
    "item": (255, 171, 0),         # amber
}

DIFF_FIELDS: tuple[str, ...] = ("label", "seat", "age", "belt", "can_review", "occluded")


def _load_font(size: int = 13) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    for candidate in (
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        path = Path(candidate)
        if path.is_file():
            try:
                return ImageFont.truetype(str(path), size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _group_by_image(payload: dict) -> tuple[dict[str, dict], dict[str, list[dict]], dict[str, list[dict]]]:
    images_by_uid = {img["image_uid"]: img for img in payload["images"]}
    images_by_name = {img["file_name"]: img for img in payload["images"]}
    boxes_by_name: dict[str, list[dict]] = defaultdict(list)
    poses_by_name: dict[str, list[dict]] = defaultdict(list)
    for box in payload["boxes"]:
        name = images_by_uid[box["image_uid"]]["file_name"]
        boxes_by_name[name].append(box)
    for pose in payload["poses"]:
        name = images_by_uid[pose["image_uid"]]["file_name"]
        poses_by_name[name].append(pose)
    return images_by_name, boxes_by_name, poses_by_name


def _box_summary(box: dict) -> dict[str, Any]:
    out: dict[str, Any] = {
        "annotation_uid": box["annotation_uid"],
        "label": box["label"],
        "seat": box.get("seat"),
        "occluded": box.get("occluded"),
        "bbox": [round(float(v), 2) for v in box["bbox"]],
    }
    if box["label"] == "person":
        out["age"] = box.get("age")
        out["belt"] = box.get("belt")
        out["can_review"] = box.get("can_review")
    return out


def compare_oms(
    primary_payload: dict,
    indep_payload: dict,
    thresholds: dict,
    *,
    min_iou: float = 0.5,
) -> dict[str, Any]:
    """Compare Primary vs Independent OMS boxes on every image in indep_payload."""
    p_imgs, p_boxes_map, _ = _group_by_image(primary_payload)
    i_imgs, i_boxes_map, _ = _group_by_image(indep_payload)

    per_image = []
    all_ious: list[float] = []
    iou_passes = 0
    attr_diff_counts: dict[str, int] = {field: 0 for field in DIFF_FIELDS}
    n_matched = 0
    n_unmatched_primary = 0
    n_unmatched_indep = 0
    n_primary_boxes = 0
    n_indep_boxes = 0

    for name in sorted(i_imgs):
        p_boxes = p_boxes_map.get(name, [])
        i_boxes = i_boxes_map.get(name, [])
        n_primary_boxes += len(p_boxes)
        n_indep_boxes += len(i_boxes)
        matched = match_boxes(p_boxes, i_boxes, min_iou=min_iou)

        pair_records = []
        for pair in matched["matches"]:
            pb = pair["gold"]
            ib = pair["pred"]
            score = float(pair["iou"])
            ss = short_side(pb["bbox"])
            thr = iou_pass_threshold(pb["bbox"], thresholds)
            passed = True if thr is None else (score >= thr)

            diffs: dict[str, dict[str, Any]] = {}
            for field in DIFF_FIELDS:
                if field in ("age", "belt", "can_review") and pb["label"] != "person" and ib["label"] != "person":
                    continue
                pv = pb.get(field)
                iv = ib.get(field)
                if pv != iv:
                    diffs[field] = {"primary": pv, "independent": iv}
                    attr_diff_counts[field] += 1

            n_matched += 1
            all_ious.append(score)
            if passed:
                iou_passes += 1

            pair_records.append({
                "primary_uid": pb["annotation_uid"],
                "indep_uid": ib["annotation_uid"],
                "iou": round(score, 4),
                "short_side_px": round(ss, 2),
                "iou_threshold": thr,
                "iou_pass": passed,
                "primary": _box_summary(pb),
                "independent": _box_summary(ib),
                "diffs": diffs,
            })

        unmatched_p = [_box_summary(b) for b in matched["unmatched_gold"]]
        unmatched_i = [_box_summary(b) for b in matched["unmatched_pred"]]
        n_unmatched_primary += len(unmatched_p)
        n_unmatched_indep += len(unmatched_i)

        per_image.append({
            "image": name,
            "primary_present": name in p_imgs,
            "n_primary": len(p_boxes),
            "n_independent": len(i_boxes),
            "matched": pair_records,
            "unmatched_primary": unmatched_p,
            "unmatched_independent": unmatched_i,
        })

    return {
        "summary": {
            "n_images_compared": len(i_imgs),
            "n_primary_boxes": n_primary_boxes,
            "n_independent_boxes": n_indep_boxes,
            "n_matched": n_matched,
            "n_unmatched_primary": n_unmatched_primary,
            "n_unmatched_independent": n_unmatched_indep,
            "mean_iou": None if not all_ious else round(sum(all_ious) / len(all_ious), 4),
            "min_iou": None if not all_ious else round(min(all_ious), 4),
            "n_iou_pass": iou_passes,
            "attr_diff_counts": attr_diff_counts,
        },
        "images": per_image,
    }


def _compare_skeleton_pair(
    image_name: str,
    seat: str | None,
    p_pose: dict,
    i_pose: dict,
    thresholds: dict,
) -> dict[str, Any]:
    vis_tol = float(thresholds["pose_visible_tol_px"])
    occ_tol = float(thresholds["pose_occluded_tol_px"])
    p_pts = {pt["id"]: pt for pt in p_pose["points"]}
    i_pts = {pt["id"]: pt for pt in i_pose["points"]}

    keypoint_diffs = []
    all_dists: list[float] = []
    vis_dists: list[float] = []
    state_matches = 0
    state_diffs = 0

    for pid in POSE_IDS:
        pp = p_pts.get(pid, {})
        ip = i_pts.get(pid, {})
        p_state = pp.get("state")
        i_state = ip.get("state")
        same_state = p_state == i_state
        if same_state:
            state_matches += 1
        else:
            state_diffs += 1

        dist = None
        within_tol = None
        p_xy = None if p_state == "outside" or pp.get("x") is None else [round(float(pp["x"]), 2), round(float(pp["y"]), 2)]
        i_xy = None if i_state == "outside" or ip.get("x") is None else [round(float(ip["x"]), 2), round(float(ip["y"]), 2)]
        if p_xy is not None and i_xy is not None:
            dist = round(math.hypot(p_xy[0] - i_xy[0], p_xy[1] - i_xy[1]), 2)
            all_dists.append(dist)
            if p_state == "visible" and i_state == "visible":
                vis_dists.append(dist)
                within_tol = dist <= vis_tol
            else:
                within_tol = dist <= occ_tol

        keypoint_diffs.append({
            "id": pid,
            "primary_state": p_state,
            "independent_state": i_state,
            "state_diff": not same_state,
            "primary_xy": p_xy,
            "independent_xy": i_xy,
            "euclidean_dist_px": dist,
            "within_tol": within_tol,
        })

    return {
        "image": image_name,
        "seat": seat,
        "primary_uid": p_pose["annotation_uid"],
        "independent_uid": i_pose["annotation_uid"],
        "primary_scope": pose_scope(p_pose["points"]),
        "independent_scope": pose_scope(i_pose["points"]),
        "n_state_match": state_matches,
        "n_state_diff": state_diffs,
        "state_agreement_rate": round(state_matches / len(POSE_IDS), 4),
        "n_comparable_coords": len(all_dists),
        "mean_euclidean_dist_px": None if not all_dists else round(sum(all_dists) / len(all_dists), 2),
        "max_euclidean_dist_px": None if not all_dists else round(max(all_dists), 2),
        "n_both_visible": len(vis_dists),
        "visible_mean_dist_px": None if not vis_dists else round(sum(vis_dists) / len(vis_dists), 2),
        "visible_max_dist_px": None if not vis_dists else round(max(vis_dists), 2),
        "keypoints": keypoint_diffs,
    }


def compare_poses(
    primary_payload: dict | None,
    indep_payload: dict | None,
    thresholds: dict,
) -> dict[str, Any]:
    """Compare Primary vs Independent Pose 17 skeletons matched by (image, seat)."""
    if indep_payload is None:
        return {"status": "independent_pose_not_provided", "summary": {}, "skeletons": [], "unmatched": []}
    if primary_payload is None:
        _, _, i_poses_map = _group_by_image(indep_payload)
        return {
            "status": "primary_pose_not_provided",
            "summary": {"n_independent_skeletons": sum(len(v) for v in i_poses_map.values())},
            "skeletons": [],
            "unmatched": [
                {"image": name, "side": "independent", "seat": p.get("seat"), "annotation_uid": p["annotation_uid"]}
                for name, plist in sorted(i_poses_map.items())
                for p in plist
            ],
        }

    _, _, p_poses_map = _group_by_image(primary_payload)
    i_imgs, _, i_poses_map = _group_by_image(indep_payload)

    skeleton_records = []
    unmatched = []
    all_dists: list[float] = []
    all_vis_dists: list[float] = []
    total_state_matches = 0
    total_keypoints = 0

    for name in sorted(i_imgs):
        p_by_seat: dict[str | None, list[dict]] = defaultdict(list)
        for pose in p_poses_map.get(name, []):
            p_by_seat[pose.get("seat")].append(pose)
        i_by_seat: dict[str | None, list[dict]] = defaultdict(list)
        for pose in i_poses_map.get(name, []):
            i_by_seat[pose.get("seat")].append(pose)

        for seat in sorted(set(p_by_seat) | set(i_by_seat), key=lambda s: str(s)):
            p_list = p_by_seat.get(seat, [])
            i_list = i_by_seat.get(seat, [])
            paired = min(len(p_list), len(i_list))
            for idx in range(paired):
                rec = _compare_skeleton_pair(name, seat, p_list[idx], i_list[idx], thresholds)
                skeleton_records.append(rec)
                total_state_matches += rec["n_state_match"]
                total_keypoints += len(POSE_IDS)
                for kp in rec["keypoints"]:
                    if kp["euclidean_dist_px"] is not None:
                        all_dists.append(kp["euclidean_dist_px"])
                        if kp["primary_state"] == "visible" and kp["independent_state"] == "visible":
                            all_vis_dists.append(kp["euclidean_dist_px"])
            for extra in p_list[paired:]:
                unmatched.append({"image": name, "side": "primary", "seat": seat, "annotation_uid": extra["annotation_uid"]})
            for extra in i_list[paired:]:
                unmatched.append({"image": name, "side": "independent", "seat": seat, "annotation_uid": extra["annotation_uid"]})

    return {
        "status": "compared",
        "summary": {
            "n_images_compared": len(i_imgs),
            "n_matched_skeletons": len(skeleton_records),
            "n_unmatched_skeletons": len(unmatched),
            "overall_state_agreement_rate": None if total_keypoints == 0 else round(total_state_matches / total_keypoints, 4),
            "mean_euclidean_dist_px": None if not all_dists else round(sum(all_dists) / len(all_dists), 2),
            "max_euclidean_dist_px": None if not all_dists else round(max(all_dists), 2),
            "visible_mean_dist_px": None if not all_vis_dists else round(sum(all_vis_dists) / len(all_vis_dists), 2),
            "visible_max_dist_px": None if not all_vis_dists else round(max(all_vis_dists), 2),
        },
        "skeletons": skeleton_records,
        "unmatched": unmatched,
    }


def format_markdown_report(report: dict[str, Any]) -> str:
    """Format the OMS + Pose double-annotation audit report as Markdown."""
    lines = ["# Double-Annotation Audit Report (Primary vs Independent)", ""]

    oms = report.get("oms")
    if oms:
        s = oms["summary"]
        lines.extend([
            "## OMS Box & Attribute Comparison",
            "",
            f"- Images compared: **{s['n_images_compared']}**",
            f"- Primary boxes: **{s['n_primary_boxes']}** | Independent boxes: **{s['n_independent_boxes']}**",
            f"- Matched boxes: **{s['n_matched']}** (IoU pass: **{s['n_iou_pass']}/{s['n_matched']}**)",
            f"- Unmatched Primary: **{s['n_unmatched_primary']}** | Unmatched Independent: **{s['n_unmatched_independent']}**",
            f"- IoU mean / min: **{s['mean_iou']}** / **{s['min_iou']}**",
            f"- Attribute diff counts: `{json.dumps(s['attr_diff_counts'])}`",
            "",
            "| Image | Primary | Indep | IoU | Pass | Diffs |",
            "|---|---|---|---:|:---:|---|",
        ])
        for img in oms["images"]:
            for pair in img["matched"]:
                p_desc = f"{pair['primary']['label']}({pair['primary']['seat']})"
                i_desc = f"{pair['independent']['label']}({pair['independent']['seat']})"
                diff_txt = ", ".join(
                    f"{k}: {v['primary']}->{v['independent']}" for k, v in pair["diffs"].items()
                ) or "none"
                pass_txt = "YES" if pair["iou_pass"] else "NO"
                lines.append(f"| `{img['image']}` | {p_desc} | {i_desc} | {pair['iou']:.4f} | {pass_txt} | {diff_txt} |")
            for u in img["unmatched_primary"]:
                lines.append(f"| `{img['image']}` | {u['label']}({u['seat']}) | *(missing)* | — | — | unmatched_primary |")
            for u in img["unmatched_independent"]:
                lines.append(f"| `{img['image']}` | *(missing)* | {u['label']}({u['seat']}) | — | — | unmatched_independent |")
        lines.append("")

    pose = report.get("pose")
    if pose:
        lines.extend(["## Pose 17 Comparison", ""])
        if pose["status"] != "compared":
            lines.append(f"- Status: `{pose['status']}`")
            lines.append("")
        else:
            ps = pose["summary"]
            lines.extend([
                f"- Images compared: **{ps['n_images_compared']}** | Matched skeletons: **{ps['n_matched_skeletons']}** | Unmatched: **{ps['n_unmatched_skeletons']}**",
                f"- Overall state agreement: **{ps['overall_state_agreement_rate']}**",
                f"- All in-frame keypoints Euclidean dist (mean / max): **{ps['mean_euclidean_dist_px']} px** / **{ps['max_euclidean_dist_px']} px**",
                f"- Both-visible keypoints Euclidean dist (mean / max): **{ps['visible_mean_dist_px']} px** / **{ps['visible_max_dist_px']} px**",
                "",
                "| Image | Seat | Scope (P / I) | State Agree | Mean Dist (px) | Max Dist (px) | Keypoint Alerts (state diff or >tol) |",
                "|---|---|---|---:|---:|---:|---|",
            ])
            for sk in pose["skeletons"]:
                alerts = []
                for kp in sk["keypoints"]:
                    parts = []
                    if kp["state_diff"]:
                        parts.append(f"{kp['primary_state']}->{kp['independent_state']}")
                    if kp["within_tol"] is False and kp["euclidean_dist_px"] is not None:
                        parts.append(f"{kp['euclidean_dist_px']}px")
                    if parts:
                        alerts.append(f"#{kp['id']}({','.join(parts)})")
                alert_str = "; ".join(alerts) if alerts else "none"
                lines.append(
                    f"| `{sk['image']}` | `{sk['seat']}` | {sk['primary_scope']} / {sk['independent_scope']} | "
                    f"{sk['n_state_match']}/17 | {sk['mean_euclidean_dist_px']} | {sk['max_euclidean_dist_px']} | {alert_str} |"
                )
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def shadow_lift_image(img: Image.Image, gamma: float = 0.42) -> Image.Image:
    """Apply gamma shadow-lift for inspecting dark cabin frames."""
    arr = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0
    lifted = np.clip((arr ** gamma) * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(lifted, mode="RGB")


def _point_color(pid: int | None) -> tuple[int, int, int]:
    if pid == 1:
        return (255, 214, 0)       # nose: yellow
    if pid is not None and pid % 2 == 0:
        return (0, 229, 255)       # even = image-right: cyan
    return (255, 109, 0)           # odd = image-left: orange


def draw_annotations_on_image(
    img: Image.Image,
    boxes: list[dict],
    poses: list[dict],
    *,
    title: str | None = None,
) -> Image.Image:
    """Render OMS boxes + attributes and Pose 17 skeletons with 1-based IDs."""
    canvas = img.convert("RGB").copy()
    draw = ImageDraw.Draw(canvas)
    font = _load_font(12)
    small_font = _load_font(11)

    for idx, box in enumerate(boxes):
        x1, y1, x2, y2 = (float(v) for v in box["bbox"])
        color = BOX_COLORS.get(box["label"], (255, 255, 255))
        draw.rectangle([x1, y1, x2, y2], outline=color, width=3)

        seat = box.get("seat") or "?"
        occ = "occ" if box.get("occluded") else "vis"
        if box["label"] == "person":
            tag = f"{box['label']} {seat} {box.get('age')}/{box.get('belt')} rev={box.get('can_review')} {occ}"
        else:
            tag = f"{box['label']} {seat} {occ}"

        tw = draw.textlength(tag, font=font)
        ty = max(2, int(y1) - 18)
        if ty < 22 and title:
            ty = int(y1) + 4 + (idx % 2) * 18
        tx = max(2, min(int(x1), canvas.width - int(tw) - 10))
        draw.rectangle([tx, ty, tx + tw + 8, ty + 16], fill=(15, 20, 28))
        draw.text((tx + 4, ty + 1), tag, fill=color, font=font)

    for pose in poses:
        pts_by_id = {pt["id"]: pt for pt in pose["points"] if pt.get("id") is not None}
        for a, b in SKELETON_EDGES:
            pa = pts_by_id.get(a)
            pb = pts_by_id.get(b)
            if not pa or not pb:
                continue
            if pa.get("state") == "outside" or pb.get("state") == "outside":
                continue
            if pa.get("x") is None or pb.get("x") is None:
                continue
            edge_color = (255, 109, 0) if (a % 2 == 1 and b % 2 == 1) else (0, 229, 255) if (a % 2 == 0 and b % 2 == 0) else (220, 230, 240)
            draw.line([(float(pa["x"]), float(pa["y"])), (float(pb["x"]), float(pb["y"]))], fill=edge_color, width=2)

        for pid in sorted(pts_by_id):
            pt = pts_by_id[pid]
            if pt.get("state") == "outside" or pt.get("x") is None:
                continue
            x, y = float(pt["x"]), float(pt["y"])
            color = _point_color(pid)
            r = 4
            if pt.get("state") == "occluded":
                draw.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], outline=color, fill=(20, 20, 20), width=2)
                label_txt = f"{pid}*"
            else:
                draw.ellipse([x - r, y - r, x + r, y + r], fill=color, outline=(0, 0, 0), width=1)
                label_txt = str(pid)
            draw.text((x + 5, y - 7), label_txt, fill=(0, 0, 0), font=small_font)
            draw.text((x + 4, y - 8), label_txt, fill=color, font=small_font)

        seat = pose.get("seat") or "?"
        scope = pose_scope(pose["points"])
        n_vis = sum(1 for pt in pose["points"] if pt.get("state") == "visible")
        badge = f"POSE {seat} {scope} ({n_vis}/17 vis)"
        vis_pts = [pt for pt in pose["points"] if pt.get("state") != "outside" and pt.get("x") is not None]
        if vis_pts:
            bx = max(4, min(canvas.width - 220, int(min(float(pt["x"]) for pt in vis_pts))))
            by = max(24, int(min(float(pt["y"]) for pt in vis_pts)) - 22)
            bw = draw.textlength(badge, font=small_font)
            draw.rectangle([bx, by, bx + bw + 8, by + 15], fill=(25, 10, 35))
            draw.text((bx + 4, by + 1), badge, fill=(255, 235, 59), font=small_font)

    if title:
        tw = draw.textlength(title, font=font)
        draw.rectangle([0, 0, max(int(tw) + 16, 260), 20], fill=(12, 16, 22))
        draw.text((6, 3), title, fill=(245, 248, 250), font=font)

    return canvas


def render_overlays(
    *,
    image_names: list[str],
    images_dir: Path,
    overlay_out: Path,
    primary_boxes_by_name: dict[str, list[dict]],
    primary_poses_by_name: dict[str, list[dict]],
    indep_boxes_by_name: dict[str, list[dict]],
    indep_poses_by_name: dict[str, list[dict]],
    shadow_lift_mean_threshold: float = 45.0,
) -> dict[str, list[Path]]:
    """Render Primary overlays, shadow-lifted dark-frame overlays, and side-by-side comparisons."""
    primary_dir = overlay_out / "primary"
    lifted_dir = overlay_out / "shadow_lifted"
    compare_dir = overlay_out / "compare"
    for folder in (primary_dir, lifted_dir, compare_dir):
        folder.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, list[Path]] = {"primary": [], "shadow_lifted": [], "compare": []}
    indep_names = set(indep_boxes_by_name) | set(indep_poses_by_name)

    for name in image_names:
        img_path = images_dir / name
        if not img_path.is_file():
            continue
        raw = Image.open(img_path).convert("RGB")
        stem = Path(name).stem
        p_boxes = primary_boxes_by_name.get(name, [])
        p_poses = primary_poses_by_name.get(name, [])

        primary_img = draw_annotations_on_image(raw, p_boxes, p_poses, title=f"{name} | PRIMARY")
        p_out = primary_dir / f"{stem}.png"
        primary_img.save(p_out)
        outputs["primary"].append(p_out)

        mean_luma = float(np.asarray(raw.convert("L"), dtype=np.float32).mean())
        if mean_luma < shadow_lift_mean_threshold:
            lifted_raw = shadow_lift_image(raw)
            lifted_img = draw_annotations_on_image(
                lifted_raw, p_boxes, p_poses, title=f"{name} | SHADOW-LIFTED (mean={mean_luma:.1f})",
            )
            l_out = lifted_dir / f"{stem}_lifted.png"
            lifted_img.save(l_out)
            outputs["shadow_lifted"].append(l_out)

        if name in indep_names:
            i_boxes = indep_boxes_by_name.get(name, [])
            i_poses = indep_poses_by_name.get(name, [])
            indep_img = draw_annotations_on_image(raw, i_boxes, i_poses, title=f"{name} | INDEPENDENT (Phong)")
            side = Image.new("RGB", (primary_img.width + indep_img.width, primary_img.height))
            side.paste(primary_img, (0, 0))
            side.paste(indep_img, (primary_img.width, 0))
            c_out = compare_dir / f"{stem}_compare.png"
            side.save(c_out)
            outputs["compare"].append(c_out)

    return outputs


def run_audit(
    *,
    primary_oms: Path,
    indep_oms: Path | None,
    primary_pose: Path | None,
    indep_pose: Path | None,
    manifest_path: Path | None,
    images_dir: Path,
    thresholds_path: Path,
    diff_out: Path,
    overlay_out: Path,
    min_iou: float = 0.5,
    shadow_lift_mean_threshold: float = 45.0,
) -> dict[str, Any]:
    """Run the full comparison and overlay generation pipeline."""
    manifest = load_manifest_by_name(manifest_path)
    thresholds = yaml.safe_load(thresholds_path.read_text(encoding="utf-8"))

    p_oms_payload = normalize_xml(primary_oms, manifest, reject_metadata=False)
    i_oms_payload = normalize_xml(indep_oms, manifest, reject_metadata=False) if indep_oms else None
    p_pose_payload = normalize_xml(primary_pose, manifest, reject_metadata=False) if primary_pose else None
    i_pose_payload = normalize_xml(indep_pose, manifest, reject_metadata=False) if indep_pose else None

    oms_report = compare_oms(p_oms_payload, i_oms_payload, thresholds, min_iou=min_iou) if i_oms_payload else None
    pose_report = compare_poses(p_pose_payload, i_pose_payload, thresholds) if i_pose_payload else None

    report = {
        "sources": {
            "primary_oms": str(primary_oms),
            "independent_oms": None if not indep_oms else str(indep_oms),
            "primary_pose": None if not primary_pose else str(primary_pose),
            "independent_pose": None if not indep_pose else str(indep_pose),
        },
        "oms": oms_report,
        "pose": pose_report,
    }

    diff_out.mkdir(parents=True, exist_ok=True)
    (diff_out / "diff_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    (diff_out / "diff_report.md").write_text(format_markdown_report(report), encoding="utf-8")

    _, p_boxes_map, _ = _group_by_image(p_oms_payload)
    _, _, p_poses_map = _group_by_image(p_pose_payload) if p_pose_payload else ({}, {}, {})
    _, i_boxes_map, _ = _group_by_image(i_oms_payload) if i_oms_payload else ({}, {}, {})
    _, _, i_poses_map = _group_by_image(i_pose_payload) if i_pose_payload else ({}, {}, {})

    image_names = list(manifest.keys()) if manifest else [img["file_name"] for img in p_oms_payload["images"]]
    rendered = render_overlays(
        image_names=image_names,
        images_dir=images_dir,
        overlay_out=overlay_out,
        primary_boxes_by_name=p_boxes_map,
        primary_poses_by_name=p_poses_map,
        indep_boxes_by_name=i_boxes_map,
        indep_poses_by_name=i_poses_map,
        shadow_lift_mean_threshold=shadow_lift_mean_threshold,
    )
    report["rendered_counts"] = {k: len(v) for k, v in rendered.items()}
    return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Double-annotation OMS & Pose 17 audit tool.")
    parser.add_argument("--primary-oms", required=True, type=Path, help="Primary OMS CVAT 1.1 XML")
    parser.add_argument("--indep-oms", type=Path, default=None, help="Independent OMS CVAT 1.1 XML")
    parser.add_argument("--primary-pose", type=Path, default=None, help="Primary Pose 17 CVAT 1.1 XML")
    parser.add_argument("--indep-pose", type=Path, default=None, help="Independent Pose 17 CVAT 1.1 XML")
    parser.add_argument("--manifest", type=Path, default=Path("qc/pack_manifest.jsonl"), help="Pack manifest JSONL")
    parser.add_argument("--images-dir", type=Path, default=Path("data/images"), help="Directory of JPEG images")
    parser.add_argument("--thresholds", type=Path, default=Path("config/thresholds.yaml"), help="Thresholds YAML")
    parser.add_argument("--diff-out", type=Path, default=Path("work/phong_diff"), help="Output dir for JSON + MD diff")
    parser.add_argument("--overlay-out", type=Path, default=Path("work/audit_overlays"), help="Output dir for overlays")
    parser.add_argument("--min-iou", type=float, default=0.5, help="Minimum IoU for matching boxes")
    parser.add_argument(
        "--shadow-lift-mean-threshold",
        type=float,
        default=45.0,
        help="Render shadow-lifted overlay for images with mean luma below this threshold",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = run_audit(
        primary_oms=args.primary_oms,
        indep_oms=args.indep_oms,
        primary_pose=args.primary_pose,
        indep_pose=args.indep_pose,
        manifest_path=args.manifest if args.manifest.exists() else None,
        images_dir=args.images_dir,
        thresholds_path=args.thresholds,
        diff_out=args.diff_out,
        overlay_out=args.overlay_out,
        min_iou=args.min_iou,
        shadow_lift_mean_threshold=args.shadow_lift_mean_threshold,
    )
    print(json.dumps({
        "oms": None if not report["oms"] else report["oms"]["summary"],
        "pose": None if not report["pose"] else report["pose"]["summary"],
        "rendered_counts": report["rendered_counts"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
