# Design DNA & Craft Standards

> 本参考蒸馏并本地化自开源设计系统与工艺项目（`VoltAgent/awesome-design-md`、`emilkowalski/skills`、`unslop`、`nextlevelbuilder/ui-ux-pro-max-skill`、`pbakaus/impeccable`），全部以**纯原生 CSS 变量与零依赖 HTML/JS** 落地，不引入外部慢速 CDN 或框架构建步骤。

---

## 一、六套精选设计基因（选定一套再写页面，一页只认一套基因）

在生成页面前，先根据题材从下表选出唯一一套主基因，在 `:root` 中定义对应令牌变量（`--dna-bg`、`--dna-surface`、`--dna-ink`、`--dna-accent`、`--dna-border`、`--dna-shadow`、`--dna-radius`）：

| DNA ID | 风格原型 | 核心配色令牌 | 边框与投影工艺 | 最适合的 ChatWeb 场景 |
| :--- | :--- | :--- | :--- | :--- |
| **`linear`** | 暗夜精密仪器 | 背景 `#0b0c10` / 表面 `#13151b` / 强调 `#5e6ad2` / 文字 `#f4f6f8` | `1px solid #242834` + 顶部 `inset 0 1px 0 rgba(255,255,255,0.08)` | 传感器示波台、AI 工具实验舱、科技发布页 |
| **`apple`** | 瓷白双材质台 | 画布 `#ffffff` / 表面 `#f5f5f7` / 行动蓝 `#0066cc` / 文字 `#1d1d1f` | 靠冷暖灰面对比分区，强投影只留给唯一主操作体 | 硬件控制台、声音/分贝仪、极简测量仪表盘 |
| **`raycast`** | 极速命令面板 | 背景 `#090a0d` / 表面 `#121417` / 纯白 CTA `#ffffff` (字 `#090a0d`) | `10px` 紧致圆角 + `1px solid #26292e` + `<150ms` 快速切换 | 快捷键工具、串口指令发送台、高频调试器 |
| **`stripe`** | 清晰数据网格 | 画布 `#f6f9fc` / 表面 `#ffffff` / 墨蓝字 `#0d253d` / 靛蓝 `#533afd` | 轻冷调投影 + 标题紧凑字距 `-0.028em` + 强制 `tabular-nums` | 科学实验数据表、成绩统计、班级测算器 |
| **`airbnb`** | 友好活动卡片 | 画布 `#ffffff` / 表面 `#fafafa` / 炭黑字 `#222222` / 珊瑚红 `#ff385c` | 全站控制单一浮雕层，`1px solid #dddddd` 分隔 | 校园活动打卡、课堂分组抽签、轻松小游戏 |
| **`oura`** | 暖米棉纸手账 | 棉纸 `#f7f1e8` / 卡片 `#ffffff` / 暖灰 `#e1dcd3` / 蓝 `#2a72de` | 衬线标题配无衬线正文，克制暖棕微投影 | 探究观察册、项目路演页、荣誉/展示卡 |

---

## 二、Emil 工艺与去 AI 味十条红线

1. **禁止退化成“万能 +1 计数器壳”**：用户要求“教室分贝仪”、“计时抽签器”或“舵机角度面板”时，页面必须真实实现对应控件、档位、指示灯和重置逻辑，**绝不能只套一个通用 `+1` 按钮交差**。
2. **先立物理世界，再定外壳**：用低饱和中性表面（`--dna-bg` / `--dna-surface`）做克制背景，把高饱和强调色（`--dna-accent`）集中留给 1~2 个核心主角控件（*Quiet Chrome, One Bright Hero*）。
3. **拒绝典型 AI 模板味**：禁止默认把全屏做成紫青霓虹模糊发光渐变（`purple-cyan blur`）、禁止卡片套卡片套药丸徽章、禁止在按钮上堆砌 Emoji 或无意义的 `animate-pulse` 呼吸灯。
4. **只动画 `transform` 和 `opacity`**：严禁写 `transition: all ...`，避免触发布局重排。
5. **禁止 `scale(0)` 凭空缩放**：入场与弹窗统一用 `scale(0.95); opacity: 0` → `scale(1); opacity: 1`。
6. **统一用 `ease-out`（`cubic-bezier(0.23, 1, 0.32, 1)`，120ms~240ms）**：杜绝 `ease-in` 带来的起手迟滞感；移动端抽屉使用 `cubic-bezier(0.32, 0.72, 0, 1)`。
7. **每个可交互按钮必带按压反馈**：`:active { transform: scale(0.97); }`，并且触控热区不少于 `44×44 px`。
8. **悬停态必须隔离触屏设备**：将 `:hover` 样式包进 `@media (hover: hover) and (pointer: fine)`，防止手机点按后悬停色黏住不退。
9. **动态数字强制等宽防抖**：任何计时器、计数器、分贝读数、传感器数值必须开启 `font-variant-numeric: tabular-nums`。
10. **中文排版与无障碍硬标准**：根节点设为 `lang="zh-CN"` 或 `lang="zh-Hans"`，中文正文字重 `400`、标题 `600~700`（不用 `800/900` 粗黑和中文斜体），正文行宽控制在 `65ch` 内，并完整支持 `@media (prefers-reduced-motion: reduce)`。
