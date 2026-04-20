"""
分析各平台采集 HTML 的真实结构，输出关键元素的 class 和文本
"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from bs4 import BeautifulSoup

RAW_DIR = os.path.join(os.path.dirname(__file__), 'raw_pages')

PLATFORM_KEYWORDS = {
    '华为': '华为应用市场',
    '荣耀': '荣耀游戏中心',
    'VIVO': 'VIVO游戏中心',
    '小米': '小米游戏中心',
    '4399': '4399游戏盒',
}

def analyze_platform(fname, label):
    fpath = os.path.join(RAW_DIR, fname)
    with open(fpath, encoding='utf-8', errors='replace') as f:
        content = f.read()
    soup = BeautifulSoup(content, 'lxml')
    
    print(f'\n{"="*60}')
    print(f'平台: {label}  文件: {fname}  大小: {len(content)//1024}KB')
    print(f'标题: {soup.title.string if soup.title else "N/A"}')
    print(f'{"="*60}')
    
    # 方式1: 找包含关键数字词的文本节点
    keywords = ['安装', '下载', '评分', '预约', '评论', '分', '次', '万', '亿', '人']
    print('\n[关键数据文本节点]')
    seen = set()
    for el in soup.find_all(True):
        text = el.get_text(strip=True)
        if not text or len(text) > 80:
            continue
        if any(k in text for k in keywords) and any(c.isdigit() for c in text):
            cls = ' '.join(el.get('class', []))
            key = cls[:40] + text[:20]
            if key not in seen and (cls or el.get('id')):
                seen.add(key)
                print(f'  <{el.name} class="{cls[:50]}" id="{el.get("id","")}">')
                print(f'    文本: {text[:80]}')
    
    # 方式2: 找游戏名相关
    print('\n[游戏名候选]')
    for el in soup.find_all(['h1', 'h2', 'h3']):
        cls = ' '.join(el.get('class', []))
        print(f'  <{el.name} class="{cls}"> {el.get_text(strip=True)[:60]}')
    
    # 方式3: 用纯正则从 body text 提取
    print('\n[正则提取结果]')
    body = soup.get_text(separator='\n', strip=True)
    
    patterns = {
        '评分': r'(\d+\.\d+)\s*分?',
        '安装/下载数': r'(\d+[\.\d]*\s*[万亿]?)\s*次?(安装|下载)',
        '评论数': r'(\d+[\.\d]*\s*[万亿]?)\s*[人条]?(评[分论评价]|评分)',
        '预约数': r'(\d+[\.\d]*\s*[万亿]?)\s*[人次]?(预约)',
    }
    for name, pat in patterns.items():
        matches = re.findall(pat, body[:3000])
        if matches:
            print(f'  {name}: {matches[:5]}')


files = os.listdir(RAW_DIR)
for fname in sorted(files):
    if not fname.endswith('.html'):
        continue
    for key, label in PLATFORM_KEYWORDS.items():
        if key in fname:
            analyze_platform(fname, label)
            break
