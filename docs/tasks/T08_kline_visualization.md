# T08｜K 線與高低點繪圖

- 狀態：**IMPLEMENTATION_LOCAL**（本機 Feature；≠ V02 完整產品 PASS；≠ Independent CR／UAT／Merge）
- 對應需求：FR-02/03/04
- 前置依賴：T02（CLOSED）
- 驗收矩陣：V02（圖表工廠子集本機合成覆蓋；瀏覽器行為屬 T13-A／V14）
- 契約：SPEC §8.1（D08-T08 Frozen）
- Base master：`af1e29ce9743a72cf45ebd4ae5868e814a08dfd0`
- Contract Freeze docs：`d0b55f0d3aa862007ee0b362418e44c22bce3e4e`
- 決策：圖層＝ZZ AUTO＋ZZ Effective＋LE 唯讀；樣式區分 AUTO／MANUAL／AUTO_FILL／PROVISIONAL；真實 OHLC 價；Click Customdata 最小欄位已凍結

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
- 落點：`src/app/visualization/kline.py`；依賴：`plotly>=7.2.0`

## 輸入格式
`MarketSnapshot`、ZZ Effective（`pivots`）、可選 ZZ AUTO／LE overlay、可選 `indicators`（P0 忽略）、可選 `click_context`。欄位定義以 `../spec/SPEC.md` §8.1 為準。

## 輸出格式
Plotly `Figure`；named traces：`ohlc`／`zz_auto`／`zz_effective`／`le_reference`；可點擊 trace 嵌入 Frozen customdata。

## 實作範圍
K 線、必要圖層、真實價格 hover、交易日 category 軸、紅漲綠跌、點擊識別 customdata 及 uirevision。visualization **不**呼叫偵測／`apply_edit`／Commit。

## 驗收條件
合成測試：OHLC 一致；圖層可區分；source／PROVISIONAL 樣式可辨；真實價；customdata 契約；同棒雙極保序；空態；uirevision。完整 V02／瀏覽器＝PENDING（T13-A）。

## 依賴及禁止事項
不讀網路、不在圖內計算點位；不重開 T06／T07；不提前 T13／T10–T12／P1；不新增 Dash／臨時 GUI。

## 品質及交接
- 本機 REGRESSION：ruff／format／mypy／pytest 見 `TDD_STATUS.md`
- 初始產品驗收：PENDING（不提前宣告完整 V02 PASS）
- Commit／Push／PR／Merge／Tag／ICR／UAT 各自授權
