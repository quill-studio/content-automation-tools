# Content Automation Tools — 字幕清理

## 問題
自動產生的字幕常見三種毛病：殘留 HTML 標籤、連續重複同一句、
時間軸重疊。逐句手改很慢，且容易漏。

## 做法
`srt_cleaner.py`（零依賴）一次處理：
1. 移除 `<i>`、`<font>` 等標籤
2. 連續重複字幕合併並延長時間
3. 修正時間重疊（上一句結束時間收齊到下一句開始）
4. 重新編號，輸出清理統計

## 怎麼跑
```bash
python srt_cleaner.py sample.srt -o cleaned.srt
# 完成：{'input': 4, 'tags_removed': 2, 'merged': 1, 'overlaps_fixed': 1, 'output': 3}
```

## 技術
Python 標準函式庫（re、dataclasses、argparse）。

## 限制與下一步
目前只處理 SRT；下一步支援 VTT 與批次資料夾處理，
並串接剪輯流程做字幕燒錄前的自動檢核。
