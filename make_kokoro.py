"""
Football English for Kids — Kokoro AI 錄音產生器

用法（在自己的電腦上，需可連上 huggingface.co）：
  pip install kokoro soundfile
  python make_kokoro.py                 # 美式聲音 af_heart
  python make_kokoro.py --voice am_michael
  python make_kokoro.py --voice bf_emma # 英式聲音（會自動切換 lang_code 'b'）

會依 kokoro_lines.json 產生 kokoro/<8 碼檔名>.mp3（檔名由網頁自動計算，請勿更改），
已存在的檔案會自動略過；目前 878 句都已附上錄音，新增句子時再執行即可。
把整個 kokoro 資料夾和 index.html 放在同一層上傳到 GitHub 即可。
（Mac/Windows 若沒有 ffmpeg，請先安裝：brew install ffmpeg 或 winget install ffmpeg）
"""
import argparse, json, os, subprocess, sys
import numpy as np
import soundfile as sf
from kokoro import KPipeline

ap = argparse.ArgumentParser()
ap.add_argument("--voice", default="af_heart")
ap.add_argument("--speed", type=float, default=0.95)
ap.add_argument("--force", action="store_true", help="重新產生已存在的檔案")
args = ap.parse_args()

lang = "b" if args.voice.startswith("b") else "a"
pipe = KPipeline(lang_code=lang)
here = os.path.dirname(os.path.abspath(__file__))
lines = json.load(open(os.path.join(here, "kokoro_lines.json"), encoding="utf-8"))
out_dir = os.path.join(here, "kokoro")
os.makedirs(out_dir, exist_ok=True)

for i, (slug, text) in enumerate(lines, 1):
    mp3 = os.path.join(out_dir, slug + ".mp3")
    if os.path.exists(mp3) and not args.force:
        continue
    audio = [np.asarray(a) for _, _, a in pipe(text, voice=args.voice, speed=args.speed)]
    if not audio:
        print("跳過（沒有聲音）：", text); continue
    wav = mp3[:-4] + ".wav"
    sf.write(wav, np.concatenate(audio), 24000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "64k", mp3], check=True)
    os.remove(wav)
    print(f"[{i}/{len(lines)}] {slug}.mp3  ←  {text}")

print("完成！共", len(lines), "句，檔案在", out_dir)
