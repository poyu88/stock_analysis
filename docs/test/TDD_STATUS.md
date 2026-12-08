# TDD Status｜股票分析專案

本檔只記真實執行結果。

---

## G2.5 Parent Closeout（2026-12-08｜docs-only｜AWAITING OWNER REVIEW）

| 項目 | 值 |
|---|---|
| Base／Closeout tip | `ebae96616ab07833c1dff65e1ebf328c54878b59` |
| tip CI | [`48085711109`](https://github.com/poyu88/stock_analysis/actions/runs/48085711109) **SUCCESS** |
| Merge SHA（A-3） | `3c29e472b0dcc10237fee51cf3d3f370742fb3fe` |
| Merge master CI | [`48084368888`](https://github.com/poyu88/stock_analysis/actions/runs/48084368888) **SUCCESS** |
| 母 T13-A | **CLOSED WITH NOTES**（A-1＋A-2＋A-3；Notes＝子項 ACCEPTED ICR／UAT Notes） |
| 母 T06 | **CLOSED** |
| 母 V05／VP-005 | **PASS** |
| 維持 PENDING | VP-011；VP-003／完整 V02；部署／效能 |
| 產品碼 | **未改** |
| 本輪 | docs-only Commit／Push／PR／CI；**不** Merge；**不**開始 T10／T13-B |
| 私人依據 | `20261208_t13a3_formal_uat/FA_CLOSEOUT_T13A3.md` |

---

## T13-A-3 Closeout（2026-12-08｜CLOSED｜FA ACCEPT WITH NOTES）

| 項目 | 值 |
|---|---|
| 任務狀態 | **T13-A-3 CLOSED** |
| Final Acceptance | **ACCEPT WITH NOTES** |
| Formal UAT | **PASS WITH NOTES**（ENG 6／6＋OL 4／4） |
| Accepted Candidate | `5412438b270fd38ea7ff67b26b58e6ead1a193da` |
| Candidate CI | [`48038371605`](https://github.com/poyu88/stock_analysis/actions/runs/48038371605) **SUCCESS** |
| Docs tip（FA 前） | `aa8477e5565a8abe4434092568877d6dd749354e`／[`48081729070`](https://github.com/poyu88/stock_analysis/actions/runs/48081729070) **SUCCESS** |
| PR | [#15](https://github.com/poyu88/stock_analysis/pull/15) |
| V07-UI | **PASS** |
| Merge SHA | `3c29e472b0dcc10237fee51cf3d3f370742fb3fe`（PR #15 MERGED） |
| Merge master CI | [`48084368888`](https://github.com/poyu88/stock_analysis/actions/runs/48084368888) **SUCCESS** |
| Closeout tip | `ebae96616ab07833c1dff65e1ebf328c54878b59`／[`48085711109`](https://github.com/poyu88/stock_analysis/actions/runs/48085711109) **SUCCESS** |
| Notes | ICR-T13A3-N1～N3／A3-R01～R03 **ACCEPTED** |
| 公開摘要 | `docs/test/UAT_T13A3_V07_UI.md` |
| 私人 | `20261208_t13a3_formal_uat/FA_CLOSEOUT_T13A3.md` |
| 母項 | 其後 **G2.5** 正式登錄（見上節）；VP-011 等仍 PENDING |
| 本輪不做 | T10／T13-B |

---

## T13-A-3 Formal UAT（2026-12-08｜歷史｜PASS WITH NOTES）

| 項目 | 值 |
|---|---|
| 任務狀態 | **歷史**（其後 FA ACCEPT WITH NOTES → Merge／Closeout） |
| Product Candidate | `5412438b270fd38ea7ff67b26b58e6ead1a193da` |
| Independent CR | **PASS WITH NOTES** |
| ENGINEERING | **PASS 6／6** |
| OWNER_LIVE | **PASS 4／4** |
| Formal UAT Verdict | **PASS WITH NOTES** |
| FA | 見 Closeout（**ACCEPT WITH NOTES**） |
| 公開摘要 | `docs/test/UAT_T13A3_V07_UI.md` |

---

## T13-A-3 Integration（2026-12-08｜歷史｜工程送審）

| 項目 | 值 |
|---|---|
| 任務狀態 | **歷史**（其後 ICR＋Formal UAT ENGINEERING） |
| Base | `79c1d5bb83782d3e09b3479d0881549e14894d62`（master tip CI `48035055908` SUCCESS） |
| 產品碼 | **未改**（無實質缺陷） |
| 新增 | `tests/test_t13a3_v07_ui_same_revision.py`（圖／表／CSV 同 revision＋Checkpoint 恢復） |
| RED | 不適用產品行為缺口（既有 A-1／A-2 已滿足；本輪＝整合／特徵化斷言） |
| 本機 REGRESSION | `ruff check`／`ruff format --check`／`mypy`／`pytest -q` **exit 0**；**404 passed**；branch cover **80.48%** |
| Candidate | `5412438b270fd38ea7ff67b26b58e6ead1a193da` |
| PR | [#15](https://github.com/poyu88/stock_analysis/pull/15) |
| Candidate CI | [`48038371605`](https://github.com/poyu88/stock_analysis/actions/runs/48038371605) **SUCCESS**（ruff／mypy／pytest） |
| Docs tip／CI | `f9282a66…`／[`48039501114`](https://github.com/poyu88/stock_analysis/actions/runs/48039501114) **SUCCESS** |
| 正式 V07-UI／瀏覽器 UAT | 見上一節 Formal UAT |
| 母 T06／VP-005／VP-011／母 T13-A | **PENDING／IN_PROGRESS（不宣告 PASS）** |
| 報告 | `docs/tasks/T13A3_IMPLEMENTATION_REPORT.md` |

---

## T13-A-2 Closeout（2026-12-08｜CLOSED）

| 項目 | 值 |
|---|---|
| 任務狀態 | **T13-A-2 CLOSED** |
| Formal UAT | **PASS WITH NOTES**（9/9 PASS） |
| Final Acceptance | **ACCEPT WITH NOTES** |
| Accepted Candidate | `07eb43b49cd39eb2f7b4e2edbc75e1ce69d0adb8` |
| Candidate CI | [`47995620793`](https://github.com/poyu88/stock_analysis/actions/runs/47995620793) **SUCCESS** |
| Pre-Merge tips／CI | `5bd57fe…`／[`47996118795`](https://github.com/poyu88/stock_analysis/actions/runs/47996118795)；`c117c1e…`／[`47996564712`](https://github.com/poyu88/stock_analysis/actions/runs/47996564712) |
| Merge SHA | `d7577b2552f44b5c4ae1c5653c8bf2c8bb3979c0`（PR #14 MERGED） |
| Closeout tip | `b57f1b163bb7dbe9595dae1715c3cd77cdd3187f`（Merge SHA 回填；CI [`48033315696`](https://github.com/poyu88/stock_analysis/actions/runs/48033315696) **SUCCESS**） |
| 最終 master tip（回填前） | `7d124386fb32c6d51bbb7c9d4832e2620daebed8`（Decisions CLOSED 同步；CI [`48034054107`](https://github.com/poyu88/stock_analysis/actions/runs/48034054107) **SUCCESS**；本回填 Commit tip CI 不另追／D2 風格） |
| Merge master CI | [`48010613062`](https://github.com/poyu88/stock_analysis/actions/runs/48010613062) **SUCCESS** |
| V06p／VP-005e | **PASS** |
| Findings | N2／N3／N4／D1／FINDING-UAT-T13A2-W2-02 **CLEARED**；N1／N5／N6／D2 **ACCEPTED** |
| 報告 | 私人 `20261208_t13a2_formal_uat/UAT_REPORT_T13A2.md`；`FA_CLOSEOUT_T13A2.md` |
| A-3／母 T13-A／母 VP-005／T06 | **未結／保留** |
| W2-03 選驗重新載入 | **未執行**（如實保留） |

---

## T13-A-2 UAT Feedback Minimal Correction（2026-12-08；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **歷史**（Delta 接受 → Formal UAT → FA／Closeout） |
| Finding | **FINDING-UAT-T13A2-W2-02** → **CLEARED＠Correction＋Delta＋Owner 複驗** |
| Baseline Candidate | `63b3457a2f2220278b37eeb171308246f54775c6` |
| Correction Candidate | `07eb43b49cd39eb2f7b4e2edbc75e1ce69d0adb8` |
| Correction CI | [`47995620793`](https://github.com/poyu88/stock_analysis/actions/runs/47995620793) **SUCCESS** |
| Docs tip | `5bd57feaccc779f5ff0efaa8e8c0ed0179f494a9`（docs-only；回填 Candidate／CI） |
| Docs tip CI | [`47996118795`](https://github.com/poyu88/stock_analysis/actions/runs/47996118795) **SUCCESS** |
| 方案 | A：`feedback_text_zh` catalog 補 `CHECKPOINT_REJECTED`／`PRESERVE_FAILED`／`RESTORED` |
| 未改 | Checkpoint 拒載／原檔保留／Session／Undo／核心持久化 |
| 報告 | 私人 `20261208_t13a2_formal_uat/CORRECTION_REPORT_T13A2_W2_02_FEEDBACK.md` |
| Wave 1／W2-01 | 保留已通過證據；不要求全部重驗 |
| W2-02／W2-03 | 已恢復並 PASS（見 Formal UAT／Closeout） |
| V06p／VP-005e／FA／Merge | 見 Closeout（本節歷史） |

### RED → GREEN → REGRESSION

| 階段 | 證據 |
|---|---|
| RED | `pytest tests/test_t13a2_checkpoint_feedback_zh.py`：**4 failed**／1 passed（通用 ERROR／SUCCESS 短路） |
| GREEN | catalog 三碼；同檔 **5 passed** |
| REGRESSION | `ruff check`／`ruff format --check`／`mypy`／`pytest -q` 皆 exit **0**；**401 passed**；cover **80.48%** |
| GUI（工程） | 8057 損毀啟動 feedback＝`暫存損毀或不相容，已保留原檔；請重新載入股票開始新分析。`；bad_version 同映射 |

原始 FAIL 證據保留於私人 UAT `evidence/EV-UAT-T13A2-W2-02-*`。

---

## T13-A-2 Formal UAT（2026-12-08；歷史｜已 FA）

| 項目 | 值 |
|---|---|
| Formal UAT Verdict | **PASS WITH NOTES**（W1 6/6＋W2 3/3） |
| Accepted Candidate | `07eb43b49cd39eb2f7b4e2edbc75e1ce69d0adb8` |
| Finding | **FINDING-UAT-T13A2-W2-02 CLEARED（最終）** |
| 報告 | 私人 `20261208_t13a2_formal_uat/UAT_REPORT_T13A2.md` |
| V06p／VP-005e | **PASS**＠FA／Closeout |
| FA | **ACCEPT WITH NOTES** |

---

## T13-A-2 D1 Minimal Correction（2026-12-08；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **歷史**（Owner 接受 D1 Delta → Formal UAT） |
| Baseline Candidate | `7be2f962dedfe542f40091b18dba90c81a0bef01` |
| Prior PR tip | `caef931d8becc18c66e2a47ee23bf31b79237f23` |
| Delta Verdict（歷史） | **PASS WITH NOTES**（N2／N4／N3 CLEARED） |
| D1 範圍 | Undo RECONFIGURE 後 GUI %ZZ 同步；restore 時 ticker／period／%ZZ／LE 注入 layout；必要轉換才回寫 |
| D1 Candidate | `63b3457a2f2220278b37eeb171308246f54775c6` |
| D1 CI | [`47956835348`](https://github.com/poyu88/stock_analysis/actions/runs/47956835348) **SUCCESS** |
| PR | [#14](https://github.com/poyu88/stock_analysis/pull/14) |
| Formal UAT／FA／Merge／A-3 | **未執行**；V06p／VP-005e **PENDING** |
| D2 | **ACCEPTED**（不另作自指 SHA 回填 Commit） |

### Findings disposition

| ID | 狀態 |
|---|---|
| N2／N4／N3 | **CLEARED＠Delta**（維持） |
| D1 | **CLEARED＠D1 Correction**（待限定 Delta） |
| N1／N5／N6／D2 | **OPEN／非阻擋**（接受 Notes） |

### RED → GREEN

| 階段 | 證據 |
|---|---|
| RED | `tests/test_t13a2_d1_gui_sync.py` 5 failed（layout 未注入；缺 query sync helpers） |
| GREEN | `build_layout` 可注入；`create_app` restore 後初值；`query_outputs_*` 僅必要轉換回寫 |
| 瀏覽器 | `:8056` 隔離 Checkpoint：restore 顯示 6%／2Y／LE7；Undo→%ZZ=5；草稿 8% 於匯出後保留 |

### REGRESSION（本機；D1 推送前）

| 工具 | 指令 | Exit | 四態 |
|---|---|---|---|
| Ruff lint | `uv run --locked ruff check .` | 0 | PASS |
| Ruff format | `uv run --locked ruff format --check .` | 0 | PASS |
| Mypy | `uv run --locked mypy` | 0 | PASS |
| Pytest | `uv run --locked pytest -q` | 0 | PASS（**396 passed**；branch coverage **80.28%** ≥80%） |

---

## T13-A-2 ICR Correction（2026-12-08；歷史保留）

| 項目 | 值 |
|---|---|
| 任務狀態 | **歷史**（Owner 接受 → Independent Delta PASS WITH NOTES → D1） |
| ICR Verdict（歷史） | **PASS WITH NOTES**＠`1999d059…` |
| ICR tip（歷史） | `0c50f236…`／CI [`47866661304`](https://github.com/poyu88/stock_analysis/actions/runs/47866661304) SUCCESS |
| Correction 範圍 | N2（當日盤中 Yahoo）／N4（Undo RECONFIGURE 同步）／N3（文件現況） |
| Correction Candidate | `7be2f962dedfe542f40091b18dba90c81a0bef01` |
| Correction Candidate CI | [`47951753767`](https://github.com/poyu88/stock_analysis/actions/runs/47951753767) **SUCCESS** |
| Correction docs tip | `ef152ee8d8fdadebfb3b8be38f49ba3ac06d68d7` |
| Correction tip CI | [`47952211058`](https://github.com/poyu88/stock_analysis/actions/runs/47952211058) **SUCCESS** |
| PR | [#14](https://github.com/poyu88/stock_analysis/pull/14) |
| Formal UAT／FA／Merge／A-3 | **未執行**；V06p／VP-005e **PENDING** |

### Findings disposition（歷史）

| ID | 狀態 |
|---|---|
| N2／N4／N3 | **CLEARED＠Correction** → 後經 Delta **CLEARED** |
| N1／N5／N6 | **OPEN／非阻擋**（接受 Notes） |

### REGRESSION（本機；Correction 推送前；歷史）

| 工具 | 指令 | Exit | 四態 |
|---|---|---|---|
| Ruff lint | `uv run --locked ruff check .` | 0 | PASS |
| Ruff format | `uv run --locked ruff format --check .` | 0 | PASS |
| Mypy | `uv run --locked mypy` | 0 | PASS |
| Pytest | `uv run --locked pytest -q` | 0 | PASS（**390 passed**；branch coverage **80.47%** ≥80%） |

---

## T13-A-2 Implementation／CI（2026-12-08；歷史保留）

| 項目 | 值 |
|---|---|
| 任務狀態 | **歷史**：已完成 CI Review 階段；後續見 ICR／Correction |
| Base master | `5422b7081d3a4e47c7599ba621ad4018def09e01` |
| Product Candidate | `1999d059c2fd43f76068af107098007f3ad1ee37` |
| Docs tip（ICR 時 PR head） | `0c50f2369f28ffbb8699352d562214027afd7ca4` |
| 歷史 tip（文件回填中間態） | `f9b170c82666ca3fd2de047df30d543e2360a309` |
| PR | [#14](https://github.com/poyu88/stock_analysis/pull/14) |
| Candidate CI | [`47866054749`](https://github.com/poyu88/stock_analysis/actions/runs/47866054749) **SUCCESS** |
| Tip CI（授權 ICR） | [`47866661304`](https://github.com/poyu88/stock_analysis/actions/runs/47866661304) **SUCCESS** |
| 中間 tip CI | [`47866122644`](https://github.com/poyu88/stock_analysis/actions/runs/47866122644) SUCCESS（`f9b170c…`） |
| 契約 | SPEC §9.2＋§9.2.4 OD-A2 **Frozen**；§6.4 不重開 |
| Yahoo（Implementation 時） | 僅尾端不完整 OHLC；**未**限當日（後由 N2 Correction 收斂） |
| Independent CR | **PASS WITH NOTES**（2026-12-08；私人證據不覆寫） |
| Formal UAT | **未執行** |

### RED → GREEN（Implementation 摘要；歷史）

| 階段 | 證據 |
|---|---|
| RED／GREEN | `checkpoint.py`＋Controller／UI；30 步 Undo round-trip |
| Yahoo（初） | `_drop_trailing_incomplete_ohlc_rows`（後收斂為當日限定） |

### REGRESSION（Implementation 時；歷史）

| 工具 | Exit | 四態 |
|---|---|---|
| ruff／format／mypy／pytest | 0 | PASS（**388 passed**；cover **80.45%**；Clean Clone ICR＝387＋1 skipped） |

---

## T13-A-2 Preflight／Contract Review（2026-12-07）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CLOSED**（Owner 接受；OD 已 Freeze＠Implementation） |
| 承接 master | `5422b7081d3a4e47c7599ba621ad4018def09e01` |
| master CI | Run [`47858327786`](https://github.com/poyu88/stock_analysis/actions/runs/47858327786) **SUCCESS** |
| 報告 | 私人 `20261207_t13a2_preflight_contract/PREFLIGHT_CONTRACT_REVIEW_T13A2.md` |

---

## T13-A-1 Final Acceptance／Merge／Closeout（2026-12-07）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CLOSED**（僅 T13-A-1；≠ 母 T13-A／T06／VP PASS） |
| Final Acceptance | **ACCEPT WITH NOTES**（Owner 2026-12-07） |
| Formal UAT | **PASS WITH NOTES**（15 PASS＋1 ACCEPT WITH NOTE＝STALE） |
| Accepted Product Candidate | `b675bf2ae750ade5cfc97b9ac2cb20780cf98467` |
| Docs tip（Merge 前） | `13a1a6817f63d56645987d23a5007699e6fa9f9d` |
| Candidate／Docs CI | [`47834452006`](https://github.com/poyu88/stock_analysis/actions/runs/47834452006)／[`47834676698`](https://github.com/poyu88/stock_analysis/actions/runs/47834676698) **SUCCESS** |
| PR | [#13](https://github.com/poyu88/stock_analysis/pull/13) |
| Findings | N2／N3／N4／D1 **CLEARED**；N1／N5／N7 **ACCEPTED**；N6 已履行；STALE Note 保留 |
| Merge SHA | `7ab28b1bcff6576a648c100baedc5ad8a6f4173b` |
| master CI（Merge） | Run [`47857958702`](https://github.com/poyu88/stock_analysis/actions/runs/47857958702) **SUCCESS**（headSha＝Merge） |
| FA docs tip（PR head） | `86640d5c35878718d93e18efb0fd7e88db639de6`／CI [`47857788778`](https://github.com/poyu88/stock_analysis/actions/runs/47857788778) SUCCESS |
| Closeout tip | `a01075facf5e2d192b419d49d5871a5bed52bd50`（docs-only Closeout；master CI `47858182481` SUCCESS；私人 MERGE_CLOSEOUT） |
| 仍 PENDING | A-2；A-3（V07-UI 同 revision）；母 T06／VP-005／VP-011；母 T13／T17 |
| 本輪 Closeout 產品碼 | **未修改** |

---

## T13-A-1 Formal UAT Completion（2026-12-07；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **歷史**（其後 Owner FA ACCEPT WITH NOTES → Merge／Closeout） |
| Candidate（產品） | `b675bf2ae750ade5cfc97b9ac2cb20780cf98467` |
| Formal UAT Verdict | **PASS WITH NOTES** |
| Final Acceptance readiness | **READY WITH NOTES**（已接受） |

---

## T13-A-1 D1 Minimal Correction（2026-12-07；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **歷史**（Owner 已接受 D1 Delta → Formal UAT 恢復） |
| Branch／PR | `feature/t13a1-core-gui`／[#13](https://github.com/poyu88/stock_analysis/pull/13) |
| Base Candidate | `52618d0295aa64db44d74ad33cda373418e2946f` |
| RED | `test_d1_*` 3 失敗（`pair_add` 覆寫 `fill_permission`） |
| GREEN | `request_pair_add` → `_block_if_modal_open` |
| ruff／format／mypy | exit **0** |
| pytest | **371 passed**；branch coverage **80.34%** |
| D1 Candidate | `b675bf2ae750ade5cfc97b9ac2cb20780cf98467` |
| D1 CI | Run [`47834452006`](https://github.com/poyu88/stock_analysis/actions/runs/47834452006) **SUCCESS** |
| N2／N3／N4 | **CLEARED**（維持） |
| FA／Merge／A-2 | **未授權** |

---

## T13-A-1 Formal UAT（2026-12-07；歷史暫停）

| 項目 | 值 |
|---|---|
| 任務狀態 | **歷史 PAUSED**（其後 D1 修正＋Delta；見上方 Resume 節） |
| 原 UAT 基準 Candidate | `52618d0295aa64db44d74ad33cda373418e2946f` |
| Formal UAT 報告 | 私人 `20261207_t13a1_formal_uat/UAT_REPORT_T13A1.md` |

---

## T13-A-1 ICR Findings Correction（2026-12-07；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **歷史**（Owner 已接受 Delta → 進入 Formal UAT） |
| Branch／PR | `feature/t13a1-core-gui`／[#13](https://github.com/poyu88/stock_analysis/pull/13) |
| ICR Reviewed Candidate | `77b9dcc07f86f23810b72f0b135f6cb266e90886`（PASS WITH NOTES） |
| Disposition | N3／N4／N2 **FIXED**；N1／N5／N6／N7 **ACCEPTED**（Formal UAT／optional） |
| RED→GREEN | `tests/test_t13a_icr_n3_n4.py` |
| ruff／format／mypy | exit **0** |
| pytest | **368 passed**；branch coverage **80.32%** |
| Correction Candidate | `52618d0295aa64db44d74ad33cda373418e2946f` |
| Correction CI | Run [`47831211495`](https://github.com/poyu88/stock_analysis/actions/runs/47831211495) **SUCCESS**（ruff／mypy／pytest；headSha=Correction） |
| Formal UAT／FA／Merge／A-2 | 見上方 Formal UAT 節（判定 PENDING） |

---

## T13-A-1 Candidate／PR／CI（2026-12-07；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **歷史**（後續 ICR PASS WITH NOTES＠`77b9dcc…`） |
| Branch／PR | `feature/t13a1-core-gui`／[#13](https://github.com/poyu88/stock_analysis/pull/13) |
| Candidate SHA | `77b9dcc07f86f23810b72f0b135f6cb266e90886` |
| Reviewed CI | Run [`47828327459`](https://github.com/poyu88/stock_analysis/actions/runs/47828327459) **SUCCESS**（ruff／mypy／pytest pass；headSha=Candidate） |
| 報告 | `docs/tasks/T13A1_IMPLEMENTATION_REPORT.md` |
| 本機工具（歷史） | ruff／format／mypy exit 0；pytest 359 passed；cov 80.05% |
| Independent CR／Formal UAT／FA／Merge | ICR 已執行（見 Correction 節）；UAT／FA／Merge **未執行** |
| A-2／母 T06／VP-005／VP-011 | **未執行／不宣告 PASS** |

---

## T13-A-1 Implementation Completion／Browser Verification（2026-12-07；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（已併入 Candidate／CI；歷史） |
| 報告 | `docs/tasks/T13A1_IMPLEMENTATION_REPORT.md` |
| ruff／format／mypy | exit **0** |
| pytest | **359 passed**；branch coverage **80.05%** |
| Fill Permission 瀏覽器 | 2330.TW；tombstone `2026-08-19 LOW@2335`；ADD HIGH`2026-08-05`→中央 Modal；取消／Esc 不改狀態；確認後 MANUAL HIGH＋AUTO_FILL LOW；rev+1；Undo 可回退；STALE 中文提示不提交 |
| R2 瀏覽器 | PAN／ZOOM 下 Pointer 拖曳設 suppress 不提交；兩模式正常單擊仍可開 Modal／編輯 |
| Y 軸瀏覽器 | 縮放／平移／重設更新可視高低與 yrange；Revision／Undo 不變 |
| 繁中 | 可見 UI／Modal／feedback 無引擎碼外洩（抽樣） |
| Commit（當時） | 後續 Candidate `77b9dcc…` |
| A-2／正式 UAT／ICR／母項 | **未執行／不宣告 PASS** |

---

## T13-A-1 Y-axis AutoScale + Visible OHLC Extremes（2026-12-07；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（已併入 Implementation Completion） |
| Owner 要求 | 價格軸隨可視行情自動調整；顯示可視區間真實 OHLC 最高 High／最低 Low（獨立於 ZZ／LE）；pan／zoom／重設後同步；**不**改分析狀態／Revision／Undo |
| RED→GREEN | `tests/test_t13a_visible_yscale.py` |
| 實作 | `visible_ohlc_extremes`／`apply_visible_y_autoscale`／`relayoutData` 視圖回呼；`#visible-range-bar` 繁中標示 |
| ruff check／format／mypy | exit **0** |
| pytest | **359 passed**；branch coverage **80.05%** |
| Commit | **NOT_COMMITTED**（待 Owner 授權） |
| A-2／正式 UAT／ICR／母 T06／VP-005／VP-011 | **未執行／不宣告 PASS** |

---

## T13-A-1 Confirmation Modal & Commit Correction（2026-12-05）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（**STOP — AWAITING OWNER REVIEW**；≠ Formal UAT／ICR） |
| 根因 | Fill Permission 確認列在頁底非中央 Modal；`allow_fill_keys` 誤存 `EditResult.affected` 欄位名（`effective_pivots`／`fill_eligibility`）而非 blocked tombstone keys → 確認後 `INVALID_ALLOW_FILL_KEYS`／無新增 |
| 修正 | ADD／PAIR_ADD 之 `TOMBSTONE_BLOCKS_FILL` 回傳確切 blocked keys；中央 overlay Modal；確認原子 ADD+fill；全域繁中使用者訊息；選定列人讀標籤；拖曳 guard |
| RED→GREEN | `tests/test_t13a_modal_and_messages.py` |
| ruff／format／mypy | exit **0** |
| pytest | **349 passed**；branch coverage **80.98%** |
| Owner 案例 | 2330.TW；tombstone `2026-08-19 LOW@2335`；ADD HIGH@2026-08-05 → Modal → 確認後 MANUAL HIGH + AUTO_FILL LOW；rev +1；Undo 可回退 |
| 瀏覽器 | 中央 Modal `display:flex`；確認／Undo／drag-guard suppress 已驗證 |
| Commit | **NOT_COMMITTED** |
| A-2／正式 UAT／ICR | **未執行** |

---

## T13-A-1 GUI Contract Delta（N4／S／R2；2026-12-05；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（**STOP — AWAITING OWNER REVIEW**；≠ Formal UAT／ICR） |
| Owner 裁示 | N4 ADD 棒＝OHLC／LE／AUTO／Effective；`S`＝`LOCK_TOGGLE`；R2 單擊在 PAN／ZOOM 下仍可編輯 |
| 契約差異 | SPEC §9.1.1／§9.1.2／§9.1.3；`DECISIONS_AND_HANDOFF` 追記；**未改** T06／T07 |
| RED→GREEN | `tests/test_t13a_contract_delta.py`＋既有 controller／modes／round2 對齊 |
| 實作 | 統一 `BAR_CANDIDATE`；`LOCK_TOGGLE`；移除單擊 `DRAG_ACTIVE` 阻擋；hotkeys `S` |
| ruff check／format／mypy | exit **0** |
| pytest | **340 passed**；branch coverage **80.23%** |
| 真實資料路徑 | 2330.TW 1y；`2026-04-15` H=**2100** LE HIGH；OHLC／LE／AUTO ADD HIGH＝**SUCCESS**（各獨立 session；ZOOM 不擋） |
| 瀏覽器 | `http://127.0.0.1:8055/`；LE／OHLC／AUTO（含 PAN）clickData→修訂前進；`S`→鎖定切換；Ctrl+Z Undo |
| Commit | **NOT_COMMITTED**（待 Owner 授權） |
| A-2／正式 UAT／ICR | **未執行** |

---

## T13-A-1 UI/UX round-2（提示整合／hover／LE 採納／中文回饋；2026-12-05；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（已併入 Contract Delta） |
| 範圍 | 單一 ops hint；hover 去內部 id；GUI 中文回饋；ADD＋LE→ZZ 採納（Application） |
| N4 根因 | ADD HIGH 點 LE 觸發 `LAYER_NOT_EDITABLE`（overlay 非編輯序列）；≠ ADD LOW 誤解 |
| 契約 | 其後由 Owner 核准寫入 §9.1（見上節） |
| ruff／format／mypy | exit **0** |
| pytest | **333 passed**；branch coverage **~80.60%** |
| Commit | **NOT_COMMITTED** |

---

## T13-A-1 UI/UX 模式醒目／LE 唯讀／OHLC 分行（2026-12-05；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（已併入 round-2） |
| 範圍 | 模式徽章、快捷鍵說明、LE 唯讀圖例／hover、OHLC 分行、選定高亮、圖例上移 |
| 契約 | **未改** Frozen 編輯語意；N4 改以 `meta.layer`（name 後備） |
| RED→GREEN | `tests/test_t13a_ui_ux.py`＋既有 kline／chrome 調整 |
| ruff／format／mypy | exit **0** |
| pytest | **329 passed**；branch coverage **~80.74%** |
| Commit | **NOT_COMMITTED**（待 Owner 授權） |

---

## T13-A-1 UI 極點面板捲軸＋繁中 polish（2026-12-05；本機 Feature；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（已併入後續 UX 輪） |
| 範圍 | 繁中／期間 6M／1Y…／查詢列；右側 `#pivot-table-panel` 固定 `55vh`＋`overflowY: auto` |
| 契約 | **未改** Frozen §9.1 快捷鍵／D07 period values／T06–T09 語意 |
| RED→GREEN | `tests/test_t13a_ui_chrome.py`（含捲軸斷言） |
| ruff check／format／mypy | exit **0** |
| pytest | **324 passed**；branch coverage **~80.68%** |
| Commit | **NOT_COMMITTED**（待 Owner 授權） |

---

## T13-A-1 UI 繁中／查詢列小幅修正（2026-12-05；本機 Feature；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（已併入下一輪 polish） |
| 範圍 | layout／callbacks／Modal 文案繁中；期間顯示 6M／1Y…（value 仍 6mo／1y…）；查詢列單列 |
| 契約 | **未改** Frozen §9.1 快捷鍵／D07 period values／T06–T09 語意 |
| RED→GREEN | `tests/test_t13a_ui_chrome.py`；調整既有 helper 斷言 |
| ruff check／format／mypy | exit **0** |
| pytest | **323 passed**；branch coverage **~80.68%** |
| Commit | **NOT_COMMITTED**（待 Owner 授權） |

---

## T13-A-1 Core GUI Implementation（2026-12-05；本機 Feature）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（AWAITING A-1 IMPLEMENTATION REVIEW） |
| Branch | `feature/t13a1-core-gui` |
| Base／Freeze docs | `700b914…`／Freeze Commit `71ac0b0…` |
| 依賴 | `dash>=4.5.2` 已 lock（僅 GUI 框架；companion 隨 dash 解析） |
| RED | 模式／N4／N5／controller／create_app 測試先寫後綠 |
| GREEN | `app.application.*`＋`app.ui.create_app`／callbacks／layout；`python -m app.ui` |
| ruff check | exit **0** |
| ruff format --check | exit **0** |
| mypy | exit **0** |
| pytest | **318 passed**；branch coverage **≥80%**（本輪約 80.58%） |
| 瀏覽器開發驗證 | `http://127.0.0.1:8055/` HTTP 200；layout markers 可見（**≠** 正式 UAT／ICR） |
| A-2／A-3／正式 UAT／ICR | **未執行** |
| 母 T06／VP-005／VP-011 | **PENDING**（不宣告 PASS） |

---

## T13-A Final Contract Freeze（2026-12-05；docs-only；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CONTRACT_FROZEN**（歷史；其後 A-1 Implementation） |
| Base SHA | `700b914573a59ff3209865b3179d8e78009d131f` |
| 契約 | SPEC §9.1／§9.2 Final |

---

## T13-A Partial Contract Freeze（2026-12-05；docs-only；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CONTRACT_PARTIAL**（歷史；已由 Final Freeze 取代） |
| Base SHA | `700b914573a59ff3209865b3179d8e78009d131f` |
| 其時 OPEN | R1／R2／R4／R5、P1–P4 |

---

## T09 Merge／Closeout（2026-12-05；docs-only）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CLOSED** |
| Accepted Product Candidate | `3a10b834d729e1dce16d19f22e1a723f6be5547b` |
| Merge SHA | `bc3350228d58d68e382e721c2f4a8113bfdc88d9` |
| master CI（Merge） | Run `47464890368` SUCCESS |
| Independent CR | **PASS WITH NOTES**（N1 **ACCEPTED**；N2 **CLEARED**；N3 **ACCEPTED**／不宣稱 auto-assert 已修復） |
| Formal UAT | **PASS**（14／0／0） |
| 完整 V07／母 V05／VP-005／完整 V02／VP-003／VP-011 | **PENDING** |
| 瀏覽器下載／同 revision | **PENDING＠T13-A** |
| 本輪變更 | **僅**結案文件；產品碼／測試／Frozen 契約不變 |
| Closeout tip | 見本 Commit 完成後之 master tip（報告／私人 MERGE_CLOSEOUT；不預填自指 SHA） |

---

## T09 Implementation／TDD（2026-12-05；本機 Feature；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（歷史；其後 Push／ICR／UAT／FA／Merge／Closeout） |
| Branch | `feature/t09-pivot-export` |
| Base SHA | `972fdda15258bbce4f72dad975074d8823260e70` |
| Contract Freeze docs | `1f2060490a44f4bfa600ec5b6c07741f23c585e2` |
| 契約 | SPEC §8.2 |
| 依賴 | **無**新增；stdlib `csv` |
| RED | `ModuleNotFoundError: No module named 'app.exporting'`（`tests/test_pivots_csv.py` collection） |
| GREEN | `export_pivots_csv`＋9 合成案例 PASS |
| ruff check | exit **0** |
| ruff format --check | exit **0** |
| mypy | exit **0**（28 source files） |
| pytest | **293 passed**；branch coverage **87.08%**（≥80%） |
| V07 | 工廠合成子集本機覆蓋；**不**宣告完整 V07 PASS（瀏覽器下載＠T13-A） |
| 母 VP-005 | **PENDING** |

---

## T09 Contract Freeze（2026-12-05；docs-only）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CONTRACT_FROZEN** |
| Base SHA | `972fdda15258bbce4f72dad975074d8823260e70` |
| 契約 | SPEC §8.2（D08-T09；點位 CSV 工廠） |
| 公開 API | `export_pivots_csv(committed_session) -> ExportResult` |
| 列序 | 保留 `effective_pivots` 結構序；覆蓋舊 series/date/type |
| 必要測試 | 同棒雙極兩種合法結構序（非可選） |
| V07／實作 | **未執行**（Frozen ≠ PASS／Implementation） |
| RED／GREEN／REGRESSION | 當輪未執行（僅文件） |
| 產品碼／依賴 | **未變更** |

---

## T08 Merge／Closeout（2026-12-04；docs-only）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CLOSED** |
| Accepted Product Candidate | `4d161397afe71acb8e749a5e8e08adf60c96fcc4` |
| FA tip | `a46555ca1f0ca2e06f84159050fad3dbbf0a111a` |
| Merge SHA | `fcf198ba5af57d93d744af5d8ae6862e6424ebff` |
| master CI（Merge） | Run `47341211733` SUCCESS |
| Independent CR | **PASS WITH NOTES**（N1 ACCEPTED；N2／N3 **CLEARED**；N4／N5 OPEN→T13-A） |
| Formal UAT | **PASS**（17／0／1；UAT-14 PENDING＠T13-A） |
| 完整 V02／VP-003／母 V05／VP-005／VP-011 | **PENDING** |
| 本輪變更 | **僅**結案文件；產品碼／Frozen 契約不變 |
| Closeout tip | 見本 Commit 完成後之 master tip（報告／私人 MERGE_CLOSEOUT；不預填自指 SHA） |

---

## T08 Owner Final Acceptance（2026-12-04；docs-only；PR #11；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **FINAL_ACCEPTED**（歷史；其後已 Merge／Closeout） |
| Accepted Product Candidate | `4d161397afe71acb8e749a5e8e08adf60c96fcc4` |
| Candidate CI | Run `47337819697` SUCCESS |
| Independent CR | **PASS WITH NOTES**（N1 接受；N2／N3 其後 CLEARED；N4／N5→T13-A） |
| Formal UAT | **PASS**（17／0／1；UAT-14 PENDING＠T13-A） |
| 完整 V02／VP-003 | **PENDING**（≠ 本輪工廠 UAT PASS） |
| 本輪變更 | **僅**驗收／任務文件；**不**改產品碼／Frozen／Candidate |
| Merge／Closeout | 其後已 Merge／Closeout |

---

## T08 Implementation／TDD（2026-12-04；本機 Feature；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（歷史；其後 Push／ICR／UAT／FA） |
| Branch | `feature/t08-kline-visualization` |
| Base SHA | `af1e29ce9743a72cf45ebd4ae5868e814a08dfd0` |
| Contract Freeze docs | `d0b55f0d3aa862007ee0b362418e44c22bce3e4e` |
| Implementation SHA | `4d161397afe71acb8e749a5e8e08adf60c96fcc4` |
| 契約 | SPEC §8.1 |
| 依賴 | `plotly>=7.2.0`（已入 `pyproject.toml`／`uv.lock`）；**未**加 Dash |
| RED | `ModuleNotFoundError: app.visualization`（`tests/test_kline_figure.py` collection） |
| GREEN | `build_kline_figure`＋12 合成案例 PASS |
| ruff check | exit **0** |
| ruff format --check | exit **0** |
| mypy | exit **0**（26 source files；plotly 精確 `ignore_missing_imports`） |
| pytest | **284 passed**；branch coverage **86.83%**（≥80%） |
| V02 | 圖表工廠合成子集本機覆蓋；**不**宣告完整 V02 PASS（瀏覽器＠T13-A） |

---

## T08 Contract Freeze（2026-12-04；docs-only；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CONTRACT_FROZEN**（歷史；其後已 Implementation） |
| Base SHA | `af1e29ce9743a72cf45ebd4ae5868e814a08dfd0` |
| Docs Commit | `d0b55f0d3aa862007ee0b362418e44c22bce3e4e` |
| 契約 | SPEC §8.1（圖層＋Click Customdata） |
| TASK_PLAN | T13-A／T13-B 分階段；T17→T13-B |
| RED／GREEN／REGRESSION | 當輪未執行（僅文件） |

---

## T07 Merge／Closeout（2026-12-04；docs-only）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CLOSED** |
| Accepted Product Candidate | `3a9a875ae05028e6f6babdecfa4431b8180d7aa5` |
| FA docs tip | `8fa336ea77db97a950105bc4d884cd72e1619ec4` |
| Merge SHA | `8de6fcb269c712bd64921898569dea21cf6aa666` |
| master CI（Merge） | Run `47330528536` SUCCESS |
| Independent CR | **PASS WITH NOTES**（N1–N3 CLEARED；N4–N6 OPEN／非阻擋） |
| Formal UAT | **PASS**（16／0／0） |
| V06／VP-005d | **PASS** |
| 母 V05／VP-005 | **PENDING** |
| 本輪變更 | **僅**結案文件；產品碼／Frozen 契約不變 |
| Closeout tip | 見本 Commit 完成後之 master tip（報告／私人 MERGE_CLOSEOUT；不預填自指 SHA） |

---

## T07 Owner Final Acceptance（2026-12-04；docs-only；PR #10；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **FINAL_ACCEPTED**（歷史；其後已 Merge／Closeout） |
| Accepted Product Candidate | `3a9a875ae05028e6f6babdecfa4431b8180d7aa5` |
| Candidate CI | Run `47326986778` SUCCESS |
| Independent CR | **PASS WITH NOTES**（N1–N3 CLEARED；N4–N6 OPEN／非阻擋） |
| Formal UAT | **PASS**（16／0／0） |
| V06／VP-005d | **PASS** |
| 母 V05／VP-005 | **PENDING** |
| 本輪變更 | **僅**驗收／任務文件；產品碼／Frozen 契約不變 |
| Merge／Closeout | 其後已 Merge／Closeout |

---

## T07 Formal Fixed-Market UAT（2026-12-04；私人證據；PR #10；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **UAT_COMPLETE_AWAITING_FA**（歷史；其後 Owner FA） |
| Candidate | `3a9a875ae05028e6f6babdecfa4431b8180d7aa5` |
| CI | Run `47326986778` SUCCESS |
| Independent CR | PASS WITH NOTES；N1–N3 CLEARED；N4–N6 非阻擋（Owner 接受） |
| UAT | **PASS** 16／0／0（FIXED_MARKET／SYNTHETIC／PRIVATE_FIXTURE／ENV） |
| 證據 | 私人 `20261204_t07_formal_uat/UAT_REPORT_T07.md` |
| 產品碼／Frozen | **未修改** |
| V06／VP-005d／母 V05 | 其後 FA 登錄 PASS／PENDING |
| 本輪未授權 | FA／Merge／Closeout（歷史） |

---

## T07 CR Golden N1–N3（2026-12-04；test-only；PR #10；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **N1_N2_N3_LOCAL**（歷史；其後 Formal UAT） |
| Baseline Candidate | `8e86a118d38b1109acf9c6dfab2a0babd5ced28a` |
| 範圍 | **僅** `tests/test_session_undo.py`＋本狀態；**未**改產品碼／Frozen |
| N1 | 更名 ERROR 案＋真實 CONFLICT（`PIVOT_LOCKED`）＋NO_OP duplicate 不壓栈 |
| N2 | Smart Fill／Tombstone／Lock／Demote／Pair REMOVE 整包 Undo |
| N3 | 30 步淘汰鎖定最舊 snapshot revision／content 身分 |
| N4～N6 | 維持 OPEN／非阻擋（本輪不處理） |
| REGRESSION | ruff／format／mypy 0；pytest **272 passed**；cover **86.34%** |
| V06／VP-005d／母 V05 | **PENDING** |
| Push／PR | 本輪授權 Push 至 PR #10 |

---

## T07 Implementation／TDD（2026-12-04；Feature Branch；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（歷史；其後已 Push／CR） |
| 契約 | SPEC §6.4（D03-T07 Frozen @ `f76b785…`） |
| Base／Frozen | master `27e2e2d…`；Freeze `f76b785…` |
| Branch | `feature/t07-session-undo` |
| 實作 | `src/app/editing/workspace.py`；`Session.session_id`；候選 `history=()` |
| 測試 | `tests/test_session_undo.py`（初版 13 案） |
| Candidate | `8e86a118d38b1109acf9c6dfab2a0babd5ced28a` |
| Feature CI | Run `47322270597` SUCCESS |
| Independent CR | **PASS WITH NOTES**（N1–N3 本輪補強；N4–N6 OPEN） |
| V06／VP-005d | **PENDING** |
| 母 V05／VP-005 | **PENDING** |

### T07 REGRESSION 命令結果（2026-12-04；初版實作）

| 命令 | Exit |
|---|---|
| `uv run --locked ruff check .` | 0 |
| `uv run --locked ruff format --check .` | 0 |
| `uv run --locked mypy` | 0 |
| `uv run --locked pytest -q` | 0（265 passed；cover **86.34%**） |

---

## T07 D03-T07 Contract Freeze（2026-12-04；docs-only；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CONTRACT_FROZEN**（歷史；其後已進入實作） |
| 契約 | SPEC §6.4（D03-T07） |
| Base master | `27e2e2dcd17048062ed390a3294e9f19db555a6d` |
| Branch | `feature/t07-session-undo` |
| Freeze Commit | `f76b785cc7975f5b22067383b090efbb78f0fa49` |
| 本輪變更 | **僅**權威文件 Freeze；**無**產品碼／測試碼 |
| V06／VP-005d | **PENDING**（Frozen ≠ PASS） |
| 母 V05／VP-005 | **PENDING** |

---

## T06-C Merge／Closeout（2026-12-04；docs-only）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CLOSED** |
| Accepted Product Candidate | `e4255b120ff617b310c8087bcf787de69ce85026` |
| FA docs tip | `7979179ea8d534254b290269cd2bdb87e44c3f7b` |
| Merge SHA | `ed8b414a3cfe371ecf3431d9bc46c69685180144` |
| master CI（Merge） | Run `47310230308` SUCCESS |
| Independent CR | **PASS WITH NOTES**（N2 CLEARED） |
| Formal UAT | **PASS**（16／0／1） |
| V05c／VP-005c | **PASS** |
| 母 V05／VP-005 | **PENDING** |
| 本輪變更 | **僅**結案文件；產品碼／Frozen 契約不變 |
| Closeout tip | 見本 Commit 完成後之 master tip（報告／私人 MERGE_CLOSEOUT；不預填自指 SHA） |

---

## T06-C Owner Final Acceptance（2026-12-04；docs-only；PR #9；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **FINAL_ACCEPTED**（歷史；其後已 Merge／Closeout） |
| Accepted Product Candidate | `e4255b120ff617b310c8087bcf787de69ce85026` |
| Candidate CI | Run `47300366387` SUCCESS |
| Independent CR | **PASS WITH NOTES**（N2 CLEARED） |
| Formal UAT | **PASS**（16／0／1） |
| V05c／VP-005c | **PASS** |
| 母 V05／VP-005 | **PENDING** |
| 本輪變更 | **僅**驗收／任務文件；產品碼／Frozen 契約不變 |
| Merge／Closeout | 其後已執行（見上節） |

---

## T06-C N2 Golden Completion（2026-12-04；test-only；PR #9）

| 項目 | 值 |
|---|---|
| 任務狀態 | **N2_GOLDEN_LOCAL**（Owner 接受 ICR PASS WITH NOTES；補 EV-PARAM／EV-C06；≠ V05c PASS） |
| Baseline Candidate | `ddfbeadd5197a4d15dde097cc9acad2189686399` |
| Branch | `feature/t06c-exceptional-volatility` |
| 契約 | SPEC §6.3／VALIDATION V05c；ICR-T06C-N2 |
| 範圍 | **僅** `tests/test_pivot_t06c.py`＋本狀態；**未**改產品碼／Frozen 契約 |
| RED／GREEN | 行為已由 ICR 探針確認；新增 Golden **首跑即綠**（鎖定既有行為；**未虛構 RED**） |
| 新增案例 | `test_ev_param_relative_only_*`；`test_ev_param_median_zero_*`；`test_ev_param_no_previous_close_*`；`test_ev_param_absolute_threshold_*`；`test_ev_c06_no_prior_*`；`test_ev_c06_prior_low_*`；`test_ev_c06_remove_prior_*` |
| REGRESSION | ruff／format／mypy exit 0；**252 passed**；branch cover **86.65%** |
| V05c／VP-005c | **PENDING** |
| 母 V05／VP-005 | **PENDING** |
| UAT／Merge | **未授權** |

### REGRESSION 命令紀錄（本機）

```text
uv sync --locked --dev          → exit 0
uv run --locked ruff check .    → exit 0
uv run --locked ruff format --check . → exit 0
uv run --locked mypy            → exit 0
uv run --locked pytest -q       → exit 0；252 passed；cover 86.65%
```

---

## T06-C Implementation／TDD（2026-12-04；Feature Branch；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **IMPLEMENTATION_LOCAL**（D03-T06-C Frozen；≠ V05c PASS） |
| Baseline Freeze tip | `b3dfbfe3835833d42126e09ff8d91d52e163c36b` |
| Branch | `feature/t06c-exceptional-volatility` |
| 契約 | SPEC §6.3 |
| RED／GREEN | `tests/test_pivot_t06c.py`（死結／Pair／R2／EV／禁同棒 FILL／C07） |
| REGRESSION | ruff／format／mypy exit 0；**245 passed**；branch cover **86.05%** |
| V05c／VP-005c | **PENDING**（本機合成 ≠ 正式 PASS） |
| 母 V05／VP-005 | **PENDING** |
| Push／PR／UAT | **未授權** |

### REGRESSION 命令紀錄（本機）

```text
uv sync --locked --dev          → exit 0
uv run --locked ruff check .    → exit 0
uv run --locked ruff format --check . → exit 0
uv run --locked mypy            → exit 0
uv run --locked pytest -q       → exit 0；245 passed；cover 86.05%
```

---

## T06-C Final Contract Freeze（2026-12-04；文件-only；歷史）

| 項目 | 值 |
|---|---|
| 任務狀態 | **D03-T06-C FROZEN**（其後已進入實作；見上節） |
| Baseline | `72b5a5b5f621676e870b4183903b59af0e882532` |
| Freeze Commit | `b3dfbfe3835833d42126e09ff8d91d52e163c36b` |

---

## ENG-GOV-ISO-LIFECYCLE Phase 2 — Template v1.2.0 Adoption（2026-12-03）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CLOSED**（治理 Adoption Closeout） |
| Baseline | `7a4259b07dbb9af193fba456aafbeed6d299dec7` |
| Branch | `docs/eng-gov-iso-lifecycle-1.2.0-adoption`（已 MERGED） |
| Candidate SHA | `51ff8f257c7aa0308dfc33e0641e481aab9ff5a1` |
| Final Acceptance tip | `e5ddb86f3d6d0a5221277e69a83a75ed4c1eb951` |
| Merge SHA | `58f05dc08bb44680fe26b42ff7a496f2d695a903` |
| Adopted Tag／SHA | `v1.2.0`／`0d854731875fd058874e884b0bc94b7561ef0fcb` |
| 範圍 | 文件-only；無 RED／GREEN 產品碼 |
| Development CR | `DEV_CR_eng_gov_iso_lifecycle_1_2_0_adoption.md`：**PASS WITH NOTES**（N1～N3 OPEN／非阻擋） |
| Independent CR | **PASS WITH NOTES**（ICR-ADOPT-N1～N4 OPEN／非阻擋；Clean Clone 235＋1 skipped） |
| Feature CI | Run `47068422559` SUCCESS（Candidate）；`47069760998` SUCCESS（FA tip） |
| master CI（Merge） | Run `47069874264` SUCCESS（`headSha`＝Merge） |
| Closeout tip | 本摘要為紀錄性 Closeout 同步（不預填自身 SHA） |

---

## T06-B 現況摘要（2026-12-02；Final Closeout）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CLOSED** |
| Base master（合併前） | `c0b7c997c3c626a1af04b920d79f64672ed5bfaf` |
| Branch | `feature/t06b-smart-reconciliation`（保留；已 MERGED） |
| Accepted Product Candidate | `11831aa338e22b42393f8666c19fbd1d1aa77cf2` |
| Prior Candidate | `07092b0efb5f3e7fdbfba739ef4a4bca2cd57ca5` |
| Final Acceptance Docs tip | `6f55b3826c32c75b7cdadf4ced4ce87ac7682f63` |
| Merge SHA | `4cfe7af68b8671036371e31c7896da7356f1cac6` @ 2026-12-02T05:41:20Z |
| PR | #7 MERGED |
| Candidate CI | Run `46815603226` SUCCESS（`headSha`＝Candidate） |
| Feature tip CI（文件） | Run `46818809692` SUCCESS（`headSha`＝`6f55b38…`） |
| master CI（Merge） | Run `46818941305` SUCCESS（`headSha`＝Merge SHA） |
| 契約 | SPEC §6.2（D03-T06-B；含 Lock／Historical Intent／Demote／Pair） |
| Development CR | `DEV_CR_T06B.md`：**PASS WITH NOTES** |
| Independent CR | **PASS WITH NOTES**（Owner 接受；ICR-T06B-N1～N5 OPEN／非阻擋） |
| Formal UAT | **PASS**（13／13） |
| Freeze pytest | **236 passed**；cover **86.52%** |
| ICR Clean Clone pytest | **235＋1 skipped**；cover **86.52%** |
| V05b／VP-005b | **PASS** |
| 母 V05／VP-005 | **PENDING** |
| Owner GUI R5 | 原始 **8／0／2** 保留（不得改寫 10／10） |

### T06-B TDD 紀錄（真實；追加）

| 步驟 | 說明 | Evidence | 狀態 |
|---|---|---|---|
| FREEZE | D03-T06-B／SPEC §6.2 及任務／VP 最小更新（Feature Branch） | docs diff | DONE |
| RED | master `editing` 對 pe04／pe08 新斷言：**2 failed**（pe04=`NEEDS_SMART_FILL`≠SUCCESS；pe08=`NEEDS_SMART_FILL`≠`TOMBSTONE_BLOCKS_FILL`） | 本輪還原 master 檔後 pytest `--no-cov` | FAIL（預期） |
| GREEN | `reconcile` smart fill＋`commands` 統一重派／B01／N3／Feedback | 程式 diff | PASS |
| REFACTOR | format／訊息字串整理；`reconcile_effective_pivots` 薄層 | 程式 diff | PASS |
| REGRESSION | 下方工具表 | 本機 | PASS（本機≠正式 V05b） |

### T06-B REGRESSION（2026-12-01；Development 初版；歷史保留）

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | **90** files already formatted（初版時間點；後文 Remediaton 表為 **91**） | PASS |
| `uv run --locked mypy` | 0 | Success: 22 source files | PASS |
| `uv run --locked pytest -q` | 0 | **205 passed**；branch cover **88.26%** | PASS |

### T06-B CR Remediation REGRESSION（2026-12-01；追加；歷史）

| 步驟 | 說明 | Evidence | 狀態 |
|---|---|---|---|
| OR-N1 | `derive_effective_pivots` 改回 Base-only；完整重派＋conflict 僅 `reconcile_effective_pivots` | `reconcile.py`；`test_or_n1_*` | DONE |
| OR-N2 | 初版 format=90 vs 報告 91：保留上表歷史；本輪重跑記實際檔數 | 本表 | DONE |
| OR-N3 | `total_auto_fill_count` 語意澄清（絕對總數≠本次新增） | `commands.py`；feedback／pe04 | DONE |
| pe10 | 失敗保 tombstone＋pe10b 成功 LOW@5 補點；pe09 同鍵解除 | pe10／pe10b／pe09 | DONE |
| N2 Path B | 自初始 Session 重播事件前綴 | `test_n2_event_replay_prefixes` | DONE |
| RED 原始終端 | **未封存檔案**；僅 TDD_STATUS 摘要；不補造 | 缺口記錄 | OPEN／Accepted |

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | **91** files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 22 source files | PASS |
| `uv run --locked pytest -q` | 0 | **209 passed**；branch cover **88.35%** | PASS |

### T06-B Candidate Freeze REGRESSION（2026-12-01；追加；本機≠CI／≠V05b）

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | **91** files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 22 source files | PASS |
| `uv run --locked pytest -q` | 0 | **209 passed**；branch cover **88.35%** | PASS |

### T06-B Lock／Historical Intent Authorized Evolution（2026-12-02；本機未 Commit；≠新 Candidate Freeze）

| 項目 | 值 |
|---|---|
| 授權 | Owner Final Contract Evolution（維持方案 A；Lock≠Source；Historical Intent B；atomic `allow_fill_keys`） |
| Candidate Freeze | **未執行**（基線仍 `07092b0e…`；本輪修改留本機 Feature Branch） |
| 新測試 | `tests/test_pivot_lock_and_fill_permission.py`；既有 smart_fill／editing 最小斷言演進 |
| V05b／VP-005b／母 V05 | **PENDING**（未授權 Independent CR／正式 UAT／Merge） |

| 步驟 | 說明 | Evidence | 狀態 |
|---|---|---|---|
| RED | Lock／Fill Permission／REMOVE_REQUIRES_SAME_PIVOT／Historical Intent 新斷言先失敗 | 本輪開發過程 pytest | FAIL（預期） |
| GREEN | `models` LOCK／UNLOCK／`allow_fill_keys`／Session lock＋eligibility；`commands`／`reconcile` 最小演進 | 程式 diff（未 Commit） | PASS |
| REFACTOR | ruff／format；訊息與 helper 整理 | 工具表 | PASS |
| REGRESSION | 下方工具表 | 本機 | PASS（本機≠CI／≠V05b） |

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | **92** files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 22 source files | PASS |
| `uv run --locked pytest -q` | 0 | **217 passed**；branch cover **87.66%** | PASS |

### T06-B R5 Demotion／Adjacent Manual Pair REMOVE（2026-12-02；本機未 Commit）

| 項目 | 值 |
|---|---|
| 授權 | Owner R5：Demotion＋相鄰兩 MANUAL 原子刪除＋Confirmation Modal |
| Candidate Freeze | **未執行** |
| 新測試 | `tests/test_pivot_demote_and_pair_remove.py`（synthetic Auto PivotSet） |
| V05b／母 V05 | **PENDING** |

| 步驟 | 說明 | 狀態 |
|---|---|---|
| RED | 新 Golden 先失敗（缺 DEMOTE／pair／preview） | FAIL（預期） |
| GREEN | `DEMOTE`、`pair_pivot_id` REMOVE、`preview_remove_alternatives`、strict `allow_fill_keys` | PASS |
| REFACTOR | ruff／format／型別 | PASS |
| REGRESSION | 下方工具表 | PASS（本機≠CI／≠V05b） |

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | formatted check | PASS |
| `uv run --locked mypy` | 0 | Success: 22 source files | PASS |
| `uv run --locked pytest -q` | 0 | **227 passed**；branch cover **86.02%** | PASS |

Coverage 自 R4 87.66%→86.02%：主因 `commands.py` 新增 Demote／Pair／preview 分支（部分錯誤路徑尚未逐一覆蓋）；總量仍 ≥80%。

### T06-B R5 Owner Review Remediation（2026-12-02；追加；未 Commit）

| 步驟 | 說明 | 狀態 |
|---|---|---|
| Owner Trial | 8 PASS／0 FAIL／2 PENDING（R5-04／R5-09） | Owner 回報 |
| Remediation | Pair REMOVE 強制要求 primary 單點為 `REMOVE_REQUIRES_SAME_PIVOT`（`PAIR_REMOVE_NOT_APPLICABLE`） | DONE |
| 測試擴充 | R5-04／R5-09 矩陣 Golden 增補於 `test_pivot_demote_and_pair_remove.py` | DONE |
| REGRESSION | 下方工具表 | PASS（本機≠CI／≠V05b） |

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | **94** files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 22 source files | PASS |
| `uv run --locked pytest -q` | 0 | **236 passed**；branch cover **86.75%** | PASS |

### T06-B Candidate Freeze #2 REGRESSION（2026-12-02；Owner 授權 Freeze／Commit／Push／CI）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CANDIDATE_FREEZE #2**（≠ Merge／Closeout；≠ Ind.CR／正式 UAT） |
| Prior Candidate | `07092b0efb5f3e7fdbfba739ef4a4bca2cd57ca5` |
| New Candidate | `11831aa338e22b42393f8666c19fbd1d1aa77cf2` |
| Owner Acceptance | R5 Readiness 接受；R5-04／R5-09 Engine 證據關閉；原始 8／10 人工紀錄保留 |
| CR Note | `test_r5_09_left_right_candidates_no_triple` 已改硬斷言（無 soft fallback） |
| Freeze vs ICR pytest | Freeze **236 passed**；ICR Clean Clone **235＋1 skipped**（私有原型；ICR-T06B-N1） |

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | **93** files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 22 source files | PASS |
| `uv run --locked pytest -q` | 0 | **236 passed**；branch cover **86.52%** | PASS |

---



## T06-A 現況摘要（2026-12-01；Final Closeout）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CLOSED** |
| Base master（合併前） | `b283566300f3ddb3811f715331dc7351cf08fc0f` |
| Branch | `feature/t06a-core-editing`（保留；已 MERGED） |
| Implementation SHA | `24a6b6f5b1687d0e8482101ffa023fad50d460d3` |
| Reviewed／Candidate／CI Head | `d9c5cba45584b12694b0ab38079da49307411dcb` |
| Prior tip（歷史） | `2f37e31da0196b855415b6ae8d4af62bfd2aba37`；CI `46548246623` SUCCESS |
| Merge SHA | `7ebb60631066edcca73a37c859ffc1d7bd4a0dd2` @ 2026-12-01T01:41:16Z |
| PR | #6 MERGED |
| Reviewed CI（Feature） | Run `46549917328` SUCCESS（`headSha`＝Candidate） |
| master CI（Merge） | Run `46555319538` SUCCESS（`headSha`＝Merge SHA） |
| 契約 | SPEC §6.1（R1-B／R5-A／R6）；D03-T06-A 已落地 |
| Development CR | **PASS WITH NOTES**（Owner 接受） |
| Independent CR | **PASS WITH NOTES**（Owner 接受） |
| 固定行情 UAT | **PASS**（2330.TW 1y；13／13）＋SYN-01～03 **PASS** |
| 開發環境 pytest | **194 passed**；cover **88.78%** |
| Clean Clone pytest | **193 passed＋1 skipped**（私有原型 SHA；skip≠完整性 PASS）；cover **88.78%** |
| V05a／VP-005a | **PASS** |
| 母 V05／VP-005 | **PENDING** |
| CR-T06A-N1～N4 | OPEN／非阻擋（Owner 接受） |
| OR-N4 | Accepted Non-blocking（維持） |

### OR-N1～N5 狀態語意（明確區分）

| ID | Status | 說明 |
|---|---|---|
| OR-N1 | **RESOLVED** | 文件現況同步；已驗證不標 CLOSED／READY_FOR_MERGE／正式 V05a PASS |
| OR-N2 | **RESOLVED**（可達） | pe19–24；不可達分支已記錄（非 Coverage 強造） |
| OR-N3 | **RESOLVED** | 單一錯誤碼；本輪修正 pe11 命名並補 PRICE_DIRECTION Golden |
| OR-N4 | **Accepted Non-blocking** | Original RED 終端輸出不可取得；摘要保留；不補造、不改時間戳 |
| OR-N5 | **RESOLVED** | SPEC §6.1 第 2 點＋docstring；候選 ≠ T07 正式提交 |

### T06-A TDD 紀錄（真實；追加）

| 步驟 | 說明 | Evidence | 狀態 |
|---|---|---|---|
| FREEZE | D03-T06-A 文件凍結；任務拆分落地 | PRD／SPEC§6.1／TASK／VP／VALIDATION | DONE |
| RED | stub `apply_edit`／`derive` 回 `NotImplementedError`；`tests/test_pivot_editing.py` **26 failed**（行為未滿足；coverage gate 亦 FAIL） | 本輪首次 pytest RED（**僅摘要**；OR-N4 Accepted Non-blocking） | FAIL（預期） |
| GREEN | `editing/commands.py`＋`reconcile.py`；`EditResult`；ADD／REMOVE／tombstone／revision | 程式 diff | PASS |
| REFACTOR | 抽出 `_replay`；`DomainError` 對齊；測試 ruff 清理；`EditResult` 置於 `Session` 之後 | 程式 diff | PASS |
| REGRESSION | 初版成熟工具鏈；186 passed；cover 88.27% | 下方初版表（保留） | PASS |
| OR Remediation | pe19–24 Characterization（無虛構 RED）；單一 code；docstring；文件同步 | 下方 Remediation 表 | PASS |
| Final Freeze | §6.1 引用修正；pe11 更名；PRICE_DIRECTION Golden（Characterization，無虛構 RED）；狀態語意澄清 | 下方 Final 表 | PASS |

### T06-A Final Notes Remediation REGRESSION（2026-12-01；追加）

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv sync --locked --dev` | 0 | Resolved／Checked OK | PASS |
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | 89 files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 22 source files | PASS |
| `uv run --locked pytest -q` | 0 | **194 passed**；branch cover **88.78%** | PASS |

### T06-A REGRESSION 命令結果（2026-12-01；初版，保留）

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv sync --locked --dev` | 0 | Resolved／Checked OK | PASS |
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | 88 files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 22 source files | PASS |
| `uv run --locked pytest -q` | 0 | **186 passed**；branch cover **88.27%** | PASS |

### T06-A Owner Review Remediation REGRESSION（2026-12-01；追加）

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv sync --locked --dev` | 0 | Resolved／Checked OK | PASS |
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | 89 files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 22 source files | PASS |
| `uv run --locked pytest -q` | 0 | **192 passed**；branch cover **88.57%** | PASS |

---

## T05 現況摘要（2026-11-30；Final Closeout）

| 項目 | 值 |
|---|---|
| 任務狀態 | **CLOSED** |
| Implementation SHA | `928633d5da698388c99dd11046d87d0472ea6288` |
| Reviewed／Candidate／CI Head | `c767b4a402a9ba7edc687f00dd4642bc2f618ac4` |
| Merge SHA | `6ef5c64e0d6afbeed1ab03c9ab11aa84053fee4c` |
| PR | #5 MERGED @ 2026-11-30T06:55:32Z |
| Reviewed CI | Run `46367696997` SUCCESS |
| master CI（Merge） | Run `46369854854` SUCCESS（`headSha`＝Merge SHA） |
| 開發環境 pytest | **160 passed** |
| Clean Clone pytest | **159 passed＋1 skipped**（私有原型 SHA；skip≠完整性 PASS）；cover **88.97%** |
| Independent CR | **PASS WITH NOTES**（Owner 接受） |
| 固定行情 UAT／Prefix／Decimal | **PASS** |
| V04／VP-004b／VP-004 | **PASS** |
| OR-T05-N1 | **RESOLVED**；N2～N8 **RESOLVED** |
| CR-T05-N1～N4 | OPEN／非阻擋（Owner 接受） |

### T05 TDD 紀錄（真實）

| 步驟 | 說明 | Evidence | 狀態 |
|---|---|---|---|
| RED | stub `detect_zigzag` 回 `NOT_IMPLEMENTED`；`tests/test_zigzag.py` **24 failed**／2 passed（行為未滿足） | 本輪首次 pytest RED | FAIL（預期） |
| GREEN | NEUTRAL／UP／DOWN 狀態機；Decimal 比較；分離索引；S1；中立歧義；ID／版本 | 程式 diff | PASS |
| REFACTOR | ruff format；修正 `_step_up`／`_step_down` 回傳值；測試 helper | 程式 diff | PASS |
| REGRESSION（初版） | 153 passed；cover 89.18% | 下方初版品質鏈（保留） | PASS |
| OR Remediation | N2 SPEC 用語；N3 版本別名＋localcontext；N5 死碼／DOWN hold；N4 交接 | 下方修復後品質鏈 | PASS |
| Closeout | N6/N8 文件同步；N7 UP hold；Decimal 精確 token＋運算元精度；不相等 threshold 不撞名 | 下方 Closeout 品質鏈 | PASS |

### T05 REGRESSION 命令結果（2026-11-30；初版實作，保留）

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv sync --locked --dev` | 0 | Resolved／Checked OK | PASS |
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | 82 files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 19 source files | PASS |
| `uv run --locked pytest -q` | 0 | **153 passed**；branch cover **89.18%** | PASS |

### T05 Owner Review Remediation REGRESSION（2026-11-30；追加）

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv sync --locked --dev` | 0 | Resolved／Checked OK | PASS |
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | 83 files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 19 source files | PASS |
| `uv run --locked pytest -q` | 0 | **157 passed**；branch cover **89.36%** | PASS |

### T05 Closeout REGRESSION（2026-11-30；追加）

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv sync --locked --dev` | 0 | Resolved／Checked OK | PASS |
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | 83 files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 19 source files | PASS |
| `uv run --locked pytest -q` | 0 | **160 passed**；branch cover **88.97%** | PASS |

### T05 Final Closeout（2026-11-30；追加）

| 項目 | 值 |
|---|---|
| Independent CR | PASS WITH NOTES @ `c767b4a…`；Owner 接受 |
| Fixed UAT | PASS；私人 `20261130_t05_independent_cr_uat`；Source SHA 與 T03／T04 一致 |
| V04／VP-004b／VP-004 | PASS |
| Merge／master CI | `6ef5c64…`／Run `46369854854` SUCCESS |
| 任務 | **CLOSED** |
| skip 說明 | Clean Clone 1 skipped＝私有原型 SHA 檢查；**≠** 完整性 PASS |

---

## T04 現況摘要（2026-11-30；Closeout 同步）

| 項目 | 值 |
|---|---|
| Branch／Base | `feature/t04-local-extrema`／master `971d659…` |
| 任務狀態 | **CLOSED** |
| Implementation SHA | `de6da4e921f45ef8702d01eabb578761e2df3515` |
| Reviewed／Candidate／CI Head | `b0e6e04e6b21c1096712e732bcabcad3629e9b6d` |
| Merge SHA | `b9ff152b51e341b4d65dbdac66d33c770daf97d7`（2026-11-30T02:34:48Z） |
| PR | #3 MERGED |
| master CI | Run `46341750088` SUCCESS（`headSha`＝Merge SHA） |
| D02 | D02-T04-1～8 **已核准**；ZigZag 子集仍未核准 |
| 最新本機／Clean Clone pytest | 127 passed（開發）；Clean Clone **126 passed＋1 skipped**；cover **88.37%** |
| Independent CR | **PASS WITH NOTES**（Owner 接受） |
| 固定行情 UAT | **PASS**（2330.TW 1y） |
| V03／VP-004a | **PASS** |
| VP-004／VP-004b | **PENDING**（ZigZag／V04） |
| OR-T04-N1 | **RESOLVED**；N2～N4 **RESOLVED** |

### T04 TDD 紀錄（真實）

| 步驟 | 說明 | Evidence | 狀態 |
|---|---|---|---|
| RED | stub `detect_local_extrema` 回 `NOT_IMPLEMENTED`；`tests/test_local_extrema.py` **24 failed**（業務行為未滿足） | 本輪 pytest 首次 RED 輸出 | FAIL（預期） |
| GREEN | 純 Python 左右窗比較；PROVISIONAL／CONFIRMED；確定性 ID／排序；D08 防護 | 程式 diff | PASS |
| REFACTOR | import 排序、format；移除不可達 window-None DomainError 改 assert | 程式 diff | PASS |
| REGRESSION | `uv sync --locked --dev`；ruff check；ruff format --check；mypy；pytest 皆 exit 0 | 本輪最終品質鏈 | PASS |

### T04 REGRESSION 命令結果（2026-11-30）

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv sync --locked --dev` | 0 | Resolved／Checked OK | PASS |
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | 78 files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 18 source files | PASS |
| `uv run --locked pytest -q` | 0 | 124 passed；branch cover 88.34% | PASS |

### T04 Owner Review Remediation（OR-T04-N3，2026-11-30）

| 步驟 | 說明 | 狀態 |
|---|---|---|
| 核對 | 確認可傳入異版 `algorithm_version` 仍執行 v1 並寫入 ID（OR-T04-N3） | 問題成立 |
| RED | `test_or_t04_n3_mismatched_algorithm_version_rejected` 修復前未 raise | FAIL（預期） |
| GREEN | `detect_local_extrema` 強制 `config.algorithm_version == ALGORITHM_VERSION` | PASS |
| OR-T04-N2 | `local_extrema_pivot_id` 不納入套件 `__all__` | RESOLVED（不擴公開介面） |
| REGRESSION | 見下方最終品質鏈（含新增 3 測試） | PASS |

### T04 OR Remediation 最終 REGRESSION（2026-11-30）

| Command | Exit Code | Summary | Status |
|---|---:|---|---|
| `uv sync --locked --dev` | 0 | Resolved／Checked OK | PASS |
| `uv run --locked ruff check .` | 0 | All checks passed | PASS |
| `uv run --locked ruff format --check .` | 0 | 79 files already formatted | PASS |
| `uv run --locked mypy` | 0 | Success: 18 source files | PASS |
| `uv run --locked pytest -q` | 0 | **127 passed**；branch cover **88.37%** | PASS |

### T04 OR-T04-N4 文件一致性（2026-11-30；追加）

| 項 | 說明 |
|---|---|
| Finding | 現況摘要仍寫 NOT_COMMITTED／124／88.34%，與 Implementation Commit 及最新 REGRESSION 不一致 |
| 處置 | 僅更新上方「現況摘要」；下方歷史 RED／GREEN／REGRESSION 表**保留不覆寫** |
| Implementation SHA | `de6da4e921f45ef8702d01eabb578761e2df3515` |
| Candidate HEAD | 於文件 Closeout Commit／Push／PR 後登錄（避免自指循環） |

### T04 Final Closeout（2026-11-30；追加）

| 項目 | 值 |
|---|---|
| Independent CR | PASS WITH NOTES @ `b0e6e04…`；Owner 接受 |
| Fixed UAT | PASS；私人 `20261130_t04_independent_cr_uat` |
| V03／VP-004a | PASS |
| Merge／master CI | `b9ff152…`／Run `46341750088` SUCCESS |
| 任務 | **CLOSED** |
| skip 說明 | Clean Clone 1 skipped＝私有原型 SHA 檢查；**≠** 完整性 PASS（既有規範） |

---

## T03 Closeout 附記（2026-11-30；追加）

| 項目 | 值 |
|---|---|
| PR | #2 MERGED |
| Merge SHA | `971d6593983d7d262585265a17fe97b61e4b6ebb` |
| master CI | Run `46284097177` SUCCESS |
| 任務狀態 | **CLOSED** |
| F1／VP-026 | RESOLVED／PASS；Historical FAIL 保留 |

---

## T03 現況摘要（2026-11-29）

| 項目 | 值 |
|---|---|
| Branch | `feature/t03-market-provider`（基準 `e502c78...`） |
| Commit | **`NOT_COMMITTED`**（本輪未授權 Commit/Push/PR） |
| 新增依賴 | `pandas==3.1.1`、`yfinance==1.8.0`；dev 新增 `pandas-stubs==3.1.0.261029` |
| 新增模組 | `src/app/market/{provider.py,yahoo.py,normalize.py}` |
| Domain 強化 | `MarketSnapshot` 新增 VP-022 集合不變性驗證 |
| 主要測試檔 | `tests/test_market_provider.py`（新增）、`tests/test_domain_models.py`（追加 VP-022） |
| 本機全庫 pytest（最新） | **79 passed**；branch coverage **86.93%** |
| 真實行情 UAT | **未執行**（本輪禁止真實下載） |

### T03 TDD 紀錄（真實）

| 步驟 | 說明 | Evidence | 狀態 |
|---|---|---|---|
| RED | 新增 `tests/test_market_provider.py` 後，因 `app.market` 不存在而 `ModuleNotFoundError` | 本輪 pytest 首次執行輸出 | FAIL（預期） |
| GREEN | 建立 market provider/adapter/normalizer 最小實作；補齊 VP-022 Domain 驗證 | 程式 diff | PASS |
| REFACTOR | 型別邊界收斂（`pandas-stubs`、精準 import ignore）；canonical snapshot payload 整理 | 程式 diff | PASS |
| REGRESSION | `uv sync --locked --dev`、ruff、format、mypy、pytest 全部 exit 0 | 本輪最終品質鏈輸出 | PASS |

---

## T03 Owner Review Remediation（2026-11-29）

| Finding | 修復前狀態 | 修復後狀態 | Evidence |
|---|---|---|---|
| OR-T03-N1 | curl timeout 例外被歸入 `PROVIDER_UNAVAILABLE` | 第三方/built-in timeout→`TIMEOUT`；network→`NETWORK_ERROR`；`DomainError` passthrough；保留 cause | `EV-OR-T03-RED-BEFORE-N1-N3.txt`；`EV-OR-T03-PYTEST-AFTER.txt` |
| OR-T03-N2 | Volume 小數值未拒絕（例如 123.9） | 嚴格整數/缺失契約；拒絕小數、負值、Infinity、bool | 同上 |
| OR-T03-N3 | snapshot hash 測試 oracle 依賴 SUT payload helper | 新增獨立 Golden Case（手工 canonical JSON + SHA-256）；保留一致性測試並更名 | 同上 |

### TDD 分類（本輪）

| 步驟 | 說明 | 狀態 |
|---|---|---|
| 既有歷史 | `ModuleNotFoundError: app.market` | **IMPORT FAILURE**（歷史保留；非業務 RED） |
| RED（本輪業務） | 新增 N1/N2/N3 測試先行失敗（3 failing） | FAIL（預期） |
| GREEN | 完成 adapter 例外映射、Volume 契約修補、獨立 Golden Case | PASS |
| REGRESSION | 正式品質鏈：sync/ruff/format/mypy/pytest 全部 exit 0；`79 passed`、branch coverage `86.93%` | PASS |

---

## T03 Provider Boundary Remediation（OR-T03-N5/N6，2026-11-29）

| 步驟 | 說明 | 狀態 |
|---|---|---|
| RED | 新增 N5/N6 邊界測試後，修復前出現 7 failing（Provider 邊界未轉換；RequestException 分類過寬） | FAIL（預期） |
| GREEN | Provider 補上 Adapter 邊界分類；Yahoo Adapter 收斂非連線 `RequestException` 分類；測試通過 | PASS |
| REGRESSION | 正式品質鏈全綠：`uv sync` / `ruff` / `format` / `mypy` / `pytest` 均 exit 0 | PASS |

---

## T03 D08／UAT-T03-F1 Session Remediation（2026-11-29）

| 項目 | 值 |
|---|---|
| Commit | **`NOT_COMMITTED`**（本輪未授權 Commit/Push） |
| 歷史 F1 | **FAIL 保留**（`20261129_t03_real_uat`）；不得覆寫 |
| 新增模組 | `src/app/market/session.py` |
| 本機 pytest | **98 passed**；branch coverage **87.78%**（以本輪最終 REGRESSION 為準） |

| 步驟 | 說明 | 狀態 |
|---|---|---|
| RED／基線 | 無 calendar 時幽靈休市棒仍進入 Snapshot（單元測試 `test_provider_without_calendar_keeps_holiday_phantom_bar`）；歷史 UAT F1 FAIL | FAIL（預期／歷史保留） |
| GREEN | 可注入 calendar + session filter；排除後重編號；固定 UAT 重播排除 `2026-10-23` | PASS |
| REGRESSION | sync／ruff／format／mypy／pytest／diff-check | 見本輪 evidence |

---

## T03 D08 Analysis-ready Contract Completion（2026-11-29）

| 項目 | 值 |
|---|---|
| Commit | **`c6b7c93073d9c6f85d3cc1ec5c45bfaca19eba76`**（後續已授權 Commit／Push） |
| 歷史 F1 | **FAIL 保留**（當時未正式解除） |
| 本機 pytest | **100 passed**；branch coverage **87.15%**（以本輪 REGRESSION 為準） |

| 步驟 | 說明 | 狀態 |
|---|---|---|
| RED | `test_analysis_ready_fetch_requires_session_calendar` 修復前未 raise | FAIL（預期；`EV-D08-RED-ANALYSIS-REQUIRES-CALENDAR.txt`） |
| GREEN | analysis 預設強制 calendar；diagnostic 標記未驗證；CoveredTradingDaysCalendar | PASS |
| REGRESSION | 全量品質工具 | 見 `20261129_t03_d08_analysis_ready/evidence` |

---

## T03 Owner Final Acceptance（2026-11-30；合併前登記）

| 項目 | 值 |
|---|---|
| Reviewed／UAT Head | `c6b7c93073d9c6f85d3cc1ec5c45bfaca19eba76` |
| 原 Independent CR | PASS WITH NOTES @ `8ec1a66…`（保留） |
| D08 Re-Review | **PASS WITH NOTES**（Owner 接受） |
| Formal UAT | **12／12 analysis-ready PASS** |
| F1／VP-026 | Findings Resolution **RESOLVED**；工程四態 **PASS**；Historical FAIL 保留 |
| Clean Clone | 99 passed＋1 skipped；cover 87.15% |
| PR CI @ c6b7c93 | Run `46280258621` success |
| 任務狀態 | READY_FOR_MERGE（**尚未**寫入 Merge／CLOSED） |
| 本輪文件 Commit | 僅結案文件（若執行）；不改業務程式／測試行為 |

---

## T02 現況摘要（2026-11-29；含 Owner Review Remediation）

| 項目 | 值 |
|---|---|
| Branch | `feature/t02-data-contracts`（起點 `5a34bd0…`） |
| Commit | **`NOT_COMMITTED`**（Owner 尚未授權 Commit） |
| 測試檔 | `tests/test_domain_models.py`（合成資料；非真實行情／UAT） |
| 全庫 pytest（Remediation 後） | **61 passed**；branch cover **87.91%** |
| ISO（無私有原型副本） | **60 passed + 1 skipped**（skip＝原型 SHA；≠完整性 PASS） |
| 第三方業務依賴 | 無新增 |
| Findings | OR-T02-N1～N4 → **RESOLVED**；CR-T02-N1／N2 → OPEN／非阻擋 |
| Independent CR | **PASS WITH NOTES**；Owner Acceptance 2026-11-29；Reviewed Head `edac0d4…` |
| VP-020a／b | **PASS**（工程四態；Verdict 本身為 CR 三態） |
| T02 獨立 UAT | **N/A**（VP-023）；完整產品 UAT／VP-011 **PENDING** |

### T02 初始實作工具回歸（歷史保留）

| 檢查 | Command | Exit Code | Status | Evidence |
|---|---|---|---|---|
| Sync | `uv sync --locked --dev` | 0 | PASS | `…/20261129_t02_data_contracts/evidence/EV-T02-UV-SYNC.txt` |
| Lint | `uv run --locked ruff check .` | 0 | PASS | `EV-T02-RUFF-CHECK.txt` |
| Format | `uv run --locked ruff format --check .` | 0 | PASS | `EV-T02-RUFF-FORMAT.txt` |
| Mypy | `uv run --locked mypy` | 0 | PASS | `EV-T02-MYPY.txt` |
| pytest＋branch cov | `uv run --locked pytest` | 0（**54 passed**；86.32%） | PASS | `EV-T02-PYTEST.txt` |

### T02 初始 TDD 筆記（真實；分類更正）

| 步驟 | 說明 | 狀態／分類 |
|---|---|---|
| 初始化失敗 | `app.domain` 不存在 → collect `ModuleNotFoundError` | **import／模組尚未建立**（保留真實輸出；**不**宣稱完整行為 RED） |
| GREEN | 新增 domain 套件；既有契約測試通過 | PASS |
| REFACTOR | StrEnum、JSON、Date 別名等 | PASS |
| REGRESSION | 當時全庫 54 passed | PASS |

### T02 Owner Review Remediation TDD（OR-T02-N1／N2／N4；真實行為 RED）

| 步驟 | 說明 | Evidence | 狀態 |
|---|---|---|---|
| RED | 缺 `bar_idx` → `KeyError`；`bool("false")` 寬鬆通過；非法 Enum → `ValueError` | `…/20261129_t02_or_remediation/evidence/EV-OR-T02-RED-BEFORE.txt` | FAIL（預期） |
| GREEN | `_require_field`／`_require_bool`／`_require_enum` 最小修復 | 程式 diff | PASS |
| REGRESSION | DEV 61 passed；ISO 60p+1s；ruff／format／mypy 0 | `EV-OR-T02-*` | PASS |

---

## T01 現況摘要（2026-11-29 最終修復後；歷史保留）

### 目前有效測試清單（`pytest --collect-only`）

**`tests/test_package_bootstrap.py`（7）**

1. `test_import_app_exposes_version_and_template_provenance`
2. `test_import_app_does_not_bind_network_or_dash_modules`
3. `test_main_module_import_does_not_start_server`
4. `test_runtime_python_is_3_11`
5. `test_prototype_reference_path_is_outside_app_package`（CI 結構；不要求私有檔）
6. `test_prototype_reference_sha256_when_private_copy_present`（私有完整性；缺檔 skip≠PASS）
7. `test_uv_reports_python_3_11`

**`tests/test_private_fixture_loader.py`（2）** — 母版契約；`load_private_text` 真呼叫

8. `test_missing_private_fixture_is_unavailable_not_pass`
9. `test_existing_private_fixture_loads`

**`tests/test_sensitive_hooks.py`（17）** — 工程控制（含 parametrize）

全庫合計：**26** collected（CR-03 後移除無效 bootstrap 內聯 raise 測試）。

### 名稱／數量對照（CR-02）

| 時期 | Bootstrap 相關敘述 | 全庫約數 | 備註 |
|---|---|---|---|
| T01 初建歷史 | 「6 tests in `test_package_bootstrap.py`」；全庫 25 | 25 | **歷史保留**；當時含 `test_prototype_reference_is_outside_app_package`（內含 `is_file`）等 6 項 |
| CR-01 修復後 | path／SHA／unavailable 拆分；bootstrap 8；全庫 27 | 27 | **歷史保留**；含無效 `test_missing_prototype_uses_private_fixture_unavailable_contract`（內聯 raise） |
| 本輪現況 | bootstrap **7**；全庫 **26** | 26 | 移除無效 unavailable 測試；契約改沿用 `test_private_fixture_loader.py` |

舊名 → 新名：

| 舊（歷史） | 現況 |
|---|---|
| `test_prototype_reference_is_outside_app_package`（含 `is_file`） | **更名為** `test_prototype_reference_path_is_outside_app_package`（僅路徑結構；不要求檔案存在）。缺陷重現證據仍保留舊名稱與舊行為描述（CR-02-N1） |
| （無） | `test_prototype_reference_sha256_when_private_copy_present`（CR-01 新增） |
| `test_missing_prototype_uses_private_fixture_unavailable_contract` | **已移除**（CR-03）；改依 `test_missing_private_fixture_is_unavailable_not_pass` |

### DEV vs ISO（預期）

| 環境 | 預期 |
|---|---|
| DEV（有原型） | 26 passed；SHA 測試執行並比對 `767574…` |
| ISO（無原型） | 25 passed + 1 skipped（SHA 私有項；skip≠來源完整性 PASS） |

---

## 工具回歸（T01 完成時）— 歷史保留

| 檢查 | Command | Exit Code | Status | Evidence |
|---|---|---|---|---|
| Sync | `uv sync --locked --dev` | 0 | PASS | `_private_backups/stock_analysis/20261129_t01_bootstrap/evidence/EV-T01-UV-SYNC.txt` |
| Lint | `uv run --locked ruff check .` | 0 | PASS | `EV-T01-RUFF-CHECK-RECHECK.txt` |
| Format | `uv run --locked ruff format --check .` | 0（首次 1 後已修） | PASS | `EV-T01-RUFF-FORMAT.txt`（FAIL 歷史）＋`EV-T01-RUFF-FORMAT-RECHECK.txt` |
| Mypy | `uv run --locked mypy` | 0 | PASS | `EV-T01-MYPY-RECHECK.txt` |
| pytest＋branch cov | `uv run --locked pytest` | 0（**25 passed**；app branch cover 92.31%） | PASS | `EV-T01-PYTEST-REGRESSION.txt` |

## T01 缺陷重現與修復（非虛構 RED）— 歷史保留

| 步驟 | 說明 | 證據 | 狀態 |
|---|---|---|---|
| Defect reproduce | `import app` → `ModuleNotFoundError: app.demo_validate` | `EV-T01-IMPORT-FAIL-before.txt` exit 1 | FAIL（歷史保留） |
| Fix | 重寫最小 `src/app`；新增 bootstrap tests | 工作樹 | — |
| Re-verify | import PASS | `EV-T01-IMPORT-PASS-after.txt` | PASS |
| Characterization／bootstrap tests | provenance、無 dash/yfinance、Python 3.11、原型在套件外 | pytest **6 tests** in `test_package_bootstrap.py`（**當時數量**） | PASS |
| Regression | 含 hooks／private fixture 共 **25 tests**（**當時數量**） | `EV-T01-PYTEST-REGRESSION.txt` | PASS |

## CR-01 Remediation（2026-11-29）— 歷史保留

| 步驟 | Environment | Command | Exit | Status | Evidence |
|---|---|---|---|---|---|
| Defect reproduce | ISO_NO_PROTOTYPE | `pytest …::test_prototype_reference_is_outside_app_package` | 1 | FAIL（歷史保留） | `EV-CR01-BEFORE-ISO-PYTEST.txt` |
| Fix | DEV | 拆分 CI 路徑／私有 SHA／unavailable | — | — | `tests/test_package_bootstrap.py` |
| DEV regression | DEV | 全套工具 | 0 | PASS | `EV-CR01-DEV-*-RECHECK.txt`（**27 passed**；當時） |
| ISO regression | ISO | 全套工具 | 0 | PASS | `EV-CR01-ISO*-RECHECK.txt`；7 passed + 1 skipped（當時 bootstrap） |

## CR-02／CR-03 最終修復回歸（2026-11-29 追加）

| Env | Sync | Ruff | Format | Mypy | Pytest | Evidence |
|---|---|---|---|---|---|---|
| DEV | 0 | 0 | 0 | 0 | 0（**26 passed**；cover 92.31%） | `…/20261129_t01_final_remediation/evidence/EV-FINAL-DEV-*` |
| ISO_NO_PROTOTYPE | 0 | 0 | 0 | 0 | 0（**25 passed, 1 skipped**） | `EV-FINAL-ISO-*` |

Worktree 識別：見私人證據 `…/20261129_t01_final_remediation/evidence/WORKTREE_MANIFEST.md`（避免將 content SHA 寫回 tracked 文件造成循環雜湊）。

## 遠端 GitHub Actions（Initial Commit；2026-11-29）

| 項目 | 值 |
|---|---|
| Workflow | Python CI（`.github/workflows/pytest.yml`） |
| Run ID | `46246159328` |
| URL | https://github.com/poyu88/stock_analysis/actions/runs/46246159328 |
| Event／Branch | `push`／`master` |
| Head SHA | `7653bb103dfc6fbd2bce00c263783c5743fc281e` |
| Native status／conclusion | completed／**success** |
| Jobs | `ruff`（lint＋format）／`mypy`／`pytest`（含 branch coverage）皆 **success** |
| Engineering VP-001b | **PASS**（僅此 SHA；非母版／本機結果替代） |
| Note | 本段為遠端證據登錄；結案文件更新若產生本機 diff，**尚未**授權 Commit／Push |

## 尚未執行（維持 PENDING）

產品功能 TDD（行情／極值／ZigZag／編輯／PnL／Dash）尚未開始；不得填寫虛構測試數字。
