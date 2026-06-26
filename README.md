# 🌸 迅迅新华字典

儿童电子版新华字典 —— 液态玻璃 UI，丝滑动效，每个汉字都配有历史典故和童话故事。

## 🚀 使用方式

### 在线访问 (GitHub Pages)

部署到 GitHub Pages 后可直接访问，支持 **200 个精选汉字** 的完整查询（含典故 + 童话）。

### 本地运行（支持查询任意汉字）

```bash
git clone <repo-url>
cd xinhua-dictionary
python3 server.py
# 浏览器打开 http://localhost:8899
```

运行 `server.py` 后，可以查询**任意汉字**——服务器会实时从 zdic.net 拉取拼音、部首、笔画、释义。

## 📁 文件说明

| 文件 | 作用 |
|------|------|
| `index.html` | 主页面，液态玻璃 UI |
| `dict-data.json` | 200 个精选汉字数据（含典故/童话） |
| `server.py` | 本地代理服务器，在线查字（可选） |

## 🎯 功能

- 🔍 汉字搜索（支持汉字、拼音、部首）
- 📜 每个字配有历史典故
- 🧚 每个字配有童话/寓言故事
- 🕐 搜索历史记录（localStorage 持久化）
- 🌐 在线查字（需运行 server.py）
- 📱 手机端完美适配
- ✨ 液态玻璃 UI + 丝滑动画

## 🛠️ 部署到 GitHub Pages

1. Fork 本仓库
2. Settings → Pages → Source: `main` branch, root folder
3. Save → 等待几分钟即可访问
