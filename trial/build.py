#!/usr/bin/env python3
"""由 index.html 產生「客戶試用版」到 trial/(gate 閘門頁 index.html、app.html、expiry.js)。

用法:python3 trial/build.py [--src index.html]   (來源預設為本 repo 的 index.html;要固定版本就指定 git show <commit>:index.html 的輸出檔)
到期日在 trial/expiry.js;trial/gate.html 是閘門頁範本。輸出直接放在 trial/,提交即發佈(Pages 由 main 分支根目錄發佈)。
與台灣退休傳承試算的試用版成對:兩邊連結互指試用版,到期日請一併調整。
"""
import argparse, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = ROOT / "trial"
VERSION = "trial-0.1"
ap = argparse.ArgumentParser()
ap.add_argument("--src", default=str(ROOT / "index.html"))
args = ap.parse_args()
html = pathlib.Path(args.src).read_text(encoding="utf-8")

banner = f"""
<div id="trialBanner" style="background:#fef3c7;border-bottom:2px solid #f59e0b;color:#78350f;font-size:0.9375rem;line-height:1.5;padding:8px 12px;text-align:center">
  <strong>試用版</strong>,試用至 <strong id="trialEnd"></strong><span id="trialLeft"></span>,數字為示意估算,不構成投資、法律或稅務建議。
  <span class="no-print">｜ 所有計算都在您的瀏覽器內完成,不會上傳或蒐集您輸入的資料。有問題請直接回覆給提供試用連結的規劃人,請勿傳送身分證字號或美國稅號。</span>
  <span style="opacity:.7">({VERSION})</span>
</div>
<script>document.getElementById("trialEnd").textContent = TRIAL.expires; document.getElementById("trialLeft").textContent = "(" + TRIAL.daysText + ")";</script>
"""
html, n = re.subn(r"(<body[^>]*>)", lambda m: m.group(1) + banner, html, count=1)
assert n == 1, "找不到 <body>"

# 試用版使用自己的儲存鍵,避免與同網域下的正式版共用瀏覽器資料
for old, new in (("usTaxPlanner.clients.v1", "usTaxPlanner.trial.clients.v1"),
                 ("usTaxPlanner.fontLevel.v1", "usTaxPlanner.trial.fontLevel.v1")):
    assert html.count(old) == 1, f"{old} 出現次數不符"
    html = html.replace(old, new)

# noindex + 到期檢查(過期轉回閘門頁)
guard = ('<meta name="robots" content="noindex,nofollow"><script src="expiry.js"></script>'
         '<script>if (!window.TRIAL || TRIAL.expired) location.replace("./" + location.hash);</script><title>')
assert html.count("<title>") == 1
html = html.replace("<title>", guard, 1)

# 連到台灣退休傳承試算的試用版,不連正式版
assert html.count("https://joesung0719.github.io/cfp-planner/") == 2
html = html.replace("https://joesung0719.github.io/cfp-planner/", "https://joesung0719.github.io/cfp-planner/trial/")

(T / "app.html").write_text(html, encoding="utf-8")
(T / "index.html").write_text((T / "gate.html").read_text(encoding="utf-8"), encoding="utf-8")
print("OK", VERSION)
