# 中望机械版的二级命令怎样落到图上

[中文首页](../README.zh-CN.md) · [English](#english) · [六项工具的可复现调用](workflow.md)

在提示词里写“用机械命令画局部详图”，智能体可能找得到 `ZWMDETAIL`，也能画出一个圆、一行比例文字和放大的轮廓。交接给制图员时，还有一个关键问题。**在原图中选中取区边界，能否找到对应的详图标签和放大内容？**

这里把中望机械版在 CAD 平台上提供的专用命令简称为“二级命令”。本文用机械版 2025 中文安装的菜单、模块登记、连接器代码和历史出图回读记录说明各环节。**这个公开仓库提供只读审图工具。** 生成历史教学图的本机写图扩展、厂商模块和样式资源均未随包发布。

## 1. 有 MCP 以后，还缺什么

| 手里有的东西 | 已经能做什么 | 还要确认什么 |
|---|---|---|
| 提示词或绘图 Skill | 整理特征、起算面、受控对象、视图、选用命令和验收条件 | 谁提供执行接口，谁提供设计依据 |
| 暴露绘图工具的 MCP 连接器 | 智能体按工具清单及参数调用已封装操作 | 当前会话是否公开了所需操作，能否表达选取、落点、关联、样式和后续步骤 |
| 菜单、命令名或 SDK 标识 | 缩小检索范围，找到候选命令与所属模块 | 当前版本、授权、加载状态、接口约定及实际提示顺序 |
| 已加载的机械模块与适配程序 | 可经受支持的对象接口或命令交互在授权副本中工作 | 命令是否结束，是否写入预期对象，重开后引用和打印是否正确 |
| 本仓库的 MCP | 检查保留在文本 DXF 中的对象与字段，计算候选引线，比较两版 | 未导出的关联、原生编辑行为、出图质量及设计结论需另查 |

没有 Skill 时，可以直接按[调用单](workflow.md)使用本仓库。审查人要自己给出检查清单，例如槽宽、槽壁位置和功能基准。没有“左壁必须从端面直接定位”这条要求，程序只看已有尺寸，很难知道还缺一项。反过来，装上 Skill 也不会给客户端注册新的 CAD 写图工具。

### 为什么同样叫中望 MCP，功能会不同

MCP 客户端先枚举服务器公开的工具，再按工具的参数结构发起调用。中望的命令名属于另一套接口。把 `ZWMDETAIL` 当成 MCP 工具名，需要服务器明确注册同名工具。若服务器另有通用命令通道，还要确认该通道允许哪些命令、怎样传递选择集和读取交互状态。

例如，核查过的一个独立连接器 `zwcad-mcp 1.5.3` 有图框、标题栏、明细表和部分机械符号接口。它用机械对象接口访问图框数据，也可将某些符号的参数整理成字段序列，交给机械版的插入、查询或更新函数。其工具清单中能找到 `zwcad_mech_manage_fc_frame` 和 `zwcad_mech_manage_surf_sym`，当时没有看到与局部详图、剖切线、波浪线逐一对应的专用工具。其他连接器或版本可有不同覆盖范围。**这些接口属于另一个软件包。**

举例说，公差框接口可能接受箭尖、符号点、是否带引线和基准字段。要指定绕开尺寸数字的每一个折点，还得核对该接口能否传入完整点列。仅拿到“有引线”的返回值，仍然无法判断箭头是否指向正确的面。

## 2. 如何核对本机命令

下表是 2025 中文安装的查找线索。名称来自菜单的命令字段，多数还可与模块注册信息交叉核对。`ZWMFRAMEINIT` 在这份快照中有菜单和别名线索，未据此认定其处于可执行状态。请按实际安装版本复查。表中的验收项需要综合原生 CAD、DXF 与打印图。

| 任务 | 二级命令线索 | 画完后看什么 |
|---|---|---|
| 图幅和标题栏 | `ZWMFRAMEINIT`、`ZWMFRAMEINIT2`、`ZWMTITLEEDIT` | 当前图幅、样式、纸幅、比例与标题栏属性。外框线无法证明属性可以编辑 |
| 线型和断裂表达 | `ZWMINTELLIGENTLINE`、`ZWMCENTERLINE`、`ZWMWAVILNESSLINE` | 中心线的层、端点与延长量，波浪线的曲段、收口和范围 |
| 剖切、截断、局部放大 | `ZWMSECTIONLINE`、`ZWMSECTIONSYMBOL`、`ZWMDETAIL` | 三者依次对应剖切线、截断线、局部详图。复查视向、字母、边界、比例和关联 |
| 水平、垂直、直径、半径 | `ZWMHORIZONTALDIM`、`ZWMVERTICALDIM`、`ZWMDIAMETERDIM`、`ZWMRADIUSDIM` | 界线起点、所选弧或圆、真实量取值、显示比例、偏差与文字替换 |
| 倒角和引线 | `ZWMCHAMFERSYM`、`ZWMNOTE` | 受控边、注释字段、引线顶点及连接点 |
| 基准、几何公差、粗糙度 | `ZWMDATUMID`、`ZWMFCFRAME`、`ZWMSURFSYM` | 基准字母与引用次序、原始特征代码、值、修饰字段、箭尖和表面参数槽 |

**命令名、存储类型和图上外观要分别记录。** 例如，`ZWMSECTIONLINE` 可以产生 `ZWMSECTIONSYM` 与 `ZWMSECTIONSYMLABEL`。局部详图应检查 `ZWMDETAILSYM`、`ZWMDETAILSYMLABEL` 及 `INSERT` 引用。相反，机械水平尺寸最终可能存为普通 `DIMENSION`，机械波浪线可能存为带凸度的多段线。由实体类型反推具体创建命令时还需要创建日志。

本项目的 `zwm_catalog_find` 只查用户指定的 PGP 别名和头文件候选标识。菜单动作可能还带取消、加载模块和切换模式等步骤。资源表中的文字可能由多个命令共用，编号也无法给出交互顺序。菜单、模块注册、窗口状态和命令执行均超出这个检索工具的范围。

## 3. 为什么命令发出后图上仍然没有结果

有两条常见路径。对象接口一次接收结构化字段，适合已有明确参数定义的符号。命令通道把输入交给 CAD 当前文档的命令处理器。后者可能依次要求选对象、拾取点、选择选项、指定方向、放置文字，途中还可能打开配置窗口。

- **命令仍在等待。** 一次历史水平标注试验中，发送命令后 `CMDNAMES` 仍为 `ZwmHorizontalDim`，`LASTPROMPT` 还在要求指定尺寸线位置。此时继续发送下一个命令可能被当成当前问题的答案。应结合 `CMDACTIVE`、活动文档和实际提示判断状态。
- **配置窗口接管了输入。** 模态窗体可暂时阻塞命令行，按钮、列表和确认动作由窗体处理。参数缺省或选项分支也可能改变下一步。没有已验证的接口处理该分支，就暂停并让操作者确认。超时后先查是否已有新增对象，避免重复提交。
- **选择和捕捉改变了结果。** 历史剖切试验中，两个端点之后还需结束取点、指定投影方向和标签位置。一次试验已生成符号和互链标签，自动捕捉却把预期的水平剖切线带偏。应对照预期端点、标签位置和打印方向。
- **图上看得见，语义却不足。** 文字 `Ra 1.6` 可打印，原生表面符号还保存参数位置与锚点。剖切标记可见，也要另核剖视图中被切材料、剖面线与保留侧轮廓。绘制剖切标记本身无法证明三维剖切几何正确。

上述观察来自特定环境，不能当作跨版本按键脚本。运行状态与窗口须由有相应能力的 CAD 端确认，本仓库不会操作它们。

## 4. 同一件教学轴，两套独立图样

[中望机械版 2025 的 DS-002/B 对照 PDF](https://github.com/TKSBG/GB-Mechanical-Skills/blob/4be255c01fd3364866ad569c71f6708c52a949d8/examples/spindle/after.pdf) · [从 STEP 重建的图纸与复核报告](https://tksbg.github.io/GB-Mechanical-Skills/workbench/review.html)

公开 PDF 与历史出图记录的 SHA-256 一致。

```text
2f5fc7ef3786e253cd94bb082379cb5ed1c9d20eb7e86cfd63b98c112da5bc0b
```

下列数据来自同版 DWG 的历史重开记录和本项目[解码器](../zwcad_mechanical_mcp/dxf.py)对当时 DXF 的离线复读。该原生 DWG 与 DXF 未随仓库分发。PDF 可供目视核对，单凭 PDF 无法还原这些对象句柄。

| 机械版原图的证据 | 读数 |
|---|---|
| 模型空间标注 | 10 个 `DIMENSION`、4 个 `ZWMSURFSYM`、3 个 `ZWMFCFRAME`、1 个 `ZWMDATUMID`、10 个 `ZWMNOTE` |
| 剖切标记 | 1 个 `ZWMSECTIONSYM` 与 1 个标签，`1254 ↔ 1255`，双向引用成立 |
| 右端面至槽右壁 | X=250 → 215，`1D14`，量取值 35，文字模板 `<>±0.05` |
| 槽右壁至槽左壁 | X=215 → 208，`1D7B`，量取值 7，文字模板 `<>±0.05` |
| 右端面至槽左壁 | X=250 → 208，路径 `1D14 → 1D7B`，可推算 42。若要求直标，返回 `derived`、`covered=false` |

以右端面为零、向右为正时，槽右壁为 −35，左壁为 −42。这里的 42 是推算名义距离。是否允许间接定位及如何处理公差，取决于设计要求。此次离线回读的解析警告为零，仅说明已检查的记录结构可以解析。

另一个[公开的重建 DXF](https://tksbg.github.io/GB-Mechanical-Skills/workbench/drawing.dxf)含 13 个尺寸实体，使用独立的通用图元表达。跨图核对应按功能特征、起算面和量值建立对应关系。`zwm_compare` 的逐句柄对比适用于句柄保持稳定的改版。

## 5. 一张图怎样算复核过

1. **建基线。** 记下源文件摘要、图号版次、单位、视图与图层。列出应有的尺寸、公差框、基准、表面要求和关联关系。
2. **保存并重开。** 由 CAD 端在授权副本上确认命令结束，记录新增句柄和对象类型，重开后核对量取值、文字模板、样式与引用，再导出同版 UTF-8 文本 DXF 和 PDF。
3. **查对象。** 用 `zwm_native_inspect` 先读 `warning_count` 与 `counts`，按类型翻页，核对 `reciprocal` 和对象引用。遇到代理、炸开或未支持的布局，记录未能判定的内容。
4. **查尺寸与箭头。** 用 `zwm_dimension_graph` 按视图和坐标检查路径与排除项。用 `zwm_gdt_review` 检查基准次序、箭尖到目标线段的距离、方向和末端连接。`zwm_gdt_plan` 只返回建议点列。
5. **查改版与打印。** 用 `zwm_compare` 复查稳定句柄。按目标纸幅检查比例、漏线、文字压线、符号方向和局部边界。将未检查项留给审图人，勿以“零警告”签发图纸。

## English

[Overview](../README.md) · [Reproducible MCP calls](workflow.md)

### Why a command name is only the beginning

Ask an agent to create a detail view. It might find `ZWMDETAIL`, draw a circle and place a label beside enlarged geometry. Can a drafter select the source boundary and trace it to the corresponding label and view content? That relationship is part of the deliverable.

Here, “mechanical commands” means the specialized commands supplied by ZWCAD Mechanical on top of the CAD platform. This guide draws on the 2025 Chinese installation, connector source and historical drawing checks. **This public package is read-only.** It does not distribute the local authoring extension, vendor modules or drafting resources used to create the reference drawing.

You can follow the [tool calls](workflow.md) without installing a Skill. Supply the required spans, controlled features, datum order and intended directions yourself. A Skill can organize those decisions. The MCP client's tool list determines which actions the agent can request. The loaded CAD modules and their interfaces determine which actions can run.

One separately installed connector, `zwcad-mcp 1.5.3`, provided frame, title block, parts list and symbol operations. It used mechanical object interfaces for frame data and translated some symbol parameters into ordered fields for insert, read and update functions. Its tool list included `zwcad_mech_manage_fc_frame` and `zwcad_mech_manage_surf_sym`. We found no dedicated detail-view, cutting-plane or wavy-line tool in that list. Other versions and connectors may expose different tools. A generic command channel, when present, still needs a way to convey picks, selections and follow-up answers. A leader flag alone cannot demonstrate the positions of intermediate vertices.

### Command families to verify locally

These are lookup hints from the 2025 Chinese menu. Most also appear in module registrations. For `ZWMFRAMEINIT`, the evidence here was a menu entry and aliases. Check availability, licensing and prompts in the target installation.

| Task | Candidate commands | Acceptance evidence |
|---|---|---|
| Sheet and title | `ZWMFRAMEINIT`, `ZWMFRAMEINIT2`, `ZWMTITLEEDIT` | Active frame, sheet size, style, scale and editable attributes |
| Linework | `ZWMINTELLIGENTLINE`, `ZWMCENTERLINE`, `ZWMWAVILNESSLINE` | Layer, endpoints, centre-line extensions and curved break segments |
| Sections, breaks and details | `ZWMSECTIONLINE`, `ZWMSECTIONSYMBOL`, `ZWMDETAIL` | Cutting plane, break line and detail view respectively. Check direction, label, boundary, scale and links |
| Dimensions | `ZWMHORIZONTALDIM`, `ZWMVERTICALDIM`, `ZWMDIAMETERDIM`, `ZWMRADIUSDIM` | Extension origins, selected arc or circle, measured value, scale, deviations and overrides |
| Chamfers and notes | `ZWMCHAMFERSYM`, `ZWMNOTE` | Controlled edge, text fields, leader vertices and connection |
| Datum, GD&T and surface texture | `ZWMDATUMID`, `ZWMFCFRAME`, `ZWMSURFSYM` | Datum order, raw code, value, modifiers, arrow tip and parameter slots |

Keep command names, persisted records and printed appearance separate. `ZWMSECTIONLINE` can create `ZWMSECTIONSYM` and `ZWMSECTIONSYMLABEL`. Check a detail for `ZWMDETAILSYM`, `ZWMDETAILSYMLABEL` and its `INSERT` reference. A horizontal mechanical dimension may persist as an ordinary `DIMENSION`, and a wavy line as a polyline with bulges. Identifying the exact creation command also requires a creation log.

This project's `zwm_catalog_find` searches selected PGP aliases and probable identifiers in C++ headers. Menu actions can include module loading and mode changes. Resource strings may serve multiple commands. Their IDs cannot establish prompt order.

### Why a request can return before the drawing is ready

Object interfaces accept structured fields. Interactive commands can require a selection, a pick point, options, direction, text position and a configuration window. These observations describe one environment and should not be used as a cross-version keystroke script.

- **Pending input.** In one trial `CMDNAMES` still showed `ZwmHorizontalDim` and `LASTPROMPT` requested the dimension-line position. The next command could be consumed as an answer. Check the active document, actual prompt and `CMDACTIVE`.
- **Modal forms.** A configuration window can take over input. Buttons, lists and confirmation belong to that form. Pause for operator review when a branch has no tested handler. After a timeout, check for new objects before retrying.
- **Unexpected snapping.** A cutting-plane trial took endpoints, an end-of-points response, a projection direction and a label position. Snapping shifted an intended horizontal cut even though both linked objects existed. Verify coordinates, direction and label placement after reopening.
- **Visible marks.** Printed `Ra 1.6` text alone gives no evidence of native parameter slots or an anchor. A linked cutting-plane symbol does not establish that the projected section, hatch and retained geometry are correct.

The CAD side must handle these states. The public server cannot operate the application.

### A reference drawing and a separate reconstruction

The [ZWCAD Mechanical 2025 reference PDF for DS-002/B](https://github.com/TKSBG/GB-Mechanical-Skills/blob/4be255c01fd3364866ad569c71f6708c52a949d8/examples/spindle/after.pdf) matches the recorded SHA-256 digest shown above. The following observations come from the historical DWG reopen record and an offline reread of its DXF with the [public decoder](../zwcad_mechanical_mcp/dxf.py). Those native files are not distributed. The PDF supports visual comparison only.

| Reference drawing evidence | Observed result |
|---|---|
| Model space | 10 `DIMENSION`, 4 `ZWMSURFSYM`, 3 `ZWMFCFRAME`, 1 `ZWMDATUMID` and 10 `ZWMNOTE` records |
| Section | One `ZWMSECTIONSYM` with a reciprocal label link, `1254 ↔ 1255` |
| Right face to right groove wall | X=250 → 215, `1D14`, measurement 35, text template `<>±0.05` |
| Right wall to left wall | X=215 → 208, `1D7B`, measurement 7, text template `<>±0.05` |
| Right face to left wall | X=250 → 208, `1D14 → 1D7B`, nominal 42. A direct requirement returns `derived` and `covered=false` |

With zero at the right face and positive X to the right, the groove walls lie at −35 and −42. Check the design requirements before accepting a derived location or assigning its tolerance. Zero parser warnings here only describes the supported records.

The [STEP reconstruction](https://tksbg.github.io/GB-Mechanical-Skills/workbench/review.html) has [13 editable dimensions in its DXF](https://tksbg.github.io/GB-Mechanical-Skills/workbench/drawing.dxf). Compare the two representations by feature, reference face and measurement. Use `zwm_compare` across revisions that preserve handles.

### Verification checklist

1. Record input hashes, revision, units, views, layers and independent design requirements.
2. In an authorized CAD copy, confirm completion and record new handles and types. Save, reopen and check measurements, templates, styles and links. Export a matching UTF-8 text DXF and PDF.
3. Read `warning_count` and `counts` with `zwm_native_inspect`. Page through decoded entities, check `reciprocal` and record gaps caused by proxies, exploded geometry or unknown layouts.
4. Use `zwm_dimension_graph` to check paths and exclusions by view. Use `zwm_gdt_review` to check datum order, tip location, direction and connection. `zwm_gdt_plan` only proposes vertices.
5. Compare stable handles with `zwm_compare`. Check scale, linework, text collisions, symbol direction and detail boundaries at the intended print size. Document open questions for engineering sign-off.
