---
name: generate-srt
category: media
description: 將視頻/音頻文件自動轉錄為雙語 (來源語言 $\rightarrow$ 繁體中文) SRT 字幕文件。支持本地 Whisper 部署、多語言自動識別與多用戶併發處理。
---

# Generate SRT (Automatic Speech Recognition & Translation)

將視頻/音頻文件的語音內容轉錄為文本，並翻譯為繁體中文，最終生成標準 SRT 字幕文件。本技能已針對 RTX 5090 等高性能 GPU 環境優化。

## 核心流程 (Pipeline)

1. **生成唯一識別路徑 (Identifier Generation)**
   - 在啟動任務前，必須獲取 `USER_ID` 並生成唯一的 `TASK_ID` (例如時間戳 `date +%s`)。
   - 所有臨時文件路徑格式：`/tmp/whisper_{USER_ID}_{TASK_ID}.xxx`

2. **音頻提取 (Audio Extraction)**
   - 使用 `ffmpeg` 將視頻轉換為 Whisper 專用的輕量化格式：
     `ffmpeg -y -i "INPUT_FILE" -vn -acodec pcm_s16le -ar 16000 -ac 1 "/tmp/whisper_{USER_ID}_{TASK_ID}.wav"`

3. **語音轉錄 (ASR)**
   - 使用 `openai-whisper` 在虛擬環境中運行。
   - 優先使用 GPU 加速 (`--device cuda`)。
   - **語言處理**：
     - 若用戶指定語言 $\rightarrow$ 使用 `--language <LANG>`。
     - 若用戶未指定 $\rightarrow$ 省略 `--language` 參數，由 Whisper 自動識別 (Auto-detect)。
   - 預設模型使用 `small` (除非用戶指定 `large-v3`)。
   - 執行指令：
     `~/.hermes/whisper-venv/bin/whisper "/tmp/whisper_{USER_ID}_{TASK_ID}.wav" --model <MODEL> --device cuda [--language <LANG>] --output_format srt --output_dir /tmp/`
   - 注意：輸出文件將命名為 `/tmp/whisper_{USER_ID}_{TASK_ID}.srt`。

4. **翻譯與格式化 (Translation & Formatting)**
   - 讀取 `/tmp/whisper_{USER_ID}_{TASK_ID}.srt`。
   - 將來源語言 (如日文、英文等) 翻譯為自然、口語化的台灣繁體中文 (意譯)。
   - **[CRITICAL] 幻聽清理 (Hallucination Cleaning)**：
   - **[CRITICAL] 幻聽清理 (Hallucination Cleaning)**：
     - Whisper 在處理靜音或背景雜音時，常會插入無意義的單字（如 "frank", "ishes", "thank you for watching"）或重複短句。
     - **特別注意**：在視頻末尾經常出現重複的問候語（如 "お疲れ様でした" / "Thank you for watching"），這類片段必須剔除。
     - **必須**在翻譯階段主動識別並剔除這些與上下文無關的幻聽片段，不要將將其翻譯進最終字幕。
     - **必須**在翻譯階段主動識別並剔除這些與上下文無關的幻聽片段，不要將將其翻譯進最終字幕。

4. **輸出交付與延時清理 [MANDATORY]**
   - 將最終成品寫入用戶指定的路徑 (預設為下載目錄)。
   - **數據安全性**：明確告知用戶僅刪除 /tmp/ 下的臨時工作文件，絕不刪除/修改原始輸入視頻文件。
   - **延時清理邏輯**：背景執行 `sleep 30 && rm /tmp/whisper_{USER_ID}_{TASK_ID}.wav /tmp/whisper_{USER_ID}_{TASK_ID}.srt`。

## 權衡與配置 (Trade-offs)

- **Model Choice (Empirical Trade-offs)**:
  - `small`: **Recommended Default**. Best balance of speed and natural alignment.
  - `medium`: High precision. Better sentence completeness, suitable for formal dialogue.
  - `large-v3`: Maximum precision. Use for critical tasks where accuracy overrides speed.
  - `large-v3-turbo`: **Caution**. Prone to looping hallucinations (e.g., repeating "Thank you for watching" or "Thank you for listening") in certain content types.

- **Hardware**:
  - Prioritize GPU (RTX 5090). Use `--device cuda`. If no GPU, fall back to CPU.

## 驗證步驟 (Verification)
- 確認來源語言識別正確。
- 確認翻譯符合台灣繁體中文口語習慣。
- 確認交付後 30 秒臨時文件被正確清理。
