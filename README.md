# 15天CVC自然拼读训练营 · 配套音频站

面向 4–7 岁儿童及家长的独立轻量静态音频站，配合纸质版《15天CVC自然拼读训练营打卡册》（Short a / e / i / o / u，共 15 天）使用，与其他级别音频站完全独立。

## 音频命名规则（放入 `audio/` 目录）
- 推荐规范命名：`day01-1.m4a` ~ `day15-2.m4a`（同时兼容原始 `a1`~`o2` 及词族名如 `at_an1`，支持 `.mp3 / .m4a / .aac / .ogg / .wav`）
- 数字后缀：
  - `1` = 单词和拼读（若同天额外放入 `3`，界面自动显示为“单词和读音”）
  - `2` = 开口说句子
  - `3` = 单词小火车（可选，放入并重跑清单脚本后自动显示第 3 张卡片）

## 更新音频步骤
1. 将新音频放入 `audio/` 目录；
2. 运行清单生成脚本（无需修改任何网页代码）：
   ```bash
   python scripts/generate-manifest.py
   ```
3. 重新推送至 GitHub Pages 即可生效。

## URL 参数直达（一课一码）
- 默认首页 Day 01：`index.html`
- 直达某一天：`index.html?day=1` 至 `index.html?day=15`

## 本地预览
```bash
python -m http.server 8082
```
浏览器打开 `http://localhost:8082`。
