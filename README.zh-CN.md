# 中望机械版 MCP

**槽宽已经标了，槽的位置定了吗？形位公差箭头指向材料内部了吗？** 这个只读 MCP 服务从中望机械版导出的 DXF 中查尺寸、引线和基准，返回对象句柄、坐标和修改记录。用 Python 3.10 以上版本就能在 Windows、macOS 或 Linux 上试跑，无需安装 CAD。

[English](README.md) · [完整调用示例](docs/workflow.md) · [合成测试文件](zwcad_mechanical_mcp/examples) · [用 DimSift 检查 PDF](https://github.com/TKSBG/DimSift)

![两版槽宽均为 8。B 版补了从左端到槽左壁的 32 定位尺寸，并修正了 F1 指向。](docs/slot.svg)

图中只画了与检查相关的内容。两个 DXF 是手写的解析测试样本，不能用于加工或验证 CAD 渲染效果。

## 先跑一遍

```sh
git clone https://github.com/TKSBG/zwcad-mechanical-mcp.git
cd zwcad-mechanical-mcp
python -m pip install .
python -m zwcad_mechanical_mcp --demo
```

| 检查内容 | A 版 | B 版 |
|---|---|---|
| 槽宽 | 8，句柄 `D2` | 仍为 8 |
| 从左端到槽左壁 | `missing`，未找到定位关系 | `direct`，对应新增尺寸 `D4` |
| 公差框 `F1` | `wrong_direction`，引线箭头反向 | 箭头向下，指入材料 |
| 同句柄比较 | | 新增 `D4`，修改 `F1` 的连接点和引线 |

本例明确要求从 X=0 到 X=32 直接标注，箭尖在 (56, 20)，材料内法向为 (0, −1)。结果仅覆盖输入的检查项。

## 接入 MCP 客户端

在客户端的 stdio 配置里加入以下内容。若客户端看不到当前虚拟环境，把 `python` 换成刚才安装时用的解释器完整路径。

```json
{
  "mcpServers": {
    "zwcad-mechanical": {
      "command": "python",
      "args": ["-m", "zwcad_mechanical_mcp"]
    }
  }
}
```

默认只访问安装包里的合成样本。可以直接这样提问。

> 分别读 before.dxf 和 after.dxf，核对 X=0 到 X=32 是否直接标注。看 F1 引线箭头是否沿 [0, -1] 指入材料、是否引用基准 A。列出修改前后的对象句柄和依据。

检查自己的 DXF 时，在 `args` 末尾追加 `"--root", "C:/CAD/review"`，工具调用里只传相对文件名。建议使用单独的可信文件夹，只放本次允许读取的文件。服务在本地运行，结果会返回客户端，客户端可能再把内容发送给模型服务商。图中文字应按数据处理。

## 六个默认工具

| 工具 | 用途 |
|---|---|
| `zwm_native_inspect` | 按模型空间对象类型分页查看尺寸、基准、粗糙度字段、注释引线、剖切及局部放大符号关联 |
| `zwm_dimension_graph` | 追溯 X/Y 尺寸链，区分直接标注、间接推算和缺失，列出证据句柄与被排除的覆盖文字 |
| `zwm_gdt_review` | 核对公差值、原始代号、基准次序、引线连接点、受控线段和箭头方向 |
| `zwm_gdt_plan` | 给定材料内法向和公差框连接点，计算面要素引线的候选折点 |
| `zwm_compare` | 按持久句柄比较两版导出文件中已解码的字段 |
| `zwm_catalog_find` | 从指定 PGP、C++ 头文件中检索命令别名、冲突项及候选接口名 |

### 可选的 Windows 实时计数

在源码目录执行 `python -m pip install ".[live]"`，然后在 `args` 末尾追加 `"--active-document", "C:/CAD/part.dwg"`，才会注册第七个工具 `zwm_active_counts`。它用 `GetActiveObject` 连接已运行的中望 2025，核对当前已保存文档的完整路径，匹配后才读取模型空间实体类型并返回汇总数量。其他年份可以用 `--year` 指定 COM 年份。

此功能仍属实验性。在 Windows 中望 2025 上验证了现有进程连接和路径不匹配时拒绝读取。成功计数路径使用模拟对象测试。代码不会启动 CAD、切换图纸、执行绘图命令或写回文件。

## 使用边界

- 从中望机械版导出保留原生对象的 UTF-8 文本 DXF，每份最多 32 MiB。当前解码器依据机械版 2025 导出结构编写。炸开、代理实体或其他版本可能缺少字段，解释结果前先看警告。
- 一次审一个视图，使用 `view` 限定尺寸界线起点范围。坐标匹配仍需人工判断要素身份、尺寸公差链和标注是否可见。
- [工作流与限制](docs/workflow.md) 给出具体字段、调用示例和人工复核项。工艺可行性、设计要求和出图签审由工程人员确认。
- 在仓库目录执行 `python -m unittest discover -s tests -v`。集成测试启动独立进程，执行 MCP 握手、工具枚举和六个默认工具的真实调用。

打印后的文字压线和标注碰撞可以用 [DimSift](https://github.com/TKSBG/DimSift) 接着检查。欢迎提交能复现问题的合成样本和导出版本。请保留图纸、SDK 与本地命令表的私密性。

[Apache-2.0](LICENSE) · 本项目独立开发，中望及 ZWCAD 商标归各自权利人所有。
