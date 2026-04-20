#!/usr/bin/env python3
"""使用EasyOCR提取PNG图片中的文字内容"""
import os
import sys

try:
    import easyocr
    from PIL import Image
except ImportError as e:
    print(f"缺少依赖库: {e}")
    sys.exit(1)

def main():
    pdf_pages_dir = r"c:\Users\admin\WorkBuddy\20260418221148\pdf_pages"
    output_file = r"c:\Users\admin\WorkBuddy\20260418221148\pdf_ocr_content.txt"

    # 获取所有PNG文件并排序
    png_files = sorted([f for f in os.listdir(pdf_pages_dir) if f.endswith('.png')])

    print(f"找到 {len(png_files)} 个PNG文件")
    print("正在初始化EasyOCR阅读器（首次运行需要下载模型）...")

    # 初始化EasyOCR阅读器，支持中文和英文
    reader = easyocr.Reader(['ch_sim', 'en'], gpu=False, verbose=False)

    all_text = []
    all_text.append(f"Total pages: {len(png_files)}")
    all_text.append("")

    for i, png_file in enumerate(png_files, 1):
        png_path = os.path.join(pdf_pages_dir, png_file)
        print(f"正在处理第 {i} 页: {png_file}")

        try:
            # 使用EasyOCR识别文字
            result = reader.readtext(png_path, detail=0)
            text = '\n'.join(result)
        except Exception as e:
            text = f"[OCR错误: {e}]"

        all_text.append(f"--- Page {i} ---")
        if text:
            all_text.append(text)
        else:
            all_text.append("[该页无文字或OCR识别失败]")
        all_text.append("")

    # 写入输出文件
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(all_text))

    print(f"\nOCR结果已保存到: {output_file}")

if __name__ == "__main__":
    main()
