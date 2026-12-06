# Gemini APIを使った画像テキスト化スクリプト
#
# 事前準備
# 1. 事前に以下を実行
#  $ pip install google-genai pillow
# 2. 環境変数に GEMINI_API_KEY を設定
# https://aistudio.google.com/api-keys?project=<your-project-id>

import os
from pathlib import Path
from PIL import Image
from google import genai

# 設定値
MODEL_NAME = 'gemini-3.6-flash'
DIR_TARGET = "../docs/images"

# APIキーは、環境変数 GEMINI_API_KEY で渡す（コードに書かない）
if not os.environ.get("GEMINI_API_KEY"):
    raise SystemExit("環境変数 GEMINI_API_KEY を設定してください")

def gemini_batch_ocr(folder_path):
    client = genai.Client()
    dir_path = Path(folder_path)
    
    png_files = sorted(list(dir_path.glob("*.png")) + list(dir_path.glob("*.jpg")) + list(dir_path.glob("*.PNG")) + list(dir_path.glob("*.JPG")))
    total_files = len(png_files)
    
    if total_files == 0:
        print(f"指定されたフォルダ ({dir_path.absolute()}) に画像ファイルが見つかりませんでした。")
        return

    print(f"合計 {total_files} 件の画像を処理します...\n")

    for i, file_path in enumerate(png_files, start=1):
        txt_file = file_path.with_suffix(".txt")
        print(f"[{i}/{total_files}] 処理中: {file_path.name} ...", end="", flush=True)
        
        try:
            image = Image.open(file_path)
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[image, "画像に含まれるすべてのテキストを、レイアウトを保持して正確に書き起こしてください。"]
            )
            
            txt_file.write_text(response.text, encoding='utf-8')
            print(" 完了 [成功]")
        except Exception as e:
            print(f" 完了 [失敗: {e}]")

if __name__ == "__main__":
    gemini_batch_ocr(DIR_TARGET)
