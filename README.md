# Memory Governance 長期記憶治理

給 AI agent 的長期記憶治理 skill。純 Markdown，不用 daemon、不用向量庫，人看得懂、改得動。

## 四個原則

1. **注入的記憶只留一句話**，細節按需才讀。注入層是索引，不是檔案櫃。
2. **防錯句常駐**。不讀就會做錯的事（核准關口、帳號來源、保密規定）永遠注入、永遠在眼前。
3. **每週 GC 只提案**。審大小、到期、結案，產出提案清單；刪除等使用者點頭，永遠不自動刪。
4. **純 Markdown**。沒有常駐程式、沒有向量資料庫、沒有專有格式。任何編輯器都能改，git 就能版控。

## 三層結構

| 層 | 放什麼 | 何時讀 |
|---|---|---|
| 常駐層（防錯句） | 不讀就會做錯的規則，一句一件事 | 永遠注入 |
| 注入層（一句話索引） | 每條記憶一句話：主體、結論、狀態、日期、細節檔路徑 | 每輪注入 |
| 細節層（完整紀錄） | 一個主題一個檔，過程、數字、原文都在這 | 需要時才讀 |

判斷放哪層只問一句：**這件事今天沒讀到，會不會直接做錯？**
會 → 常駐層。不會但值得知道 → 注入層。其餘 → 細節層。

## 安裝

### Muse

```bash
git clone https://github.com/<your-account>/memory-governance-skill.git
cp -r memory-governance-skill ~/workspace/custom-skills/memory_governance
```

或跑 `./install.sh`（預設裝到 `~/workspace/custom-skills/memory_governance`，可用參數改路徑）。

### 其他 agent

把 `SKILL.md` 的內容放進你的 agent 的技能或系統提示載入路徑即可。格式範本在 `templates/`，GC 審查腳本在 `scripts/`，兩者都不依賴特定平台。

## 每週 GC

```bash
python3 scripts/gc_audit.py ~/MEMORY.md --budget-kb 12 --budget-lines 200
```

唯讀審查，輸出提案清單：注入層大小與最長條目、疑似過期日期、結案關鍵字、重複主題。它**永遠不改檔案**。刪除、壓縮、搬移都等使用者核准後由 agent 執行。

建議用排程每週跑一次（cron、launchd、或 agent 自己的排程都可以），結果整理成提案給使用者點頭。

## 檔案

- `SKILL.md` — skill 本體，agent 照這個做
- `skill.yaml` — Muse skill 描述檔
- `templates/MEMORY.example.md` — 注入層範本（一句話格式）
- `templates/GUARDRAILS.example.md` — 常駐防錯句範本
- `templates/detail.example.md` — 細節層範本
- `scripts/gc_audit.py` — 唯讀 GC 審查，純 Python 標準函式庫
- `examples/before-after.md` — 臃腫注入層壓縮前後對照
- `install.sh` — 安裝腳本

## 授權

MIT
