# 繁中字幕工具包（zh-tw-subtitle-kit）

本機把音訊或影片轉成**繁體中文 SRT**：先用 [faster-whisper](https://github.com/SYSTRAN/faster-whisper) 轉寫，再用 [OpenCC](https://github.com/BYVoid/OpenCC) 的 `s2twp` 轉成台灣用語。輸出預設不留標點，方便當字幕草稿。

全程在你自己的電腦執行，不呼叫付費 API。第一次執行會下載 Whisper 模型（`small` 約 460 MB，`base` 約 140 MB）。

授權：[Apache License 2.0](LICENSE)。品牌：上架說清楚文案。

> 這是草稿工具，不是交件成品。雙人對話、夾雜英文、專有名詞等情況已知容易出錯，**請不要把任何準確率百分比當成保證**。若你是委託製作字幕的客戶，我會先免費做前 20 秒樣品，你確認後再做全片，並經過人工逐句校對。

服務說明與合作方式見作品集頁：<https://smile3156-cell.github.io/zh-tw-subtitle-kit/>

---

## 安裝

需要 Python 3.10 或更新版本，以及大約 1 GB 可用記憶體（使用 `small` 模型時）。建議在虛擬環境中安裝：

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

請保留 `requirements.txt` 裡對 `av` 的版本限制（必須小於 17）。`av` 19 與 faster-whisper 1.2.1 不相容，會出現 `metadata_errors`。

---

## 用法：音訊／影片 → 繁體中文 SRT

```bash
python make_srt.py 輸入.mp4 --model small --out 輸出.srt
```

- 輸入可以是 mp4、mp3 或 wav（透過已安裝的 `av` 讀取）。
- 預設語言是中文（`--lang zh`）。若音訊是英文，改用 `--lang en`。faster-whisper 本身不做翻譯；若要中英對照或翻譯字幕，需要另外處理。
- `--model small`（預設）比 `base` 更適合當對外樣品的草稿；`base` 較省記憶體，但在測試中比較容易漏句。這個箱子沒有測試 `medium`／`large`（記憶體不足）。
- `--max-chars` 預設 16，用來控制每一句字幕的大致字數。
- 若有逐字參考稿，可用 `cer.py 參考稿.txt 輸出.srt` 比較差異（僅供自己檢查，不是對外承諾的指標）。

在一台 8 核 CPU、只使用 int8 的測試環境裡，約 2 分鐘的清楚口語音檔，`small` 模型轉寫約 10–14 秒，峰值記憶體約 1 GB。這是單次實測，不是對你機器的保證。

若要把字幕燒進影片，需另外安裝 ffmpeg 與中文字型，例如：

```bash
ffmpeg -i 輸入.mp4 -vf "subtitles=輸出.srt:force_style='FontName=Noto Sans CJK TC,FontSize=22'" 輸出.mp4
```

---

## 限制（請先讀）

這些是實際跑過之後觀察到的情況，不是完整評測：

- **雙人對話、插話、說話重疊**：工具不會分開說話者，句子也較容易黏在一起。
- **中英夾雜**：英文句可能被寫成中文、或中英混在同一句；若參考稿本來就省略英文，差異會看起來特別大。
- **專有名詞**：人名、品牌、術語常常需要人工查核。不同大小的模型會犯不同的錯，沒有哪個可以免校對。
- **背景音樂、現場雜音、電話音質**：尚未用這些條件實測，預期會明顯變差。
- **標點與用詞**：OpenCC `s2twp` 會把用詞轉向台灣習慣，但不能修正聽錯的字。
- 樣本很少，而且參考稿若只是頻道字幕、不是逐字稿，也無法用來宣稱「準確率」。

因此，對外只承諾流程，不承諾數字：先做前 20 秒免費樣品，確認方向後再做全片，並人工校對。

---

## 附帶腳本：公開網頁 → CSV

`scrape_to_csv.py` 適合小量、公開頁面的資料整理。會先讀 `robots.txt`（不允許就停止），預設每頁間隔 1 秒，並以 UTF-8 BOM 輸出，方便 Excel 開啟。

```bash
# 表格
python scrape_to_csv.py table "https://example.com/page" --css "table.wikitable" --index 0 --out out.csv

# 清單（可跟下一頁）
python scrape_to_csv.py list "https://example.com/list" --item "article.product_pod" \
  --field "書名=h3 a::attr(title)" --field "價格=.price_color::text" \
  --next "li.next a::attr(href)" --pages 3 --out out.csv
```

不處理：需登入、驗證碼、付費牆，或主要靠 JavaScript 載入內容的網站（動態抓取尚未用這個腳本驗證）。合併儲存格（rowspan／colspan）的表格欄位可能錯位，需要人工整理。使用前請自己確認該網站的服務條款，以及資料是否含個人資料。

---

## 檔案

| 檔案 | 說明 |
| --- | --- |
| `make_srt.py` | 音訊／影片 → 繁體中文 SRT |
| `cer.py` | 參考稿與 SRT 的字級差異（可選） |
| `scrape_to_csv.py` | 公開網頁 → CSV（可選） |
| `requirements.txt` | 已測試的套件版本 |
| `docs/` | 作品集靜態頁（GitHub Pages） |

本倉庫不含語音模型、音訊、影片、密鑰或環境變數檔。

---

## English

A small local toolkit that turns audio or video into a Traditional Chinese (Taiwan) SRT draft: [faster-whisper](https://github.com/SYSTRAN/faster-whisper) for transcription, then OpenCC `s2twp` for Taiwan usage. Punctuation is stripped by default. Everything runs on your machine; the Whisper weights download once on first use.

This is a draft generator, not a finished caption file. It is known to struggle with two speakers, overlapping talk, and mixed English. Proper nouns need a human check. No accuracy percentage is promised. For paid work, a first 20-second sample is free, and the full file is proofread line by line.

Install with `pip install -r requirements.txt` (keep `av` below 17). Then:

```bash
python make_srt.py input.mp4 --model small --out output.srt
```

`scrape_to_csv.py` is an optional helper for small public-page tables or lists. It checks `robots.txt`, waits between pages, and does not log in or bypass paywalls.

Licensed under Apache-2.0. Portfolio: <https://smile3156-cell.github.io/zh-tw-subtitle-kit/>
