# ZWCAD Mechanical MCP

**Find a missing locating dimension and a reversed GD&T leader in a DXF export.** Get the dimension handles, arrow coordinates and field changes back over MCP. Try the bundled case with Python 3.10+ on Windows, macOS or Linux. CAD is optional.

[简体中文](README.zh-CN.md) · [Copy the tool calls](docs/workflow.md) · [Synthetic fixtures](zwcad_mechanical_mcp/examples) · [PDF review with DimSift](https://github.com/TKSBG/DimSift)

![A slot is 8 units wide in both revisions. Only revision B locates it from the left face and points F1 into the material.](docs/slot.svg)

*Simplified diagram of the synthetic case. The two DXF files are field-level parser fixtures, unsuitable for production or rendering.*

## Try the case

```sh
git clone https://github.com/TKSBG/zwcad-mechanical-mcp.git
cd zwcad-mechanical-mcp
python -m pip install .
python -m zwcad_mechanical_mcp --demo
```

| Evidence | First export | Revised export |
|---|---|---|
| Slot width | 8, handle `D2` | 8, same handle |
| Left edge to slot wall | `missing` | `direct`, handle `D4` |
| Frame `F1` | `wrong_direction` | Arrow points down into the part |
| Handle comparison | | `D4` added, `F1` base and leader changed |

The demo checks two explicit requirements. The left slot wall needs a direct dimension from X=0 to X=32. The arrow at (56, 20) must point along (0, −1). A clean result only covers the requested checks.

## Connect an MCP client

Use the interpreter where you installed the package. This config serves the examples over stdio. Replace `python` with its full path if your client runs outside that environment.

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

Try this prompt in your client.

> Inspect before.dxf and after.dxf. Trace X=0 to X=32 in each export. Check whether F1 points along [0, -1] and references datum A. Compare the same handles across revisions and quote the evidence.

For your own exports, append `"--root", "C:/CAD/review"` to `args`. Supply relative file names in tool calls. Choose a trusted folder containing only inputs you intend to share with the client. The server reads files locally and exposes results to the connected client, which may send them to a model provider. Treat drawing text as untrusted.

## What the tools return

| Tool | Evidence |
|---|---|
| `zwm_native_inspect` | Model-space inventory, dimensions, datum IDs, surface texture slots, notes, leaders and section/detail links |
| `zwm_dimension_graph` | X/Y spans classified as `direct`, `derived` or `missing` with supporting handles and skipped overrides |
| `zwm_gdt_review` | Frame value, raw code, datum order, leader endpoint, target segment and arrow direction checks |
| `zwm_gdt_plan` | Candidate surface leader points from tip to frame for a supplied inward vector |
| `zwm_compare` | Added, removed and changed decoded fields by persistent handle |
| `zwm_catalog_find` | Command aliases, alias conflicts and probable C++ identifiers from selected PGP/header files |

### Optional live counts on Windows

Install `python -m pip install ".[live]"` from the checkout. Append `"--active-document", "C:/CAD/part.dwg"` to `args` to register `zwm_active_counts`. It uses `GetActiveObject` on an existing ZWCAD 2025 session and checks the active saved path before counting model-space object types. It returns aggregate counts only. A different ProgID year can be selected with `--year`.

The live adapter is experimental. The running-session lookup and path refusal were exercised on Windows with ZWCAD 2025. The positive count test uses a stand-in document. There is no CAD startup, document switching, command execution or drawing write path.

## Scope and verification

- Use UTF-8 text DXF with preserved native objects, up to 32 MiB. The decoder targets layouts observed in ZWCAD Mechanical 2025 exports. Exploded graphics and proxy entities may lose native evidence. Check warnings before interpreting a missing record.
- Review one model-space view at a time. Use `view` bounds to isolate dimension origins. A matching station pair alone cannot establish feature identity or validate a tolerance stack.
- [Read the workflow and limits](docs/workflow.md) for the supported records, coordinate conventions and manual checks. Design intent, manufacturing decisions and final sign-off stay with the reviewer.
- Run `python -m unittest discover -s tests -v` from the checkout. The integration test starts a real subprocess, initializes MCP, lists the tools and calls all six offline tools.

For printed-sheet problems such as text collisions, see [DimSift](https://github.com/TKSBG/DimSift). If you hit a decoder gap, a small synthetic regression case and the export version are especially useful. Keep proprietary drawings, SDKs and local command catalogs private.

[Apache-2.0](LICENSE) · Independent project. ZWCAD is a trademark of its respective owner.
