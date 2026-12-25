import requests
import os
import sys
import time
from urllib.parse import quote
sys.stdout.reconfigure(encoding='utf-8')
def search_song(song_name, singer):
    keyword = f"{singer} {song_name}"
    url = f"https://api.qqmp3.vip/api/songs.php?keyword={quote(keyword)}&type=search"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json()
            if data.get('code') == 200:
                results = data.get('data', [])
                for item in results:
                    if singer in item.get('artist', '') and song_name in item.get('name', ''):
                        return item.get('rid')
                if results:
                    return results[0].get('rid')
    except Exception as e:
        print(f"搜索 {song_name} 出错: {e}")
    return None

def get_download_url(rid):
    url = f"https://api.qqmp3.vip/api/kw.php?rid={rid}&type=json&level=lossless&lrc=true"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json()
            if data.get('code') == 200:
                return data.get('data', {}).get('url')
    except Exception as e:
        print(f"获取下载链接出错 (RID: {rid}): {e}")
    return None

def download_file(url, filename):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        r = requests.get(url, headers=headers, stream=True, timeout=60)
        if r.status_code == 200:
            with open(filename, 'wb') as f:
                for chunk in r.iter_content(chunk_size=1024*1024):
                    if chunk:
                        f.write(chunk)
            return True
    except Exception as e:
        print(f"下载文件出错: {e}")
    return False

# 这里改成支持传入 歌名、歌手
def main(song_name, singer):
    save_dir = r"D:\projeck-music\存储文件"
    
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
        print(f"创建文件夹: {save_dir}")
        
    print(f"\n===== 正在处理: {song_name} =====")
    rid = search_song(song_name, singer)
    if not rid:
        print(f"  未能找到歌曲: {song_name}")
        return
            
    print(f"  找到歌曲 ID: {rid}，正在获取 FLAC 链接...")
    download_url = get_download_url(rid)
    
    if download_url:
        print(f"  获取到下载链接，开始下载...")
        ext = ".flac" if ".flac" in download_url.lower() else ".mp3"
        filename = os.path.join(save_dir, f"{singer} - {song_name}{ext}")
        
        if download_file(download_url, filename):
            print(f"  [成功] 歌曲已保存: {filename}")
        else:
            print(f"  [失败] 下载失败")
    else:
        print(f"  [失败] 未能获取下载链接")
        
    time.sleep(1)
    print(f"\n任务完成！文件保存在: {save_dir}")

# 接收网页输入的歌名、歌手
if __name__ == "__main__":
    song = sys.argv[1]
    singer = sys.argv[2]
    main(song, singer)