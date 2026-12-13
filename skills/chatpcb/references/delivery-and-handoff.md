# 交付清单、四步安全下单门禁与跨模块交接契约

## 1. 送厂前必须全过一遍的独立校验

执行完 EDA 原生检查并导出制造包后，必须跑通 `chatmaker-pcb` 的三把独立工具：

1. `audit-gerber`：脱离嘉立创 EDA 独立解析 Gerber 与钻孔文件，核对板框闭合、实际长宽（是否 `<= 100×100 mm`）、必备层齐全、所有钻孔在板框内且留足边间距。
2. `audit-bom-cpl`：交叉校验 BOM 与贴片坐标文件位号 100% 匹配、坐标在板内、统计 Basic vs. Extended 扩展库换料费估算与手焊风险提示。
3. `render-pinout-card`：产出零门槛中文离线 HTML「接口指示与审板卡」，把技术文件翻译成老师/学生/创始人 10 秒能看懂的审板视图。

## 2. 四步安全下单前置门禁（绝不自动扣款）

通过 `chatmaker-pcb --request-json '{"action":"order-preflight", ...}'` 逐项检查：

1. **第 1 关（软件安装）**：检测嘉立创 EDA 专业版 `>= v4.1.70` 是否已就绪；未装则停下显式询问是否前往官网安装。
2. **第 2 关（账号登录）**：通过 `eda.sys_Environment.getUserInfo()` 检查 `username` / `customerCode` 非空，且运行模式不是纯离线 `OFFLINE`。
3. **第 3 关（费用风险与余额声明）**：汇报免费券尺寸资格与扩展库估算换料费，**同时如实声明：嘉立创客户端 API 不开放账户余额和免费券剩余张数查询，打开下单页后请用户亲自核对**。
4. **第 4 关（用户拍板后打开下单页）**：获得 `order_confirmed=true` 后，才可调用 `eda.pcb_ManufactureData.getPcbOrderUrl()` 或 `getSmtComponentsOrderUrl()` 返回已自动填好 Gerber/BOM/CPL 的下单页链接；最终选券、核价、点击支付永远由用户亲自完成。

## 3. 与 ChatDuino / ChatCAD 的标准交接格式

- **给 `ChatDuino`（固件模块）**：传递 `duino_handoff` JSON（主控型号、精确引脚映射表、各电源轨电流预算、I2C 设备地址与注意事项），确保固件引脚与板子 100% 对齐。
- **给 `ChatCAD`（外壳/结构模块）**：传递 `cad_handoff` JSON（精确板框长宽高、板厚、4 个安装孔中心坐标与孔径、板边接插件朝向与高度）以及整板 3D `.step` 模型路径，方便直接生成带精准开孔与螺丝柱的外壳。
