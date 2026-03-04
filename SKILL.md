---
name: netease-qq-music
description: 网易云音乐和 QQ 音乐播放控制。使用当用户想要播放网易云音乐或 QQ 音乐的歌曲、歌单、歌手等。
---

# 网易云音乐/QQ 音乐 Skill

这个 skill 帮助你播放网易云音乐和 QQ 音乐的内容。

## 功能

- ✅ 网易云音乐搜索 + 播放
- ✅ QQ音乐搜索 + 播放
- ✅ 自动双源 fallback（网易云失败自动试QQ音乐）
- ✅ 用 mpv 播放

## 使用方法

```bash
# 搜索并播放歌曲
python3 ~/.openclaw/workspace/skills/netease-qq-music/scripts/netease-music.py "歌曲名"

# 示例
python3 ~/.openclaw/workspace/skills/netease-qq-music/scripts/netease-music.py 海阔天空
python3 ~/.openclaw/workspace/skills/netease-qq-music/scripts/netease-music.py 成都
```

脚本会：
1. 同时搜索网易云和QQ音乐
2. 优先尝试网易云播放
3. 如果网易云无链接，自动fallback到QQ音乐
4. 按 `q` 停止播放

## 依赖

- Python 3
- requests 库 (`pip install requests`)
- mpv 播放器

## 注意事项

- 确保系统有音频输出设备
- 需要网络连接
- **热门歌曲/VIP歌曲**可能因版权问题无法播放
- 独立音乐、网络歌曲通常可以正常播放

## 支持的音乐源

| 音源 | 搜索 | 播放 | 备注 |
|------|------|------|------|
| 网易云音乐 | ✅ | ✅ | 优先尝试 |
| QQ音乐 | ✅ | ✅ | 备选源 |
