# 🏆 VibeInvest Design System — DESIGN.md

> **系统名称**：石墨暖石极客终端系统 (Vercel Stone Warm & Tactical Terminal)
> **设计标准**：W3C WCAG 2.1 对比度 4.5:1 无障碍规范 + Jobs 字重逆向补偿 + Rams 纯粹功能主义
> **最新更新**：2026-05-24

---

## 🏛️ 1. 视觉调性 & 情绪传达 (Tone & Emotion)

本系统彻底打破陈旧冷硬的 AI 模板暗色模式，选择了具有人文温度、专业静谧感的 **Cinematic Dark Stone-Warm (电影级暖石深空)** 风格：

1. **温润石墨炭墨底色**：用带有极其微弱褐色暖调的炭黑 (`#0d0c0b`) 作为全站 Void 基底，消除高纯度冷黑对视网膜的荧光压迫，提供如同顶奢哑光石墨纸张般的质感。
2. **极客战术感 (Tactical Atmosphere)**：微妙的 4.5% 不透明度胶片噪点纹理 (Noise Overlay) 结合偏暖的网格辐射线 (Grid Pattern) 烘托，营造出如同太空指挥舱般沉浸、专注且可信赖的专业工作气场。
3. **不对称破格构图**：Dashboard 放弃传统的均分双栏，采用 **50/50 非对称工业分屏**：左侧提供大面积的负空间艺术留白与恢弘的衬线大标题，右侧提供高密度、零卡片包裹的纯物理操纵面板，产生极强的视觉张力。

---

## 🎨 2. 色彩系统 (Color Tokens)

所有的色彩必须严格使用变量，禁止任何 inline 插入 hex/rgba。

```css
:root {
  /* ── Core Void & Panel (Stone Warm) ── */
  --void-black:       #0d0c0b;  /* 石墨深炭墨底色，极微弱红黄褐色底调 */
  --panel-dark:       #161413;  /* 暖石灰深色面板 */
  --panel-elevated:   #1f1d1c;  /* 抬升暖面板 */
  --panel-hover:      #262423;  /* 面板悬停态，过度平滑 */

  /* ── Borders & Glows ── */
  --border-dim:       rgba(224, 218, 202, 0.05); /* 暖麦微透明边框，对比度自然过渡 */
  --border-glow:      rgba(224, 218, 202, 0.12); /* hover激活边框 */
  --border-active:    rgba(212, 168, 83, 0.4);  /* 金色微发光边框 */

  /* ── Art Deco Gold Accent ── */
  --accent-gold:      #d4a853;  /* 战术金 */
  --accent-amber:     #f5c542;  /* 警示琥珀金 */
  --accent-gold-glow: rgba(212, 168, 83, 0.08);

  /* ── Typography Colors (WCAG 4.5:1 High Contrast Compliance) ── */
  --text-primary:     #eae6dc;  /* 暖麦温润白，对比度极佳，护眼高清晰度 */
  --text-secondary:   #bbb7ab;  /* 提亮次级文字，在暖炭底色下跨越 6.5:1 对比度 */
  --text-tertiary:    #969285;  /* 提亮三级修饰文字，对比度达到 4.8:1，稳立于 WCAG 4.5:1 对比度红线之上 */
}
```

---

## 🔤 3. 排版系统 (Typography Rules)

### 3.1 字体角色定义
- **大标题 (Display/Heading)**: `Playfair Display` (优雅衬线体，传递 Art Deco 的经典庄重感)。
- **正文/UI**: `DM Sans` (现代几何无衬线，字距适度拉开)。
- **金融数据/指标 (Mono/Data)**: `IBM Plex Mono` (等宽数字字体，`tabular-nums` 开启，确保报表数值上下完美对齐)。

### 3.2 逆向字重补偿规范 (Ink Traps & Halation)
由于亮色文本在深色背景下会产生微弱的光晕吞噬效应，导致常规字重偏虚，本系统规定：
- **报表大段正文**、**双列辩论文本**的字重必须强制设为 **`500` (Medium)**。
- 绝不允许在研报正文中使用字重 `400` 或更低，以确保笔画在大屏暗色下依然扎实、稳健。

### 3.3 68ch 视线行宽保护 (Line Width Protection)
- 正文大段落的 `max-width` 必须锁死在 **`68ch`**（约 36~40 个汉字长度），行高统一为 **`1.75`** (`leading-relaxed`)。这能防止因每行过长而产生的换行视觉迷失，带来如高端社论印刷品般的自然流动感。

---

## ✨ 4. 微交互与手感参数 (Motion & Micro-interactions)

- **物理缓动曲线**：所有的视图过渡、气泡浮现统一采用硬件加速的贝塞尔曲线：
  ```css
  transition: all 0.35s cubic-bezier(0.16, 1, 0.3, 1);
  ```
- **反馈即时性**：按钮点击、资产类别切换，必须在 **50ms** 内给出明确的视觉回馈（如 scale 缩微动与 gold-glow 亮度脉冲）。
- **后台演算指示灯**：若 `activeTaskId` 存在且正在轮询，DOCK 栏和工作台主按钮的翡翠绿点必须加载 `statusPulse 2s ease-in-out infinite` 呼吸动效，提供生动的后台生命感。

---

## 🚫 5. Do's & Don'ts (反 AI 套路指令)

- **Do's**:
  - 用暖调石墨炭墨 (`#0d0c0b`) 作为底色。
  - 用 Generous Negative Space (非对称留白) 强调排版艺术。
  - 全局保持等宽数字 `font-mono tabular-nums` 渲染财务指标。
  - 研报必须使用 `report-content` 包装以限制 max-width 68ch。
  
- **Don'ts**:
  - ❌ 禁止在代码中 inline 写入随意定义的十六进制颜色（如 `#ffffff`, `#111`），所有色彩必须引用 root 变量。
  - ❌ 禁止在正文中使用低于 `500` 字重的字体。
  - ❌ 禁止使用普通的蓝色/紫色 AI 渐变光晕作为背景，背景只允许极低饱和度的金色与翡翠绿 Corners Glow。
  - ❌ 除非用户点击“重置 (Reset)”，否则绝对不允许清空缓存的 `activeTaskId`，严禁任何因页面刷新而导致演算流失的粗暴行为。
