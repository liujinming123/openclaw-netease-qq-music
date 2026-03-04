#!/usr/bin/env python3
"""
网易云音乐 + QQ音乐 搜索播放脚本
优先网易云，失败时自动fallback到QQ音乐
使用 mpv 播放
"""

import sys
import requests
import subprocess
import json
import urllib.parse

# 网易云API
NETEASE_BASE = "https://music-api.heheda.top"
# QQ音乐API
QQ_SEARCH_URL = "https://c.y.qq.com/splcloud/fcgi-bin/smartbox_new.fcg"
QQ_VKEY_URL = "https://u.y.qq.com/cgi-bin/musicu.fcg"
QQ_SIP = "http://aqqmusic.tc.qq.com/"

def search_netease(keyword):
    """网易云搜索"""
    url = f"{NETEASE_BASE}/search"
    params = {"keywords": keyword, "limit": 5}
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data.get("code") == 200 and data.get("result", {}).get("songs"):
            songs = data["result"]["songs"]
            return [{"id": s["id"], "name": s["name"], 
                    "artists": ", ".join([a["name"] for a in s.get("ar", [])]),
                    "source": "netease"} for s in songs]
        return []
    except Exception as e:
        print(f"网易云搜索失败: {e}", file=sys.stderr)
        return []

def get_netease_url(song_id):
    """获取网易云播放链接"""
    url = f"{NETEASE_BASE}/song/url"
    params = {"id": song_id}
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data.get("code") == 200 and data.get("data"):
            return data["data"][0].get("url")
        return None
    except Exception as e:
        print(f"网易云获取链接失败: {e}", file=sys.stderr)
        return None

def search_qq(keyword):
    """QQ音乐搜索"""
    params = {"key": keyword, "format": "json"}
    try:
        resp = requests.get(QQ_SEARCH_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        songs = data.get("data", {}).get("song", {}).get("itemlist", [])
        return [{"mid": s["mid"], "name": s["name"], 
                "artists": s.get("singer", "未知"),
                "source": "qq"} for s in songs[:5]]
    except Exception as e:
        print(f"QQ音乐搜索失败: {e}", file=sys.stderr)
        return []

def get_qq_url(song_mid):
    """获取QQ音乐播放链接"""
    payload = {
        "req_0": {
            "module": "vkey.GetVkeyServer",
            "method": "CgiGetVkey",
            "param": {
                "guid": "10000",
                "songmid": [song_mid],
                "songtype": [0],
                "uin": "0",
                "loginflag": 1,
                "platform": "20"
            }
        }
    }
    try:
        resp = requests.post(QQ_VKEY_URL, json=payload, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        midurlinfo = data.get("req_0", {}).get("data", {}).get("midurlinfo", [])
        if midurlinfo:
            purl = midurlinfo[0].get("purl", "")
            if purl:
                return QQ_SIP + purl
        return None
    except Exception as e:
        print(f"QQ音乐获取链接失败: {e}", file=sys.stderr)
        return None

def play_with_mpv(url, song_info):
    """用 mpv 播放"""
    if not url:
        print("没有可用的播放链接", file=sys.stderr)
        return False
    
    try:
        print(f"\n🎵 正在播放: {song_info} (按 q 停止)")
        subprocess.run(["mpv", "--no-video", url], check=True)
        return True
    except KeyboardInterrupt:
        print("\n已停止播放")
        return True
    except Exception as e:
        print(f"播放失败: {e}", file=sys.stderr)
        return False

def main():
    if len(sys.argv) < 2:
        print("用法: python netease-music.py <搜索关键词>")
        print("示例: python netease-music.py 海阔天空")
        sys.exit(1)
    
    keyword = " ".join(sys.argv[1:])
    print(f"🔍 正在搜索: {keyword}...")
    
    # 先搜网易云
    netease_songs = search_netease(keyword)
    
    # 再搜QQ音乐
    qq_songs = search_qq(keyword)
    
    # 合并结果
    all_songs = netease_songs + qq_songs
    
    if not all_songs:
        print("❌ 没有找到相关歌曲")
        sys.exit(1)
    
    print(f"\n找到 {len(all_songs)} 首歌曲:")
    for i, song in enumerate(all_songs, 1):
        source_tag = "[网易]" if song["source"] == "netease" else "[QQ]"
        print(f"{i}. {song['name']} - {song['artists']} {source_tag}")
    
    # 先尝试网易云
    if netease_songs:
        song = netease_songs[0]
        print(f"\n📀 尝试网易云: {song['name']} - {song['artists']}...")
        url = get_netease_url(song["id"])
        if url:
            play_with_mpv(url, f"{song['name']} - {song['artists']} [网易]")
            return
        else:
            print("⚠️  网易云无链接，尝试QQ音乐...")
    
    # fallback到QQ音乐
    if qq_songs:
        song = qq_songs[0]
        print(f"\n📀 尝试QQ音乐: {song['name']} - {song['artists']}...")
        url = get_qq_url(song["mid"])
        if url:
            play_with_mpv(url, f"{song['name']} - {song['artists']} [QQ]")
            return
        else:
            print("⚠️  QQ音乐也无链接")
    
    print("❌ 所有音源都无法播放这首歌")

if __name__ == "__main__":
    main()
