# 觸發測試

每一題用使用者平常的說法問，檢查 AI 有沒有自己呼叫對的 skill（想清楚、說清楚、做清楚）。

在外掛根目錄跑：

```
claude plugin eval . --tag trigger --ablation none --allow-tools WebSearch WebFetch --max-cost-usd 3
```

- 每題跑 2 次、最多 2 輪，只看有沒有呼叫 skill，不評答案好壞。
- 每次執行都是真的呼叫模型，會花用量；`--max-cost-usd` 是估算上限。
- 測試環境只裝這個外掛，測的是說明文字寫得好不好；你平常裝很多外掛時，說明可能被擠掉，那部分靠 `hooks/remind.sh` 的關鍵字提醒補。
