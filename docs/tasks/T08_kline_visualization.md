# T08｜K 線與高低點繪圖

- 狀態：**CLOSED**（Owner 2026-12-04 Final Closeout；PR #11 MERGED）
- 對應需求：FR-02/03/04
- 前置依賴：T02（CLOSED）
- 驗收矩陣：V02 **圖表工廠子集 PASS**；**完整 V02／瀏覽器 PENDING＠T13-A**（UAT-14）；≠ VP-003 PASS
- 契約：SPEC §8.1（D08-T08 Frozen）
- Base master：`af1e29ce9743a72cf45ebd4ae5868e814a08dfd0`
- Contract Freeze docs：`d0b55f0d3aa862007ee0b362418e44c22bce3e4e`
- Accepted Product Candidate：`4d161397afe71acb8e749a5e8e08adf60c96fcc4`
- FA tip：`a46555ca1f0ca2e06f84159050fad3dbbf0a111a`
- Merge SHA：`fcf198ba5af57d93d744af5d8ae6862e6424ebff`
- Candidate CI：`47337819697` SUCCESS；master Merge CI：`47341211733` SUCCESS
- Independent CR：**PASS WITH NOTES**（私人 `20261204_t08_independent_cr`）
- Formal UAT：**PASS** 17／0／1（私人 `20261204_t08_formal_uat`）
- Notes：N1 **ACCEPTED**；N2／N3 **CLEARED**（本 Closeout）；N4／N5／UAT-14 **OPEN／PENDING→T13-A**

## 公開 API 最終簽章

```python
build_kline_figure(
    snapshot: MarketSnapshot,
    pivots: Sequence[Pivot] = (),
    indicators: object | None = None,
    *,
    auto_pivots: Sequence[Pivot] | None = None,
    reference_pivots: Sequence[Pivot] | None = None,
    click_context: KlineClickContext | None = None,
) -> go.Figure
```

- `pivots`＝ZZ Effective；`auto_pivots`＝ZZ AUTO；`reference_pivots`＝LE 唯讀
- `KlineClickContext(session_id: str, revision: int)`；缺省時 customdata 之 session_id／revision 為 `None`（不偽造）
- 落點：`src/app/visualization/kline.py`；依賴：`plotly>=7.2.0`（**無** Dash）

## 輸入格式
`MarketSnapshot`、ZZ Effective（`pivots`）、可選 ZZ AUTO／LE overlay、可選 `indicators`（P0 忽略）、可選 `click_context`。欄位定義以 `../spec/SPEC.md` §8.1 為準。

## 輸出格式
Plotly `Figure`；named traces：`ohlc`／`zz_auto`／`zz_effective`／`le_reference`；可點擊 trace 嵌入 Frozen customdata。

## 實作範圍
K 線、必要圖層、真實價格 hover、交易日 category 軸、紅漲綠跌、點擊識別 customdata 及 uirevision。visualization **不**呼叫偵測／`apply_edit`／Commit。

## 驗收條件
圖表工廠 Formal UAT 已 PASS；完整 V02／瀏覽器＝PENDING（T13-A）。不得以本任務 CLOSED 冒充 VP-003／完整產品 UAT／母 V05。

## 依賴及禁止事項
結案後不重開 T06／T07；不自行啟動 T09／T13-A；不改 Frozen §8.1 除非另授。

## 品質及交接
- Independent CR／UAT／FA／Merge 證據見私人 Backup；PUBLIC 不含真實行情。
- Closeout tip／CI：見本輪報告（不於同一 Commit 預填自指 SHA）。
- 移交 T13-A：ICR-T08-N4／N5、UAT-14（見 `T13A_pivot_editing_gui.md`）。
