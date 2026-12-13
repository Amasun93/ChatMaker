# 原生零依赖物理微交互原语库（Craft Micro-Primitives）

> 为单文件离线 HTML 设计的 6 个轻量微交互原语。**不依赖 React、GSAP、Tailwind 或任何外部 CDN**，可直接以数十行原生 CSS + JS 嵌入教学网页、游戏与硬件控制台，兼顾触屏手感与 `prefers-reduced-motion` 无障碍降级。

---

## 1. 果冻弹簧开关（Squish Switch）
- **适用场景**：开启模拟模式、开关蜂鸣器、切换日/夜间模式。
- **手感关键**：滑块按下瞬间水平微拉伸（`scaleX(1.12) scaleY(0.92)`），切换完成以 `cubic-bezier(0.34, 1.56, 0.64, 1)` 微过冲回弹；同步更新 `role="switch"` 与 `aria-checked`。

## 2. 橡皮筋分段控制器（Rubber Segment Control）
- **适用场景**：安静/注意/警戒三档位切换、舵机三档角度（0° / 90° / 180°）、游戏难度选择。
- **手感关键**：用一个绝对定位的 `.seg-thumb` 滑块在轨道内通过 `translateX(...)` 平滑滑动，配合 `role="tablist"` / `aria-selected`，避免生硬整块跳变。

## 3. 长按蓄力安全按钮（Hold-to-Confirm Button）
- **适用场景**：重置课堂积分、清空数据、触发硬件复位或烧录前危险确认（防学生误点）。
- **手感关键**：用 `pointerdown` / `pointerup` / `pointerleave` 配合 `requestAnimationFrame` 驱动内部 `--progress` 宽度或 `scaleX` 填充，松手即归零，蓄满 1200ms 才触发回调并给短暂完成反馈。

## 4. 滑动解锁确认条（Slide-to-Commit）
- **适用场景**：课堂实验开始开关、硬件安全上电确认。
- **手感关键**：`setPointerCapture` 绑定 `pointermove`，手指拖拽期间关闭 CSS transition 实现 1:1 跟手；未拉到 82% 阈值时松手弹簧回弹到起点，拉过阈值立即锁定完成态。

## 5. 3D 弹簧双面翻卡（3D Flip Card）
- **适用场景**：知识点正反问答卡、硬件引脚定义卡片、抽签结果翻牌。
- **手感关键**：`perspective: 900px` 容器 + `transform-style: preserve-3d` + `backface-visibility: hidden`，点击或回车翻转 `rotateY(180deg)`，配 `ease-out` 曲线。

## 6. 机械翻页数字牌（Tabular Split-Flap Counter）
- **适用场景**：倒计时、得分板、实时噪声峰值记录。
- **手感关键**：数字容器强制 `font-variant-numeric: tabular-nums`，每次数值变更触发一次短促 `180ms` 上下翻折微动画（`prefers-reduced-motion` 下直接静默替换文字）。
