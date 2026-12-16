"""Tests for the hard-guardrail scripts: progress gates, topic scoring,
reading cards. No network. Synthetic fixtures in temp dirs only."""
import json
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import progress       # noqa: E402
import topic_score    # noqa: E402
import reading        # noqa: E402


def write(ws, rel, obj):
    p = ws / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(obj, (dict, list)):
        p.write_text(json.dumps(obj, ensure_ascii=False), encoding='utf-8')
    else:
        p.write_text(obj, encoding='utf-8')


class ProgressGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self.tmp.name)
        self.thr = dict(progress.DEFAULT_THRESHOLDS)

    def tearDown(self):
        self.tmp.cleanup()

    def test_empty_workspace_p0_not_done(self):
        results = progress.check_p0(self.ws, self.thr)
        self.assertFalse(all(ok for ok, _, _ in results))

    def test_empty_workspace_blocks_entering_p2(self):
        report = progress.evaluate(self.ws, self.thr)
        # Entering P2 requires P0 and P1 both fully passed.
        for pid in ("P0", "P1"):
            self.assertFalse(all(ok for ok, _, _ in report[pid]["results"]))

    def test_p0_passes_when_artifacts_have_real_content(self):
        write(self.ws, "prep-checklist.md",
              "- [x] 工具\n- [x] 环境\n- [x] 数据访问\n- [x] 账号\n- [x] 备份")
        write(self.ws, "domain-map.md", "领域地图" * 80)
        write(self.ws, "plan.md", "第一个月读文献，第二个月跑数据，第三个月出图。" * 5)
        write(self.ws, "evidence.json",
              {"evidence": [
                  {"is_core_reading": True, "reading_card": "reading-cards/a.md"},
                  {"is_core_reading": True, "reading_card": "reading-cards/b.md"}]})
        results = progress.check_p0(self.ws, self.thr)
        failed = [n for ok, n, _ in results if not ok]
        self.assertEqual(failed, [], f"P0 should pass, failed: {failed}")

    def test_empty_checklist_does_not_count(self):
        # A checklist file with zero boxes is not completion.
        write(self.ws, "prep-checklist.md", "# 清单\n还没填")
        results = progress.check_p0(self.ws, self.thr)
        names = {n: ok for ok, n, _ in results}
        self.assertFalse(names["P0 准备清单全部勾选"])

    def test_gate2_requires_verified_evidence_and_gaps(self):
        results = progress.check_p2(self.ws, self.thr)
        names = {n: ok for ok, n, _ in results}
        self.assertFalse(names["证据矩阵有条目"])

    def test_gate2_requires_all_citation_identities_verified_even_outside_gaps(self):
        thresholds = dict(self.thr, gate2_min_references=2, gate2_min_gaps=1,
                          gate2_evidence_per_gap=2)
        good = [{"id": ident, "citation_verdict": "VERIFIED", "support_status": "SUPPORTS"}
                for ident in ("E1", "E2")]
        write(self.ws, "gaps.json", [{"id": "G1", "evidence_ids": ["E1", "E2"]}])
        write(self.ws, "evidence.json", {"evidence": good})
        self.assertTrue(all(ok for ok, _, _ in progress.check_p2(self.ws, thresholds)))

        other_rows = [{"id": "E3", "citation_verdict": status, "support_status": "SUPPORTS"}
                      for status in ("MISMATCH", "RETRACTED", "UNKNOWN", "UNRESOLVED", None)]
        other_rows += [{"id": "E3"}, "not an evidence record"]
        for row in other_rows:
            with self.subTest(row=row):
                write(self.ws, "evidence.json", {"evidence": good + [row]})
                results = progress.check_p2(self.ws, thresholds)
                self.assertEqual([ok for ok, name, _ in results
                                  if name.startswith("所有文献身份已核验")], [False], results)

    def test_gate2_rejects_gap_evidence_that_cannot_be_counted(self):
        thresholds = dict(self.thr, gate2_min_references=2, gate2_min_gaps=1,
                          gate2_evidence_per_gap=2)
        e1 = {"id": "E1", "citation_verdict": "VERIFIED"}
        e2 = {"id": "E2", "citation_verdict": "VERIFIED"}
        for sources, refs, reason in (
            ([e1, e2], ["E1", "E99"], "E99 不存在"),
            ([e1, e2], ["E1", "E1"], "E1 重复引用"),
            ([e1, e2, e2], ["E1", "E2"], "E2 在证据矩阵重复"),
            ([e1, dict(e2, citation_verdict="RETRACTED")], ["E1", "E2"], "E2 身份未通过"),
            ([e1, e2], "E1E2", "evidence_ids"),
            ([e1, e2], ["E1", {}], "evidence_ids"),
        ):
            with self.subTest(reason=reason):
                write(self.ws, "evidence.json", {"evidence": sources})
                write(self.ws, "gaps.json", [{"id": "G1", "evidence_ids": refs}])
                failures = [detail for ok, _, detail in progress.check_p2(self.ws, thresholds) if not ok]
                self.assertTrue(any("G1" in detail and reason in detail for detail in failures), failures)

    def test_gate2_accepts_distinct_verified_ids_and_allows_reuse_between_gaps(self):
        thresholds = dict(self.thr, gate2_min_references=2, gate2_min_gaps=2,
                          gate2_evidence_per_gap=2)
        write(self.ws, "evidence.json", [
            {"id": "E1", "citation_verdict": "VERIFIED"},
            {"id": "E2", "citation_verdict": "VERIFIED"},
        ])
        write(self.ws, "gaps.json", {"gaps": [
            {"id": "G1", "evidence_ids": ["E1", "E2"]},
            {"id": "G2", "evidence_ids": ["E2", "E1"]},
        ]})
        failures = [detail for ok, _, detail in progress.check_p2(self.ws, thresholds) if not ok]
        self.assertEqual([], failures)

    def test_p6_does_not_credit_review_panel_with_duplicate_json_members(self):
        def panel_row():
            return next((ok, detail) for ok, name, detail in progress.check_p6(self.ws, self.thr)
                        if name == "审稿人面板已运行")

        write(self.ws, "review/panel.json", {"verdict": "REVISION_REQUIRED",
                                             "reviewers": [{"findings": []}, {"findings": []}]})
        self.assertEqual(panel_row(), (True, "REVISION_REQUIRED"))
        write(self.ws, "review/panel.json",
              '{"verdict":"REVISION_REQUIRED","reviewers":[{"findings":[],"findings":[]}]}')
        ok, detail = panel_row()
        self.assertFalse(ok, detail)
        self.assertIn("duplicate JSON member 'findings'", detail)

    def test_p6_panel_status_reads_review_cli_output(self):
        write(self.ws, "manuscript/draft.md", "# Synthetic manuscript\n")
        path = self.ws / "review" / "panel.json"
        self.assertEqual(progress.review.main([
            "panel", str(self.ws / "manuscript" / "draft.md"), "--out", str(path),
        ]), 0)
        original = path.read_bytes()
        self.assertEqual(progress.review.read_json(path)["panel_verdict"], "INCOMPLETE")
        self.assertIn((False, "审稿人面板已运行", "INCOMPLETE"),
                      progress.check_p6(self.ws, self.thr))
        self.assertEqual(path.read_bytes(), original)

    def test_p6_panel_status_only_credits_ready_current_verdict(self):
        ready = "READY_FOR_HUMAN_SUBMISSION_CHECK"
        cases = [(status, False) for status in (
            "BLOCKED", "PANEL_DISAGREEMENT", "REVISION_REQUIRED",
            "INSUFFICIENT_SCIENTIFIC_COVERAGE", "REVIEW_COVERAGE_INCOMPLETE",
            "RESPONSE_COVERAGE_INCOMPLETE",
        )] + [(ready, True)]
        for status, expected in cases:
            with self.subTest(status=status):
                write(self.ws, "review/panel.json", {"panel_verdict": status})
                self.assertIn((expected, "审稿人面板已运行", status),
                              progress.check_p6(self.ws, self.thr))

    def test_p6_panel_status_rejects_conflicts_with_legacy_verdict(self):
        ready = "READY_FOR_HUMAN_SUBMISSION_CHECK"
        for current, legacy in (("BLOCKED", ready), (ready, "BLOCKED"), (None, ready)):
            with self.subTest(current=current, legacy=legacy):
                write(self.ws, "review/panel.json", {"panel_verdict": current, "verdict": legacy})
                ok, detail = next((ok, detail) for ok, name, detail in progress.check_p6(self.ws, self.thr)
                                  if name == "审稿人面板已运行")
                self.assertFalse(ok, detail)
                self.assertIn("不一致", detail)


class ProgressP5GuardTests(unittest.TestCase):
    """P5 闸门复用 figures.py / access.py：图件护栏与引用访问分级。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self.tmp.name)
        self.thr = dict(progress.DEFAULT_THRESHOLDS)

    def tearDown(self):
        self.tmp.cleanup()

    def _reviewed(self, *outputs):
        return {"status": "passed", "reviewed_by": "导师A",
                "reviewed_at": "2026-09-18T10:00:00Z",
                "reviewed_width_mm": 85.0,
                "output_sha256": {
                    output: hashlib.sha256(b"x").hexdigest() for output in outputs
                },
                "notes": "已逐张核对"}

    def _legal_figures(self, include_schematic=True):
        figs = [
            {"id": "fig-roadmap", "type": "roadmap", "title": "线路图",
             "version": "actual", "caption": "从数据到结论的科研线路图",
             "source_data": [], "script": "", "outputs": ["figures/roadmap.pdf"],
             "target_width_mm": 85.0,
             "visual_review": self._reviewed("figures/roadmap.pdf")},
        ]
        if include_schematic:
            figs.append(
                {"id": "fig-schematic", "type": "schematic", "title": "机制示意",
                 "caption": "概念示意（Conceptual illustration），非观测结果。",
                 "conceptual": True, "outputs": ["figures/schematic.pdf"],
                 "target_width_mm": 85.0,
                 "visual_review": self._reviewed("figures/schematic.pdf")})
        figs.append(
            {"id": "fig1", "type": "data", "title": "主结果",
             "caption": "响应幅度随地方时变化",
             "source_data": ["analysis/results/r.csv"],
             "script": "figures/plot_fig1.py",
             "outputs": ["figures/fig1.pdf", "figures/fig1.png"],
             "target_width_mm": 85.0,
             "colors": {"palette": "okabe-ito", "n_series": 2,
                        "redundant_encoding": "marker shape"},
             "uncertainty": {"type": "SD", "sampling_unit": "per storm event"},
             "visual_review": self._reviewed("figures/fig1.pdf", "figures/fig1.png")})
        return figs

    def _materialise(self, figs, manifest_extra=None):
        # 让 source_data / script / outputs 指向的文件真实存在
        for f in figs:
            for rel in (f.get("source_data") or []) + f.get("outputs", []) \
                    + ([f["script"]] if f.get("script") else []):
                p = self.ws / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("x", encoding="utf-8")
        manifest = {"figures": figs}
        if manifest_extra:
            manifest.update(manifest_extra)
        write(self.ws, "figures/manifest.json", manifest)

    def _fig_item(self, results):
        return next(ok for ok, n, _ in results if n.startswith("图件护栏"))

    def _fig_detail(self, results):
        return next(d for _, n, d in results if n.startswith("图件护栏"))

    def test_empty_workspace_fails_figure_guardrail(self):
        results = progress.check_p5(self.ws, self.thr)
        self.assertFalse(self._fig_item(results))

    def test_legal_three_figure_set_passes(self):
        self._materialise(self._legal_figures())
        results = progress.check_p5(self.ws, self.thr)
        self.assertTrue(self._fig_item(results), self._fig_detail(results))

    def test_schematic_can_be_exempted_with_reason(self):
        figs = self._legal_figures(include_schematic=False)
        self._materialise(figs, {"schematic_not_needed_reason": "纯方法复现，无机制图"})
        results = progress.check_p5(self.ws, self.thr)
        self.assertTrue(self._fig_item(results), self._fig_detail(results))

    def test_schematic_missing_without_reason_blocks(self):
        figs = self._legal_figures(include_schematic=False)
        self._materialise(figs)  # 无豁免理由
        results = progress.check_p5(self.ws, self.thr)
        self.assertFalse(self._fig_item(results))
        self.assertIn("示意图", self._fig_detail(results))

    def test_forbidden_palette_blocks(self):
        figs = self._legal_figures()
        for f in figs:
            if f.get("type") == "data":
                f["colors"]["palette"] = "jet"
        self._materialise(figs)
        results = progress.check_p5(self.ws, self.thr)
        self.assertFalse(self._fig_item(results))
        self.assertIn("jet", self._fig_detail(results))

    def test_unsigned_visual_review_blocks(self):
        figs = self._legal_figures()
        figs[0]["visual_review"] = {"status": "passed"}  # 缺署名/时间
        self._materialise(figs)
        results = progress.check_p5(self.ws, self.thr)
        self.assertFalse(self._fig_item(results))

    def test_legacy_string_visual_review_is_not_silently_passed(self):
        figs = self._legal_figures()
        figs[0]["visual_review"] = "passed"  # 旧字符串格式必须被拦下，引导升级为对象
        self._materialise(figs)
        results = progress.check_p5(self.ws, self.thr)
        self.assertFalse(self._fig_item(results))

    def test_p5_does_not_count_malformed_claim_rows_as_linked(self):
        good = {"claim_id": "CL1", "evidence_ids": ["E1"]}
        result_claim = {"claim_id": "CL2", "result_files": ["analysis/results/value.csv"]}
        write(self.ws, "evidence.json", {"evidence": [{"id": "E1", "citation_verdict": "VERIFIED"}]})

        def claim_check(payload):
            write(self.ws, "claim-map.json", payload)
            return next((ok, detail) for ok, name, detail in progress.check_p5(self.ws, self.thr)
                        if name.startswith("每个论点都挂"))

        for payload in ({"claims": [good, result_claim]}, [good, result_claim]):
            self.assertTrue(claim_check(payload)[0])

        bad_rows = [
            ({"claims": [None]}, 1),
            ({"claims": [good, None]}, 2),
            ({"claims": [good, {"evidence_ids": "E1"}]}, 2),
            ({"claims": [good, {"result_files": [None]}]}, 2),
            ({"claims": [{"evidence_ids": ["E1"], "result_files": "value.csv"}]}, 1),
            ({"claims": [{"evidence_ids": [" "]}]}, 1),
        ]
        for payload, index in bad_rows:
            with self.subTest(payload=payload):
                ok, detail = claim_check(payload)
                self.assertFalse(ok, detail)
                self.assertIn(f"第 {index} 项", detail)

    def test_p5_claim_evidence_ids_must_resolve_to_unique_current_records(self):
        e1 = {"id": "E1", "citation_verdict": "VERIFIED"}
        e2 = {"id": "E2", "citation_verdict": "VERIFIED"}
        result_claim = {"claim_id": "CL0", "result_files": ["analysis/results/value.csv"]}

        def claim_check(claims):
            write(self.ws, "claim-map.json", {"claims": claims})
            return next((ok, detail) for ok, name, detail in progress.check_p5(self.ws, self.thr)
                        if name.startswith("每个论点都挂"))

        self.assertTrue(claim_check([result_claim])[0])
        with self.subTest(ledger="missing"):
            ok, detail = claim_check([result_claim, {"evidence_ids": ["E1"]}])
            self.assertFalse(ok, detail)
            self.assertIn("E1 不存在", detail)
        for ledger in ([e1, e2], {"evidence": [e1, e2]}):
            write(self.ws, "evidence.json", ledger)
            self.assertTrue(claim_check([result_claim, {"claim_id": "CL1", "evidence_ids": ["E1", "E2"]},
                                         {"claim_id": "CL2", "evidence_ids": ["E1"]}])[0])

        for ledger, links, reason in (
            ([e1, e2], ["E99"], "E99 不存在"),
            ([e1, e2], ["E1", "E99"], "E99 不存在"),
            ([e1, e2, dict(e1)], ["E1"], "E1 在证据矩阵重复"),
            ({"evidence": {"E1": e1}}, ["E1"], "E1 不存在"),
            ("{invalid JSON", ["E1"], "E1 不存在"),
            (b"\xff", ["E1"], "E1 不存在"),
        ):
            with self.subTest(reason=reason, ledger=ledger, links=links):
                if isinstance(ledger, bytes):
                    (self.ws / "evidence.json").write_bytes(ledger)
                else:
                    write(self.ws, "evidence.json", ledger)
                self.assertTrue(claim_check([result_claim])[0])
                ok, detail = claim_check([result_claim, {"claim_id": "CL1", "evidence_ids": links,
                                                        "result_files": ["analysis/results/value.csv"]}])
                self.assertFalse(ok, detail)
                self.assertIn("第 2 项", detail)
                self.assertIn(reason, detail)

    def test_p5_does_not_drop_malformed_figure_rows(self):
        figs = self._legal_figures()
        self._materialise(figs)
        self.assertTrue(self._fig_item(progress.check_p5(self.ws, self.thr)))
        for bad in (None, "not an object"):
            with self.subTest(bad=bad):
                write(self.ws, "figures/manifest.json", {"figures": [*figs, bad]})
                results = progress.check_p5(self.ws, self.thr)
                self.assertFalse(self._fig_item(results), self._fig_detail(results))
                self.assertIn(f"第 {len(figs) + 1} 项", self._fig_detail(results))

    def test_figures_cli_reports_malformed_figure_row_without_traceback(self):
        figs = self._legal_figures()
        self._materialise(figs)
        write(self.ws, "figures/manifest.json", {"figures": [*figs, None]})
        result = subprocess.run(
            [sys.executable, str(Path(progress.figures.__file__)), "check", str(self.ws)],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(f"第 {len(figs) + 1} 项", result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stdout + result.stderr)

    # ---- access 句子分级接入 P5 ----
    def _acc_item(self, results):
        for ok, n, _ in results:
            if n.startswith("定量/机制句访问级别"):
                return ok
        return None

    def test_access_blocks_quantitative_sentence_without_fulltext(self):
        write(self.ws, "audit/citation-provenance.json",
              {"citations": [{"citation_id": "C1", "sentence_tier": "quantitative",
                              "access_level": "metadata_only", "doi": "10.1/x"}]})
        results = progress.check_p5(self.ws, self.thr)
        self.assertFalse(self._acc_item(results))

    def test_access_passes_quantitative_with_fulltext_and_locator(self):
        write(self.ws, "audit/citation-provenance.json",
              {"citations": [{"citation_id": "C1", "sentence_tier": "quantitative",
                              "access_level": "full_text", "locator": "p.12 Fig.3",
                              "doi": "10.1/x"}]})
        results = progress.check_p5(self.ws, self.thr)
        self.assertTrue(self._acc_item(results))

    def test_no_provenance_file_skips_access_for_backward_compat(self):
        # 早期项目没有 citation-provenance，不应因 access 项被闸门误拦
        results = progress.check_p5(self.ws, self.thr)
        self.assertIsNone(self._acc_item(results))


class TopicScoreTests(unittest.TestCase):
    def test_saturated_field_low_innovation(self):
        score, _ = topic_score.score_innovation(800, 0.80, 5)
        self.assertEqual(score, 1.0)

    def test_dead_end_topic_is_capped_even_if_sparse(self):
        # Sparse + few recent papers looks like a gap, but <3 high-cited
        # reviews mentioning it => dead-end protection caps at 3.
        score, note = topic_score.score_innovation(40, 0.15, 1)
        self.assertEqual(score, 3.0)
        self.assertIn("封顶", note)

    def test_feasibility_ready_mature_fast_is_five(self):
        inp = {"data_available": "ready", "method_mature": "mature",
               "first_result_months": 3}
        score, _ = topic_score.score_feasibility(inp)
        self.assertEqual(score, 5.0)

    def test_feasibility_missing_data_returns_none(self):
        score, _ = topic_score.score_feasibility({"data_available": "ready"})
        self.assertIsNone(score)

    def test_weighted_total_and_elimination(self):
        # feasibility5 innovation3 value5 risk4 resource5
        total = (5 * .30 + 3 * .25 + 5 * .20 + 4 * .15 + 5 * .10)
        self.assertGreater(total, 3.0)
        # feasibility1 innovation3 value1 risk1 resource2 -> eliminated
        bad = (1 * .30 + 3 * .25 + 1 * .20 + 1 * .15 + 2 * .10)
        self.assertLess(bad, 3.0)


class ReadingCardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _run_reading(self, *args):
        repo = Path(__file__).resolve().parents[1]
        return subprocess.run(
            [sys.executable, str(repo / "scripts" / "reading.py"), *args],
            cwd=repo, capture_output=True, text=True,
        )

    def _full_meta(self):
        return {
            "research_question": "磁暴期间密度响应随地方时如何变化",
            "core_conclusion": "夜侧增幅达1.8倍",
            "data_methods": "SABER，120次磁暴，叠加纪元",
            "key_results": ["夜侧增幅1.8倍", "日侧1.2倍"],
            "key_result_locators": ["p.5, Table 2", "p.8, Fig.4"],
            "access_level": "full_text",
            "read_scope": "正文与附录；未提供补充材料",
            "claim_strength": "观测事实",
            "relation": "支持我的假设",
            "doubts": "未区分磁暴强度",
        }

    def test_empty_meta_misses_every_required_field(self):
        miss = reading.completeness({})
        self.assertEqual(len(miss), 10)

    def test_full_meta_is_complete(self):
        self.assertEqual(reading.completeness(self._full_meta()), [])

    def test_key_results_without_number_rejected(self):
        m = self._full_meta()
        m["key_results"] = ["结果不错"]
        self.assertIn("关键结果必须带具体数字", reading.completeness(m))

        m = self._full_meta()
        m["key_results"] = ["夜侧增幅1.8倍", "日侧明显增加"]
        self.assertIn("关键结果必须带具体数字", reading.completeness(m))

    def test_each_key_result_needs_its_own_source_locator(self):
        m = self._full_meta()
        m["key_result_locators"] = ["p.5, Table 2"]
        self.assertIn("每条关键结果必须有一一对应的页/节/图/表定位",
                      reading.completeness(m))

        m["key_result_locators"] = ["全文", "精读卡片"]
        self.assertIn("关键结果定位不能只写“全文”或“精读卡片”",
                      reading.completeness(m))

    def test_abstract_only_reading_cannot_be_promoted_to_core_full_text(self):
        m = self._full_meta()
        m["access_level"] = "abstract_only"
        self.assertIn("核心精读必须明确记录 access_level=full_text",
                      reading.completeness(m))

    def test_visible_result_locator_pairs_are_parsed_together(self):
        card = self.ws / "paired.md"
        meta = self._full_meta()
        meta["key_results"] = []
        meta["key_result_locators"] = []
        body = ("# 精读卡片\n<!-- META\n" + json.dumps(meta, ensure_ascii=False)
                + "\n-->\n- **关键结果**：\n"
                  "  1. 结果：密度增幅2.1倍\n"
                  "     - 定位：p.9, Fig.3\n")
        card.write_text(body, encoding="utf-8")

        parsed = reading.parse_card(card)

        self.assertEqual(parsed["key_results"], ["密度增幅2.1倍"])
        self.assertEqual(parsed["key_result_locators"], ["p.9, Fig.3"])
        self.assertEqual(reading.completeness(parsed), [])

    def test_strength_and_relation_mapping(self):
        self.assertEqual(reading.STRENGTH_MAP["观测事实"], "observation")
        self.assertEqual(reading.STRENGTH_MAP["统计关联"], "association")
        self.assertEqual(reading.STRENGTH_MAP["机制假设"], "inference")
        self.assertEqual(reading.RELATION_MAP["支持我的假设"], "SUPPORTS")
        self.assertEqual(reading.RELATION_MAP["反对我的假设"],
                         "CONTRADICTS_MY_HYPOTHESIS")

    def test_card_then_check_then_sync_end_to_end(self):
        run = self._run_reading
        r = run("card", str(self.ws), "--title", "Test paper", "--author", "Lei",
                "--year", "2024", "--doi", "10.1/x")
        self.assertEqual(r.returncode, 0, r.stderr)
        # Incomplete card must block the check.
        r = run("check", str(self.ws))
        self.assertEqual(r.returncode, 1)
        # Fill the card by writing a fully populated meta + body.
        card = next((self.ws / "reading-cards").glob("*.md"))
        meta = self._full_meta()
        meta.update({"title": "Test paper", "first_author": "Lei", "year": "2024",
                     "doi": "10.1/x", "synced": False})
        body = ("# 精读卡片\n<!-- META\n" + json.dumps(meta, ensure_ascii=False)
                + "\n-->\n")
        card.write_text(body, encoding="utf-8")
        r = run("check", str(self.ws))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = run("sync", str(self.ws))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        ev = json.loads((self.ws / "evidence.json").read_text(encoding="utf-8"))
        rec = ev["evidence"][0]
        self.assertEqual(rec["evidence_level"], "full_text")
        self.assertEqual(rec["locator"], "p.5, Table 2; p.8, Fig.4")
        self.assertEqual(rec["result_locators"], ["p.5, Table 2", "p.8, Fig.4"])
        self.assertEqual(rec["read_scope"], "正文与附录；未提供补充材料")
        self.assertTrue(rec["is_core_reading"])
        self.assertEqual(rec["claim_level"], "observation")
        # Close reading must NOT be treated as citation verification.
        self.assertEqual(rec["citation_verdict"], "UNRESOLVED")
        self.assertIsNone(rec["support_status"])
        # Path stored with forward slashes even on Windows.
        self.assertNotIn("\\", rec["reading_card"])

    def test_check_does_not_report_all_complete_with_unparseable_cards(self):
        meta = dict(self._full_meta(), title="Complete fixture", doi="10.1/fixture")
        write(self.ws, "reading-cards/valid.md", "<!-- META\n" + json.dumps(meta) + "\n-->\n")
        invalid_cards = (b"<!-- META\n{not-json\n-->\n", b"<!-- META\n[]\n-->\n",
                         b"<!-- META\nnull\n-->\n", b"<!-- META\n{}\n", b"\xff")
        for contents in invalid_cards:
            with self.subTest(contents=contents):
                (self.ws / "reading-cards/invalid.md").write_bytes(contents)
                result = self._run_reading("check", str(self.ws))
                report = result.stdout + result.stderr
                self.assertEqual(result.returncode, 1, report)
                self.assertIn("reading-cards/invalid.md", report)
                self.assertNotIn("全部完整", report)
                self.assertNotIn("Traceback", report)

    def test_sync_reports_unparseable_card_and_preserves_valid_partial_sync(self):
        meta = dict(self._full_meta(), title="Complete fixture", doi="10.1/fixture", synced=False)
        write(self.ws, "reading-cards/valid.md", "<!-- META\n" + json.dumps(meta) + "\n-->\n")
        bad_path = self.ws / "reading-cards/invalid.md"
        write(self.ws, "reading-cards/invalid.md", "<!-- META\n{not-json\n-->\n")
        before = bad_path.read_bytes()

        result = self._run_reading("sync", str(self.ws))

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("reading-cards/invalid.md", result.stdout + result.stderr)
        self.assertEqual(bad_path.read_bytes(), before)
        record, = reading.load(self.ws / "evidence.json")["evidence"]
        self.assertEqual(record["reading_card"], "reading-cards/valid.md")
        self.assertEqual(record["citation_verdict"], "UNRESOLVED")
        self.assertIsNone(record["support_status"])
        self.assertTrue(reading.parse_card(self.ws / "reading-cards/valid.md")["synced"])

    def test_bound_source_drift_blocks_gate2_after_successful_sync(self):
        write(self.ws, "sources/paper.txt", "Version A")
        source = self.ws / "sources/paper.txt"
        snapshot = {"path": "sources/paper.txt",
                    "sha256": hashlib.sha256(source.read_bytes()).hexdigest()}
        write(self.ws, "evidence.json", {"evidence": [{
            "id": "E1", "citation_verdict": "VERIFIED", "support_status": "SUPPORTS",
            "is_core_reading": True, "reading_card": "reading-cards/paper.md",
            "source_snapshot": snapshot,
        }]})
        write(self.ws, "gaps.json", [{"evidence_ids": ["E1"]}])
        thresholds = dict(progress.DEFAULT_THRESHOLDS, gate2_min_references=1,
                          gate2_min_gaps=1, gate2_evidence_per_gap=1)

        self.assertTrue(all(ok for ok, _, _ in progress.check_p2(self.ws, thresholds)))
        write(self.ws, "sources/paper.txt", "Version B")
        failures = [detail for ok, _, detail in progress.check_p2(self.ws, thresholds) if not ok]
        self.assertTrue(any("E1" in detail and "SHA-256" in detail for detail in failures), failures)
        source.unlink()
        failures = [detail for ok, _, detail in progress.check_p2(self.ws, thresholds) if not ok]
        self.assertTrue(any("E1" in detail and "无法读取" in detail for detail in failures), failures)

    def test_stale_or_unbound_card_cannot_replace_bound_evidence(self):
        write(self.ws, "sources/paper.txt", "Version A")
        source_path = self.ws / "sources/paper.txt"
        snapshot = {"path": "sources/paper.txt",
                    "sha256": hashlib.sha256(source_path.read_bytes()).hexdigest()}
        write(self.ws, "evidence.json", {"evidence": [{
            "id": "E1", "doi": "10.1/fixture", "citation_verdict": "VERIFIED",
            "support_status": "SUPPORTS", "source_snapshot": snapshot,
        }]})
        before = (self.ws / "evidence.json").read_bytes()
        card_rel = "reading-cards/paper.md"
        for bindings in ({"source_snapshot": snapshot}, {}):
            with self.subTest(bound=bool(bindings)):
                write(self.ws, "sources/paper.txt", "Version B")
                meta = dict(self._full_meta(), title="Test paper", doi="10.1/fixture",
                            synced=False, **bindings)
                write(self.ws, card_rel, "<!-- META\n" + json.dumps(meta) + "\n-->\n")
                with self.assertRaises(SystemExit) as exc:
                    reading.cmd_sync(self.ws)
                self.assertEqual(exc.exception.code, 1)
                self.assertEqual((self.ws / "evidence.json").read_bytes(), before)
                self.assertFalse(reading.parse_card(self.ws / card_rel)["synced"])

    def test_pinned_card_cli_keeps_the_digest_and_resets_both_citation_checks(self):
        write(self.ws, "sources/paper.txt", "Local evidence")
        result = self._run_reading(
            "card", str(self.ws), "--title", "Test paper", "--doi", "10.1/fixture",
            "--file", "sources/paper.txt", "--pin-source",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        card = next((self.ws / "reading-cards").glob("*.md"))
        meta = reading.parse_card(card)
        expected = hashlib.sha256((self.ws / "sources/paper.txt").read_bytes()).hexdigest()
        self.assertEqual(meta["source_snapshot"], {"path": "sources/paper.txt", "sha256": expected})
        meta.update(self._full_meta())
        card.write_text("<!-- META\n" + json.dumps(meta) + "\n-->\n", encoding="utf-8")
        write(self.ws, "evidence.json", {"evidence": [{
            "id": "E9", "doi": "10.1/fixture", "citation_verdict": "VERIFIED",
            "support_status": "SUPPORTS",
        }]})

        self.assertEqual(self._run_reading("check", str(self.ws)).returncode, 0)
        result = self._run_reading("sync", str(self.ws))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        record, = reading.load(self.ws / "evidence.json")["evidence"]
        self.assertEqual(record["id"], "E9")
        self.assertEqual(record["source_snapshot"], meta["source_snapshot"])
        self.assertEqual(record["citation_verdict"], "UNRESOLVED")
        self.assertIsNone(record["support_status"])

    def test_pin_source_rejects_invalid_path_and_missing_file(self):
        for name in ("../outside.txt", "missing.txt"):
            with self.subTest(name=name):
                result = self._run_reading(
                    "card", str(self.ws), "--title", "Test paper",
                    "--file", name, "--pin-source",
                )
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertFalse(list((self.ws / "reading-cards").glob("*.md")))


class FieldDistillationContractTests(unittest.TestCase):
    def test_method_lineage_keeps_mechanism_and_evidence_guards(self):
        root = Path(__file__).resolve().parents[1]
        module = (root / "modules" / "field-distillation.md").read_text(encoding="utf-8")
        for term in ("假设变化", "实现机制", "新增代价", "适用条件", "失效条件"):
            self.assertIn(term, module)
        for channel in ("引用链", "局限反推", "问题框架"):
            self.assertIn(channel, module)
        self.assertIn("claimed / demonstrated / inferred", module)
        self.assertIn("检索失败不等于零命中", module)
        self.assertIn("引用身份/支持双检", module)
        self.assertIn("full_text", module)


if __name__ == "__main__":
    unittest.main()
