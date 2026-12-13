#!/usr/bin/env python3
"""
图件护栏：把 modules/figures.md 里能机器判定的规则变成硬检查。

用法：
  python scripts/figures.py palettes                 打印内置无障碍色板十六进制值
  python scripts/figures.py init <workspace>         生成 figures/manifest.json 骨架
  python scripts/figures.py check <workspace>        校验全部图件，阻断项非零退出

它检查什么（见 modules/figures.md）：
  - 三类图齐全：roadmap 线路图 / schematic 示意图 / data 数据图（示意图可显式声明不需要+理由）
  - 数据图只用无障碍色板，禁止 jet/rainbow；多系列必须有颜色之外的冗余通道
  - 系列数 >6 判为应拆图；示意图必须标 conceptual + “概念示意/Conceptual”
  - source_data / script / outputs 文件真实存在，且至少一个矢量输出
  - visual_review 必须给出 reviewed_by + reviewed_at，绑定最终排版宽度和当前输出 SHA-256
  - 数据图必须形成 source_data(结果目录) -> script -> outputs 的可复现链

它不检查什么（明确边界）：
  - 不能判断图好不好看、坐标轴标得对不对、数字与正文是否一致——这些必须人眼过。
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

# ---------- 无障碍色板（科学公认；Okabe-Ito 2008；Paul Tol colour schemes） ----------
PALETTES = {
    "okabe-ito": ["#000000", "#E69F00", "#56B4E9", "#009E73", "#F0E442",
                  "#0072B2", "#D55E00", "#CC79A7"],
    "tol-bright": ["#4477AA", "#66CCEE", "#228833", "#CCBB44", "#EE6677",
                   "#AA3377", "#BBBBBB"],
    "tol-muted": ["#CC6677", "#332288", "#DDCC77", "#117733", "#88CCEE",
                  "#882255", "#44AA99", "#999933", "#AA4499"],
    "tol-high-contrast": ["#004488", "#DDAA33", "#BB5566"],
    # 感知均匀的连续/顺序色板（matplotlib 内置，这里只登记名字）
    "viridis": "<sequential, matplotlib>",
    "cividis": "<sequential, matplotlib, color-vision-deficiency friendly>",
    "magma": "<sequential, matplotlib>",
    "plasma": "<sequential, matplotlib>",
    "inferno": "<sequential, matplotlib>",
}
FORBIDDEN_PALETTES = {"jet", "rainbow", "hsv", "gist_rainbow", "gist_ncar", "nipy_spectral"}
REDUNDANT_CHANNELS = {"marker shape", "line style", "hatching", "direct label",
                      "marker", "linestyle", "shape"}
VECTOR_SUFFIX = {".pdf", ".svg", ".eps"}
MAX_SERIES = 6
FINAL_SIZE_TOLERANCE_MM = 0.1
CONCEPT_WORDS = ("概念示意", "概念图", "示意", "conceptual", "schematic", "illustration")
EDITABLE_FIGURE_FORMATS = {"svg", "drawio", "pptx"}
SEMANTIC_OBJECT_KINDS = {"node", "group", "label", "connector"}
CONTENT_DISPOSITIONS = {"retained", "merged", "omitted"}


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return None


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cmd_palettes(_):
    print("无障碍分类色板（按顺序取前 k 个，不要跳取；≤8 类首选 okabe-ito）\n")
    for name in ("okabe-ito", "tol-bright", "tol-muted", "tol-high-contrast"):
        colors = PALETTES[name]
        print(f"{name}（{len(colors)} 色）")
        for i, c in enumerate(colors):
            print(f"  {i+1}. {c}")
        print()
    print("顺序/连续数据用：viridis / cividis（色盲友好）/ magma / plasma / inferno")
    print("禁止：jet / rainbow / hsv / gist_rainbow —— 感知不均匀且对色盲不友好")
    print("\n多系列（>1）必须再加一个颜色之外的通道：marker shape / line style / "
          "hatching / direct label。")


def cmd_init(ws):
    target = ws / "figures" / "manifest.json"
    if target.exists():
        print(f"已存在 {target}，不覆盖。")
        return
    skeleton = {
        "_说明": "每张图一条；type∈roadmap/schematic/data；outputs 至少一个矢量(pdf/svg/eps)；"
                "先填稿件最终排版 target_width_mm，再按该宽度人看并填 reviewed_width_mm、"
                "reviewed_by/reviewed_at 与每个输出的 SHA-256；脚本只查声明和当前文件绑定，"
                "不替你看图。",
        "schematic_not_needed_reason": None,
        "figures": [
            {"id": "fig-roadmap", "type": "roadmap", "title": "", "version": "planned",
             "source_data": [], "script": "", "axes": {}, "colors": {},
             "editable_artifact": {
                 "source": "figures/roadmap.svg", "format": "svg",
                 "objects": [
                     {"object_id": "input", "kind": "node"},
                     {"object_id": "method", "kind": "node"},
                     {"object_id": "input-to-method", "kind": "connector",
                      "source_id": "input", "target_id": "method"},
                 ],
                 "content_ledger": {
                     "source_object_ids": ["input", "method", "input-to-method"],
                     "entries": [
                         {"source_id": "input", "action": "retained",
                          "target_id": "input"},
                         {"source_id": "method", "action": "retained",
                          "target_id": "method"},
                         {"source_id": "input-to-method", "action": "retained",
                          "target_id": "input-to-method"},
                     ],
                 },
             },
             "caption": "", "conceptual": False, "target_width_mm": None, "outputs": [],
             "visual_review": {"status": "pending", "reviewed_by": None,
                               "reviewed_at": None, "reviewed_width_mm": None,
                               "output_sha256": {},
                               "notes": None}, "notes": ""},
            {"id": "fig-schematic", "type": "schematic", "title": "",
             "source_data": [], "script": "", "axes": {}, "colors": {},
             "editable_artifact": {
                 "source": "figures/schematic.svg", "format": "svg",
                 "objects": [
                     {"object_id": "component-a", "kind": "node"},
                     {"object_id": "component-b", "kind": "node"},
                     {"object_id": "a-to-b", "kind": "connector",
                      "source_id": "component-a", "target_id": "component-b"},
                 ],
                 "content_ledger": {
                     "source_object_ids": ["component-a", "component-b", "a-to-b"],
                     "entries": [
                         {"source_id": "component-a", "action": "retained",
                          "target_id": "component-a"},
                         {"source_id": "component-b", "action": "retained",
                          "target_id": "component-b"},
                         {"source_id": "a-to-b", "action": "retained",
                          "target_id": "a-to-b"},
                     ],
                 },
             },
             "caption": "概念示意（Conceptual illustration），非观测结果。",
             "conceptual": True, "target_width_mm": None, "outputs": [],
             "visual_review": {"status": "pending", "reviewed_by": None,
                               "reviewed_at": None, "reviewed_width_mm": None,
                               "output_sha256": {},
                               "notes": None}, "notes": ""},
            {"id": "fig1", "type": "data", "title": "",
             "source_data": ["analysis/results/<your-result>.csv"],
             "script": "figures/plot_fig1.py",
             "axes": {"x": "<量 (单位)>", "y": "<量 (单位)>"}, "colorbar": None,
             "masks": "缺测如何处理",
             "colors": {"palette": "okabe-ito", "n_series": 2,
                        "redundant_encoding": "marker shape"},
             "uncertainty": {"type": "SD|SE|CI|none", "sampling_unit": "<per event/orbit/...>"},
             "caption": "", "conceptual": False, "target_width_mm": None,
             "outputs": ["figures/fig1.pdf", "figures/fig1.png"],
             "visual_review": {"status": "pending", "reviewed_by": None,
                               "reviewed_at": None, "reviewed_width_mm": None,
                               "output_sha256": {},
                               "notes": None}, "notes": ""},
        ],
    }
    save(target, skeleton)
    print(f"已生成骨架：{target}")
    print("填好后运行 python scripts/figures.py check <workspace>")


def _exists(ws, rel):
    if not rel:
        return False
    try:
        p = (ws / rel).resolve()
        return p.is_relative_to(ws.resolve()) and p.exists()
    except (TypeError, ValueError, OSError):
        return False


def _resolved_file(ws, rel):
    if not rel:
        return None
    try:
        path = (ws / rel).resolve()
        if path.is_relative_to(ws.resolve()) and path.is_file():
            return path
    except (TypeError, ValueError, OSError):
        pass
    return None


def _sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _is_sha256(value):
    return (isinstance(value, str) and len(value) == 64
            and value == value.lower()
            and all(char in "0123456789abcdef" for char in value))


def _is_positive_number(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(float(value)) and value > 0)


def _check_editable_artifact(ws, fig):
    """校验路线图/示意图的可选可编辑源与稳定语义对象。"""
    errors, warnings = [], []
    fid = fig.get("id", "<无id>")
    artifact = fig.get("editable_artifact")
    if artifact is None:
        warnings.append(f"[{fid}] 缺 editable_artifact，无法检查局部对象级修订")
        return errors, warnings
    if not isinstance(artifact, dict):
        errors.append(f"[{fid}] editable_artifact 应为对象")
        return errors, warnings

    source = artifact.get("source")
    fmt = artifact.get("format")
    if fmt not in EDITABLE_FIGURE_FORMATS:
        errors.append(
            f"[{fid}] editable_artifact.format 必须是 "
            f"{sorted(EDITABLE_FIGURE_FORMATS)} 之一"
        )
    source_path = _resolved_file(ws, source)
    if source_path is None:
        errors.append(f"[{fid}] 可编辑源文件不存在或越出工作区：{source!r}")
    elif fmt in EDITABLE_FIGURE_FORMATS and source_path.suffix.lower() != f".{fmt}":
        errors.append(f"[{fid}] 可编辑源扩展名与 format={fmt!r} 不一致")

    objects = artifact.get("objects")
    if not isinstance(objects, list) or not objects:
        errors.append(f"[{fid}] editable_artifact.objects 必须是非空列表")
        return errors, warnings
    object_ids = []
    for obj in objects:
        if not isinstance(obj, dict):
            errors.append(f"[{fid}] semantic object 条目必须是对象")
            continue
        object_id = obj.get("object_id")
        kind = obj.get("kind")
        if not isinstance(object_id, str) or not object_id.strip():
            errors.append(f"[{fid}] semantic object 缺稳定 object_id")
            continue
        object_ids.append(object_id)
        if kind not in SEMANTIC_OBJECT_KINDS:
            errors.append(f"[{fid}] 对象 {object_id!r} 的 kind={kind!r} 不合法")
    duplicates = sorted({item for item in object_ids if object_ids.count(item) > 1})
    if duplicates:
        errors.append(f"[{fid}] semantic object ID 重复：{duplicates}")
    known_ids = set(object_ids)
    for obj in objects:
        if not isinstance(obj, dict) or obj.get("kind") != "connector":
            continue
        object_id = obj.get("object_id")
        for endpoint in ("source_id", "target_id"):
            target = obj.get(endpoint)
            if target not in known_ids:
                errors.append(
                    f"[{fid}] 连接对象 {object_id!r} 的 {endpoint}={target!r} "
                    "未指向已登记对象"
                )

    ledger = artifact.get("content_ledger")
    if ledger is None:
        warnings.append(f"[{fid}] 缺 content_ledger，无法检查图件压缩是否静默丢失对象")
        return errors, warnings
    if not isinstance(ledger, dict):
        errors.append(f"[{fid}] content_ledger 应为对象")
        return errors, warnings

    source_ids = ledger.get("source_object_ids")
    entries = ledger.get("entries")
    if (not isinstance(source_ids, list) or not source_ids
            or any(not isinstance(item, str) or not item.strip() for item in source_ids)):
        errors.append(f"[{fid}] content_ledger.source_object_ids 应为非空字符串列表")
        return errors, warnings
    duplicate_sources = sorted({item for item in source_ids if source_ids.count(item) > 1})
    if duplicate_sources:
        errors.append(f"[{fid}] content_ledger 源对象 ID 重复：{duplicate_sources}")
    if not isinstance(entries, list):
        errors.append(f"[{fid}] content_ledger.entries 应为列表")
        return errors, warnings

    source_set = set(source_ids)
    accounted = []
    for entry in entries:
        if not isinstance(entry, dict):
            errors.append(f"[{fid}] content_ledger 处置条目应为对象")
            continue
        source_id = entry.get("source_id")
        action = entry.get("action")
        if not isinstance(source_id, str) or not source_id.strip():
            errors.append(f"[{fid}] content_ledger 处置条目缺 source_id")
            continue
        accounted.append(source_id)
        if source_id not in source_set:
            errors.append(f"[{fid}] content_ledger 引用了未登记源对象 {source_id!r}")
        if action not in CONTENT_DISPOSITIONS:
            errors.append(f"[{fid}] 源对象 {source_id!r} 的 action={action!r} 不合法")
            continue
        if action in ("retained", "merged"):
            target_id = entry.get("target_id")
            if target_id not in known_ids:
                errors.append(f"[{fid}] 源对象 {source_id!r} 的 target_id={target_id!r} 未登记")
            if action == "merged" and not str(entry.get("reason") or "").strip():
                errors.append(f"[{fid}] 合并源对象 {source_id!r} 必须写 reason")
        else:
            if not str(entry.get("reason") or "").strip():
                errors.append(f"[{fid}] 省略源对象 {source_id!r} 必须写 reason")
            evidence_bearing = entry.get("evidence_bearing")
            if not isinstance(evidence_bearing, bool):
                errors.append(f"[{fid}] 省略源对象 {source_id!r} 必须声明布尔 evidence_bearing")
            elif evidence_bearing and entry.get("author_approved") is not True:
                errors.append(f"[{fid}] 省略承载证据的对象 {source_id!r} 必须 author_approved=true")

    duplicate_entries = sorted({item for item in accounted if accounted.count(item) > 1})
    if duplicate_entries:
        errors.append(f"[{fid}] content_ledger 重复处置源对象：{duplicate_entries}")
    missing = sorted(source_set - set(accounted))
    if missing:
        errors.append(f"[{fid}] content_ledger 未处置源对象：{missing}")
    return errors, warnings


def check_one(ws, fig):
    """返回 (errors 阻断, warnings 建议)。"""
    if not isinstance(fig, dict):
        return ["图件条目必须是对象"], []
    errors, warnings = [], []
    fid = fig.get("id", "<无id>")
    ftype = fig.get("type")
    if ftype not in ("roadmap", "schematic", "data"):
        errors.append(f"[{fid}] type 必须是 roadmap/schematic/data，当前 {ftype!r}")
        return errors, warnings
    if not fig.get("caption"):
        errors.append(f"[{fid}] 缺 caption（图注必须自足）")

    outputs = fig.get("outputs") or []
    if not outputs:
        errors.append(f"[{fid}] 缺 outputs")
    else:
        missing = [o for o in outputs if not _exists(ws, o)]
        if missing:
            errors.append(f"[{fid}] 输出文件不存在：{missing}")
        if not any(Path(str(o)).suffix.lower() in VECTOR_SUFFIX for o in outputs):
            errors.append(f"[{fid}] 至少需要一个矢量输出 pdf/svg/eps，当前 {outputs}")

    # 人眼视觉审查证据
    vr = fig.get("visual_review") or {}
    if not isinstance(vr, dict):
        errors.append(f"[{fid}] visual_review 应为对象（status/reviewed_by/reviewed_at）")
    else:
        status = vr.get("status")
        if status == "passed":
            if not vr.get("reviewed_by") or not vr.get("reviewed_at"):
                errors.append(f"[{fid}] visual_review=passed 但缺 reviewed_by/reviewed_at"
                              "（不许凭文件存在填 passed）")
            target_width = fig.get("target_width_mm")
            reviewed_width = vr.get("reviewed_width_mm")
            if not _is_positive_number(target_width):
                errors.append(f"[{fid}] 缺正数 target_width_mm（稿件中的最终排版宽度，单位 mm）")
            if not _is_positive_number(reviewed_width):
                errors.append(f"[{fid}] visual_review=passed 但缺正数 reviewed_width_mm")
            elif (_is_positive_number(target_width)
                  and abs(float(reviewed_width) - float(target_width))
                  > FINAL_SIZE_TOLERANCE_MM):
                errors.append(
                    f"[{fid}] reviewed_width_mm={reviewed_width} 与 "
                    f"target_width_mm={target_width} 不一致（容差 "
                    f"{FINAL_SIZE_TOLERANCE_MM} mm）；请按最终排版尺寸重新审查"
                )
            output_hashes = vr.get("output_sha256")
            if not isinstance(output_hashes, dict):
                errors.append(f"[{fid}] visual_review=passed 但缺 output_sha256 对象"
                              "（审查必须绑定当前输出文件）")
                output_hashes = {}
            declared_outputs = {o for o in outputs if isinstance(o, str) and o}
            for output in outputs:
                if not isinstance(output, str) or not output:
                    continue
                path = _resolved_file(ws, output)
                if path is None:
                    continue
                expected = output_hashes.get(output)
                if not _is_sha256(expected):
                    errors.append(f"[{fid}] {output} 缺人眼审查时记录的 lowercase SHA-256")
                elif expected != _sha256(path):
                    errors.append(f"[{fid}] {output} 在人眼审查后已变化，必须重新审查并更新哈希")
            extras = sorted(str(key) for key in output_hashes if key not in declared_outputs)
            if extras:
                warnings.append(f"[{fid}] visual_review 含未声明输出的哈希：{extras}")
        elif status != "pending":
            warnings.append(f"[{fid}] visual_review.status 建议为 pending/passed，当前 {status!r}")
        if status != "passed":
            errors.append(f"[{fid}] 尚未完成人眼视觉审查（visual_review.status != passed）")

    if ftype == "roadmap":
        editable_errors, editable_warnings = _check_editable_artifact(ws, fig)
        errors += editable_errors
        warnings += editable_warnings
        if fig.get("version") not in ("planned", "actual"):
            warnings.append(f"[{fid}] roadmap 建议标 version=planned/actual")
        # 主路径/替代路径属于人眼判断，脚本只要求有 source_data 或 script 之一说明可复现
        if not (fig.get("source_data") or fig.get("script")):
            warnings.append(f"[{fid}] roadmap 建议记录数据来源或绘制脚本，便于计划版/实际版比对")

    if ftype == "schematic":
        editable_errors, editable_warnings = _check_editable_artifact(ws, fig)
        errors += editable_errors
        warnings += editable_warnings
        text = f"{fig.get('caption','')} {fig.get('notes','')}".lower()
        if not fig.get("conceptual") or not any(w.lower() in text for w in CONCEPT_WORDS):
            errors.append(f"[{fid}] 示意图必须 conceptual=true 且图注/notes 标明“概念示意/Conceptual”，"
                          "不得冒充观测结果")

    if ftype == "data":
        # 可复现链：source_data -> script -> outputs
        srcs = fig.get("source_data") or []
        if not srcs:
            errors.append(f"[{fid}] 数据图缺 source_data（不准用生成式工具造数据图）")
        else:
            miss = [s for s in srcs if not _exists(ws, s)]
            if miss:
                errors.append(f"[{fid}] source_data 不存在：{miss}")
            outside = [s for s in srcs if not str(s).startswith(("analysis/results", "inputs",
                                                                 "evidence", "private-corpus"))]
            if outside:
                warnings.append(f"[{fid}] source_data 不在结果/输入登记目录下：{outside}"
                                "（确认不是手工改过数字的文件）")
        if not fig.get("script") or not _exists(ws, fig["script"]):
            errors.append(f"[{fid}] 数据图缺可运行的绘图脚本 script（文件需真实存在）")

        colors = fig.get("colors") or {}
        pal = (colors.get("palette") or "").strip().lower()
        if pal in FORBIDDEN_PALETTES:
            errors.append(f"[{fid}] 禁用色板 {pal}（感知不均匀/色盲不友好），换 okabe-ito/tol/viridis")
        elif pal and pal not in PALETTES:
            warnings.append(f"[{fid}] 色板 {pal!r} 不在登记的无障碍名单内，需自行证明色盲可辨")
        elif not pal:
            errors.append(f"[{fid}] 数据图未指定 colors.palette")

        n_series = colors.get("n_series")
        if not isinstance(n_series, int) or n_series < 1:
            errors.append(f"[{fid}] colors.n_series 应为 ≥1 的整数")
        else:
            if n_series > MAX_SERIES:
                errors.append(f"[{fid}] {n_series} 个系列 > {MAX_SERIES}，应拆图，不要继续加颜色")
            if n_series > 1:
                ch = (colors.get("redundant_encoding") or "").strip().lower()
                if ch not in REDUNDANT_CHANNELS:
                    errors.append(f"[{fid}] {n_series} 个系列只靠颜色区分，必须加冗余通道"
                                  "（marker shape/line style/hatching/direct label）")

        unc = fig.get("uncertainty") or {}
        if not unc.get("type") or not unc.get("sampling_unit"):
            errors.append(f"[{fid}] 数据图缺 uncertainty.type/sampling_unit"
                          "（没有误差也要显式写 none 并说明）")

    return errors, warnings


def cmd_check(ws):
    manifest = load(ws / "figures" / "manifest.json")
    if not manifest:
        print("⛔ 找不到 figures/manifest.json，先运行 figures.py init。")
        sys.exit(2)
    figs = manifest.get("figures") or []
    if not isinstance(figs, list) or not figs:
        print("⛔ manifest 里没有任何图。")
        sys.exit(1)

    all_errors, all_warnings = [], []
    for index, fig in enumerate(figs, 1):
        e, w = check_one(ws, fig)
        all_errors += [f"第 {index} 项：{err}" if not isinstance(fig, dict) else err for err in e]
        all_warnings += w

    types = {f.get("type") for f in figs if isinstance(f, dict)}
    if "roadmap" not in types:
        all_errors.append("缺科研线路图 roadmap（P1 草图、P4 定稿）")
    if "data" not in types:
        all_errors.append("缺数据图 data")
    if "schematic" not in types:
        reason = manifest.get("schematic_not_needed_reason")
        if not reason or not str(reason).strip():
            all_errors.append("缺原理示意图 schematic；若确不需要，"
                              "在 manifest.schematic_not_needed_reason 写明理由")
        else:
            all_warnings.append(f"已声明不需要示意图：{reason}")

    print("=" * 60)
    print("📊 图件护栏检查（scripts/figures.py）")
    print("=" * 60)
    if all_warnings:
        print("\n⚠️ 建议（不阻断）：")
        for w in all_warnings:
            print(f"   · {w}")
    if all_errors:
        print("\n⛔ 阻断项（必须处理，人眼审查无法由脚本替代）：")
        for e in all_errors:
            print(f"   ❌ {e}")
        print(f"\n共 {len(all_errors)} 项阻断、{len(all_warnings)} 项建议。")
        sys.exit(1)
    print(f"\n✅ 机器可查项全部通过（{len(figs)} 张图），{len(all_warnings)} 项建议。")
    print("提醒：脚本只验证文件链与审查证据，图是否科学、美观、数字一致，仍需人眼核对。")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("palettes")
    si = sub.add_parser("init"); si.add_argument("workspace")
    sc = sub.add_parser("check"); sc.add_argument("workspace")
    a = ap.parse_args()
    if a.cmd == "palettes":
        cmd_palettes(None)
    elif a.cmd == "init":
        cmd_init(Path(a.workspace))
    else:
        cmd_check(Path(a.workspace))


if __name__ == "__main__":
    main()
