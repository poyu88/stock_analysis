# 專案補充候選（導入時追加至權威文件）
此為一次性導入建議，不是第二個長期 Backlog/Pending。通用 ENG IDs 保留；以下新案識別須先確認不衝突。

| 候選 ID | Description / Reason | Interim control | Preconditions / Future acceptance | Status |
|---|---|---|---|---|
| SA-ENG-001 | 持久化、多使用者，無已確認需求 | session＋CSV | Owner 核准、資料安全與重載測試 | DEFERRED |
| SA-ENG-002 | FIFO、券商整合、正式 DB，成本口徑未決 | 單一原型毛額模式草案 | 核准成本契約、獨立對帳、隔離驗收 | DEFERRED |
| SA-ENG-003 | 自動下單／即時串流未要求 | 日線分析不下單 | 明確業務需求、權限與可靠測試 | DEFERRED |

Known Limitations 候選：yfinance 非券商權威即時行情；OHLC 不知日內先後；末端轉折暫定；跨 session 保存未確認；交易／成本法／費稅／公司行動缺資料，正式 PnL 未驗收；僅 Python 3.11 為預定基準，實際業務依賴待驗證。母版 hooks L3、manifest 外部相容等限制不得消除。
