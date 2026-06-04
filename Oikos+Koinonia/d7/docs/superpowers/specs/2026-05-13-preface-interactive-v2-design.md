# preface_interactive.html v2 — 设计规格

**日期**: 2026-05-13  
**基础文件**: `book/preface_interactive.html`  
**输出文件**: `book/preface_interactive.html`（原地升级，覆盖）

---

## 概述

在现有"Illuminated Codex"沉浸式前言页面基础上，叠加两层互动层：

1. **B2 右侧概念进度面板** — 72px 固定右侧栏，展示6个核心神学概念标签，随阅读进度逐一激活
2. **B 段落微高亮** — 当某概念激活时，包含该概念的段落加轻微暖色背景，正文内直观呈现"当前在读哪个主题"
3. **C 列表式知识图谱弹窗** — 右下角浮动 🕸 按钮，点击展开全屏 overlay，以列表形式呈现概念间关系，条目可点击跳转相关段落

移动端（<900px）自适应：面板隐藏，改为顶栏动态 chip 指示当前概念。

---

## 功能规格

### 1. B2 — 右侧概念进度面板

**布局**  
- 宽度：72px，固定（`position: fixed`），右侧，垂直居中
- 背景：`#271e10`（深墨色），与左侧 section-nav 的浅色系形成对比
- 只在 `≥900px` 显示

**内容**：6个概念节点，从上到下排列，节点间有细连线：

| 序号 | 概念标签 | 关联段落 ID |
|------|---------|------------|
| 1 | 唯独圣经 | `#section-1` |
| 2 | Oikos 家 | `#section-2`（原则一块）|
| 3 | Koinonia 相交 | `#section-2`（原则一块）|
| 4 | Oikonomia 治理 | `#section-4` |
| 5 | 神圣三角 | `#section-4`（Divine Triangle block）|
| 6 | 国度蓝图 | `#section-5` |

**激活状态**（三态）：
- **未读**：`rgba(255,255,255,0.08)` 背景，`rgba(255,255,255,0.3)` 文字
- **已读**：`rgba(212,168,32,0.15)` 背景，`#D4A820` 文字（金色）
- **当前**：`#8B3A1B` 背景，`white` 文字，`box-shadow: 0 0 10px rgba(139,58,27,0.5)`

**滚动逻辑**：`IntersectionObserver` 监测每个锚点段落，进入视口时激活对应概念节点（并将之前节点设为"已读"）。

**交互**：点击节点 → 平滑滚动至对应段落。

---

### 2. B — 段落微高亮

当概念节点激活时，对应段落（`[data-concept="xxx"]` 属性标记）添加 `.concept-active` class：

```css
.concept-active {
  background: rgba(139, 58, 27, 0.05);
  border-left: 2px solid rgba(139, 58, 27, 0.25);
  padding-left: 14px;
  margin-left: -16px;
  transition: background 0.5s ease, border-color 0.5s ease;
}
```

- 不同概念用不同淡色区分（vermilion / gold / forest 各对应一组段落）
- 切换概念时，旧段落高亮淡出（0.5s），新段落淡入

**段落标记方式**：在 HTML 中给相关 `<p>` 和 `<div>` 添加 `data-concept` 属性，如：
```html
<p class="codex-p reveal" data-concept="sola-scriptura">...</p>
<div class="principle-block reveal" data-concept="oikos koinonia">...</div>
```

---

### 3. C — 列表式知识图谱弹窗

**触发器**：右下角固定 FAB 按钮（44px 圆形，`#8B3A1B`，图标 🕸，`z-index: 600`）

**弹窗结构**：
- 全屏半透明 overlay（`rgba(10,7,3,0.88)`）
- 居中卡片（最大宽度 480px，深色 `#1a1208`，金色边框）
- 标题：`🕸 神圣三角 · 概念关系总览`
- 关闭按钮：右上角 ✕

**列表内容**（6行，每行一个核心概念）：

```
唯独圣经 (Sola Scriptura)
  → 关联：家教会原则、释经方法、规范性 vs 描述性

Oikos 家 / 盟约家庭  
  → 关联：Koinonia、Oikonomia、山上指示的样式、有机繁殖

Koinonia 生命相交
  → 关联：Oikos、国度蓝图、家教会实践

Oikonomia 神圣治理
  → 关联：Oikos、唯独圣经、释经方法

神圣三角 (Divine Triangle)
  → 包含：Oikos + Koinonia + Oikonomia

国度蓝图 (Kingdom Vision)
  → 关联：Koinonia、家教会、山上指示的样式
```

**每行交互**：点击概念行 → 关闭弹窗 + 平滑滚动至对应段落 + 触发高亮动画（段落有 1s 的 `pulse` 闪烁效果，吸引注意）

**样式**：
- 每个概念一个色块（vermilion / gold / forest / muted 等），左侧 3px 色条区分
- 关联项为小字 `color: #9A8670`，略缩进
- hover 状态：整行背景变亮，右箭头 →

---

### 4. 移动端自适应（<900px）

右侧面板完全隐藏（`display: none`）。

**替代方案**：顶栏（`.topbar` 区域）动态显示当前概念 chip：

```html
<span id="mobile-concept-chip" class="concept-chip">Oikos</span>
```

```css
.concept-chip {
  display: inline-flex; align-items: center;
  background: rgba(139,58,27,0.12);
  border: 1px solid rgba(139,58,27,0.3);
  border-radius: 20px; padding: 2px 10px;
  font-size: 11px; color: #8B3A1B; font-weight: 700;
  transition: all 0.3s ease;
}
```

随滚动更新 chip 文字（与面板逻辑复用同一 `IntersectionObserver`）。

FAB 🕸 按钮在移动端保持可见。

---

## 现有功能保留

以下现有功能**不做改动**，完整继承：

- 阅读进度条 + 百分比 + 预计时间
- Section Navigator（左侧 I-VI 罗马数字导航）
- 段落 scroll-reveal（IntersectionObserver fadeUp）
- Greek term tooltips（`.greek-term` 悬停/点击定义）
- Pull quote hover enlargement
- Principle blocks 样式
- 章节开场动画（标题 fadeUp + 笔触下划线）
- 开篇首字母 dropcap
- 页面底部导航
- 回到顶部按钮
- localStorage 阅读位置保存

---

## 技术约束

- 单文件 HTML（所有 CSS/JS inline）
- 纯原生 JS，无外部库
- 与现有 CSS 变量系统完全兼容（复用 `--vermilion`、`--gold`、`--forest` 等）
- 支持 `prefers-reduced-motion`：所有新动画在此媒体查询下禁用/简化
- `file://` 协议可正常打开

---

## 布局草图（桌面端）

```
[56px section-nav] | [  720px 正文内容区  ] | [72px 概念面板]
                                               FAB 🕸 (fixed, bottom-right)
```

- 正文 `max-width` 保持 720px，`margin: 0 auto`
- 整体 wrap 的 `margin-right` 增加 72px（桌面），与左侧 56px 对称平衡

---

## 实现顺序

1. 给正文段落添加 `data-concept` 属性标记
2. 实现 B2 右侧概念面板 HTML + CSS
3. 实现 IntersectionObserver 滚动激活逻辑
4. 实现段落微高亮 CSS + JS 切换
5. 实现 FAB 按钮 + 列表式图谱弹窗 HTML/CSS
6. 实现弹窗点击跳转 + pulse 高亮动画
7. 实现移动端 concept chip（复用 observer 逻辑）
8. 测试 reduced-motion、移动端、localStorage
