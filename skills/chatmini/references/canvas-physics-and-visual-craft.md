# 微信小程序 Canvas 2D 物理交互与高质感视觉避坑指南

这份指南沉淀自真实踩坑与社区验证经验，凡在 `ChatMini` 中开发带物理引擎、重力感应或自定义图形的微信小程序，开工前必须逐条核对。

## 1. Canvas 2D 画布与 DPR 适配（防模糊、防安卓闪退）

1. **显式对齐逻辑尺寸与物理像素**：
   - 使用 `wx.createSelectorQuery().select('#canvasId').fields({ node: true, size: true })` 获取节点。
   - 使用 `wx.getWindowInfo().pixelRatio`（低版本兜底 `wx.getSystemInfoSync().pixelRatio`），按 `canvas.width = res.width * dpr`、`canvas.height = res.height * dpr` 设置物理像素，并紧接调用 `ctx.scale(dpr, dpr)`，后续绘制全部按逻辑像素坐标编写。
2. **禁止画布物理尺寸失控**：
   - 部分 Android 机型上 Canvas 宽高过大（如超过 1365×1365）会直接触发客户端闪退或白屏；高分屏（`dpr = 3`）下注意封顶 `const dpr = Math.min(rawDpr, 2.5)`。
3. **贴图资源必须初始化预加载并缓存**：
   - 严禁在 `requestAnimationFrame` 循环内重复创建 `canvas.createImage()`；必须在初始化阶段加载完 PNG 贴图并在 `onload` 标记就绪后直接 `ctx.drawImage(img, ...)`。

## 2. `matter-js` 无头物理引擎防穿模与防漏底五铁律

小程序没有浏览器 DOM，应将 `matter-js` 作为纯无头物理计算内核（只用 `Engine` / `Composite` / `Bodies` / `Body` / `Events`，不用 `Render`），自写 Canvas 2D 渲染。必须守住以下五条红线：

1. **斜壁旋转角与外法线必须用顶点向量推导（严禁手算正负号猜角度）**：
   - 屏幕坐标系 `+y` 向下，顺时针为正角，人脑极易写反斜壁旋转角导致容器底部出现隐形裂缝、刚体全部漏光。
   - **标准安全写法**：先确定内壁起点 $A=(x_1, y_1)$ 到终点 $B=(x_2, y_2)$，算出切向量 $t_x = x_2 - x_1,\; t_y = y_2 - y_1$、长度 $L = \sqrt{t_x^2 + t_y^2}$、旋转角 $\theta = \operatorname{atan2}(t_y, t_x)$，再用外法线方向（指向容器外侧）把 `wallThick / 2` 往外偏移，且两端延长重叠（`L + 60`）封死底角。
2. **厚壁策略（`wallThick >= 80`）**：
   - 移动端切不可用几像素薄墙，刚体在重力或摇晃下极易一帧隧穿。静态边界墙厚度建议 `>= 80` 逻辑像素，置于容器外侧且与加宽底板充分重叠。
3. **固定子步进（`<= 16.667ms`）+ 高求解迭代**：
   - 每次 `Matter.Engine.update(engine, dt)` 传入的 `dt` 严禁超过 `16.667ms`（切后台回来时先 clamp 再分步跑），并将 `positionIterations: 10`、`velocityIterations: 10`。
4. **`beforeUpdate` 速度封顶**：
   - 对所有动态刚体限制单帧最大合速度（如 `maxSpeed = 14`），避免猛烈摇晃或弹窗恢复后发生刚体隧穿。
5. **先跑 300 帧 Node 数学断言再写页面**：
   - 任何带物理容器的小程序，先用本机 Node 无头跑通 300 帧静止 + 左右倾倒测试，确认 **100% 颗粒留在容器内（0 漏底）** 后才允许进入界面联调。

## 3. 加速度计与 iOS / Android 坐标系差异

- iOS 与 Android 在 `wx.onAccelerometerChange` 的三轴正负号或灵敏度上存在机型差异，应提供平滑低通滤波（避免数值抖动导致刚体抽搐）并封装平台方向校准钩子。
- 仅在 `mag = sqrt(ax^2 + ay^2 + az^2)` 出现显著突变且满足冷却窗口（`>= 1000ms`）时触发摇一摇，避免手抖误触。

## 4. 反「4399 简笔画」视觉工艺与交付前实拍门禁

1. **真美术资产优先**：禁止程序员用 4 条 Canvas 直线和纯色圆点硬拼容器或道具，应先生成高质感透明 PNG 容器与精灵贴图（与硬件本体、网页端保持同一套设计令牌与材质语言），再用物理引擎驱动真实贴图旋转位移。
2. **禁止裸出二维码盲交**：凡带物理动画或自定义视觉的小程序，交付预览码前必须先通过同源渲染截图（如 `miniprogram-automator` 模拟器截图，或共用物理与美术资源的本地页面用 Playwright 在 `390×844` 与 `1440×900` 实拍截图）并用看图工具亲眼核验：确认无漏底、无穿模、无文字溢出后才能向用户输出预览二维码。
