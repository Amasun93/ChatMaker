# 嘉立创 EDA 专业版 CLI（`lceda-pro`）实战避坑指南

> 本手册沉淀自真实工程与多轮无头出板验证；实际 API 参数在执行前仍须用已安装客户端的 `doc api` 现场核对。官方下载源、最低兼容版本与 3 步指引统一维护在 `runtime/chatmaker/installers/runtime_sources.json` → `desktop_tools.lceda_pro`；半离线模式（`HALF_OFFLINE`）下本地画板、DRC 与导出 Gerber 均免登录。

## 1. 常用只读与无头命令

- `lceda-pro --help` / `lceda-pro mode query`：核对版本（需 `>= 4.1.70`）与运行模式（`HALF_OFFLINE` / `ONLINE`）；
- `lceda-pro open --path <project.eprj3> --headless true`：打开无头会话，返回 `sessionId`；
- `lceda-pro invoke --session <id> --code-file <script.js>`：执行 JS 脚本（脚本末尾需显式 `return await run();`）；
- `lceda-pro session close --session <id> --destroy`：关闭自己创建的 CLI 会话（**绝不关闭 `origin:user` 的用户窗口**）。

## 2. 原理图七分区可读性规范

1. 按功能流向分区并用虚线框或文字框标注：**电源输入与稳压区 / 主控区 / 调试下载区 / 传感器扩展区 / 执行器接口区 / 按键指示灯区 / 机械定位孔与测试点区**；
2. 器件间保留完整实际连线与清晰网络标签（避免只扔一堆孤立网络标签的“标签汤”）；
3. 放完器件后调用 `eda.sch_SourcePin.getGeometry` 核对真实引脚编号与极性（例如同为 0603 绿灯与红灯，不同料号的 1/2 脚 A/K 极性可能相反）；
4. 原理图导出高清白底图优先调用 `eda.sch_ManufactureData.getPngFile('schematic.png', {width: 3000})`。

## 3. PCB 程序化手工布线与避坑五招

1. **先导出全板焊盘精确坐标**：布局完成后读取所有焊盘中心坐标，对简单/中等复杂度板卡采用「焊盘锚点 + 45° 关键拐点」程序化手工布线，远优于盲目依赖自动布线器；
2. **显式闭合折线覆铜**：避免盲用矩形简写触发 Y 轴向下展开方向陷阱，板框与铺铜统一使用显式闭合顶点数组 `[x0, y0, 'L', x1, y0, x1, y1, x0, y1, x0, y0]`；
3. **等待持久化和读模型就绪**：`open` 工程或写入 Source API 后，严格等待 `waitForPersistReady` 和 `waitForAllDocsConsistent`，禁止靠猜固定 `sleep`；
4. **冷启动独立复检闭环**：保存后必须关闭当前无头会话，**另起一个全新的 `--headless true` 会话**重新打开 `.eprj3`，再执行：
   - `sch_Drc.check(true, false, true)`（必须 0 错误）
   - `getRatlines`（必须 0 飞线）
   - `pcb_Drc.checkDetailed({includeGroups: true})`（必须 0 报错）
5. **导出必看实物渲染图**：导出 PCB 2D 阻焊视图与 3D 图，人工/视觉复核器件不碰撞、丝印不压焊盘、接插件朝向板外。
