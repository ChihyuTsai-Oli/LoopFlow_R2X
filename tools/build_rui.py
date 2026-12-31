"""從三個產品的工具列複製按鈕，組成 LoopFlow R2X。

圖示整段原文複製，避免 XML 解析器改寫 SVG。
已有的按鈕沿用原本的 GUID，使用者改過的工具列才不會失效；只有新按鈕才產生新的。
"""
from __future__ import annotations

import base64
import re
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [
    Path(r"E:\_GitHub\LoopFlow_Rhino-to-Blender-Sync\wip\docs\toolbar\LoopFlow_R2B.rui"),
    Path(r"E:\_GitHub\LoopFlow_Rhino-to-Octane-Sync\wip\docs\toolbar\LoopFlow_R2O.rui"),
    Path(r"E:\_GitHub\LoopFlow_Rhino-to-MEP-Sync\wip\docs\toolbar\LoopFlow_R2M.rui"),
]
OUT = ROOT / "toolbar" / "LoopFlow_R2X.rui"
TOOLBAR_PNG = ROOT / "packaging" / "toolbar.png"

ITEM_RE = re.compile(r"<tool_bar_item\b.*?</tool_bar_item>", re.DOTALL)
MACRO_RE = re.compile(r"<macro_item\b.*?</macro_item>", re.DOTALL)
ICON_RE = re.compile(r"<icon\b.*?</icon>", re.DOTALL)
GUID_ATTR = re.compile(r'\bguid="([^"]+)"')
SIDE_RE = {
    "left_macro_id": re.compile(r"<left_macro_id>([^<]+)</left_macro_id>"),
    "right_macro_id": re.compile(r"<right_macro_id>([^<]+)</right_macro_id>"),
}
BITMAP_RE = re.compile(r'\bbitmap_id="([^"]+)"')


TEXT_RE = re.compile(r"<text>.*?</text>", re.DOTALL)
SCRIPT_RE = re.compile(r"<script>(.*?)</script>", re.DOTALL)
SPACER_RE = re.compile(r'<tool_bar_item guid="([^"]+)" button_style="spacer" />')
KNOWN: dict = {}


def gid(key: str) -> str:
    """key 是用途加指令；現行 .rui 有這個項目就沿用它的 GUID。"""
    return KNOWN.get(key) or str(uuid.uuid4())


def script_of(macro: str) -> str:
    return SCRIPT_RE.search(macro).group(1).strip()


def remember(text: str) -> None:
    """記下現行 LoopFlow_R2X.rui 的 GUID。"""
    KNOWN["root"] = re.search(r'<RhinoUI\b[^>]*\bguid="([^"]+)"', text).group(1)
    KNOWN["group"] = re.search(r'<tool_bar_group guid="([^"]+)"', text).group(1)
    tab = re.search(r'<tool_bar guid="([^"]+)" bitmap_id="([^"]+)"', text)
    KNOWN["tab"], KNOWN["tab icon"] = tab.groups()
    KNOWN["tab icon block"] = blocks(ICON_RE, text)[KNOWN["tab icon"]]
    for index, spacer in enumerate(SPACER_RE.findall(text), 1):
        KNOWN["spacer " + str(index)] = spacer
    macros = blocks(MACRO_RE, text)
    for guid, macro in macros.items():
        KNOWN["macro " + script_of(macro)] = guid
        KNOWN["icon " + script_of(macro)] = BITMAP_RE.search(macro).group(1)
    for item in ITEM_RE.findall(SPACER_RE.sub("", text)):
        left = SIDE_RE["left_macro_id"].search(item).group(1).strip()
        KNOWN["item " + script_of(macros[left])] = GUID_ATTR.search(item).group(1)


def blocks(pattern, text):
    found = {}
    for match in pattern.finditer(text):
        block = match.group(0)
        key = GUID_ATTR.search(block)
        if key:
            found[key.group(1)] = block
    return found


def take_group(path: Path):
    text = path.read_text(encoding="utf-8")
    macros = blocks(MACRO_RE, text)
    icons = blocks(ICON_RE, text)
    toolbar = re.search(r"<tool_bar\b.*?</tool_bar>", text, re.DOTALL)
    if toolbar is None:
        raise SystemExit("no toolbar in " + str(path))
    items = []
    out_macros = []
    out_icons = []
    macro_map = {}
    icon_map = {}
    for raw_item in ITEM_RE.findall(toolbar.group(0)):
        item = raw_item
        kept = False
        for side, pattern in SIDE_RE.items():
            found = pattern.search(item)
            if found is None:
                continue
            old = found.group(1).strip()
            if old not in macros:
                item = pattern.sub("", item)
                continue
            if old not in macro_map:
                cloned = macros[old]
                script = script_of(cloned)
                new_macro = gid("macro " + script)
                cloned = GUID_ATTR.sub('guid="' + new_macro + '"', cloned, count=1)
                bitmap = BITMAP_RE.search(cloned)
                if bitmap and bitmap.group(1) in icons:
                    old_icon = bitmap.group(1)
                    if old_icon not in icon_map:
                        icon = icons[old_icon]
                        new_icon = gid("icon " + script)
                        icon = GUID_ATTR.sub('guid="' + new_icon + '"', icon, count=1)
                        icon_map[old_icon] = new_icon
                        out_icons.append(icon)
                    cloned = BITMAP_RE.sub(
                        'bitmap_id="' + icon_map[old_icon] + '"', cloned, count=1
                    )
                macro_map[old] = new_macro
                out_macros.append(cloned)
            item = item.replace(old, macro_map[old], 1)
            kept = True
        if kept:
            left = SIDE_RE["left_macro_id"].search(raw_item).group(1).strip()
            lines = ['      <tool_bar_item guid="' + gid("item " + script_of(macros[left])) + '">']
            name = TEXT_RE.search(item)
            if name:
                lines.append("        " + name.group(0))
            for side, pattern in SIDE_RE.items():
                found = pattern.search(item)
                if found:
                    lines.append("        <" + side + ">" + found.group(1).strip() + "</" + side + ">")
            lines.append("      </tool_bar_item>")
            items.append("\n".join(lines))
    return items, out_macros, out_icons


def toolbar_icon():
    if "tab icon block" in KNOWN:  # 分頁圖示有自己的淺／深色 SVG，不從 PNG 重做
        return KNOWN["tab icon"], KNOWN["tab icon block"]
    raw = base64.b64encode(TOOLBAR_PNG.read_bytes()).decode("ascii")
    icon_guid = gid("tab icon")
    icon = (
        f'<icon guid="{icon_guid}" name="LoopFlow_R2X.svg">\n'
        "      <light><svg width=\"48\" height=\"48\" version=\"1.1\" "
        'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'
        f'<image href="data:image/png;base64,{raw}" width="48" height="48"/>'
        "</svg></light>\n"
        "    </icon>"
    )
    return icon_guid, icon


def main():
    if OUT.is_file():
        remember(OUT.read_text(encoding="utf-8"))
    groups = [take_group(path) for path in SOURCES]
    counts = [len(group[0]) for group in groups]
    if counts != [4, 5, 4]:
        raise SystemExit("expected 4, 5 and 4 buttons in the source toolbars, got " + str(counts))
    root = gid("root")
    group_guid = gid("group")
    tab = gid("tab")
    icon_guid, icon = toolbar_icon()
    parts = [
        '<?xml version="1.0" encoding="utf-8"?>',
        f'<RhinoUI major_ver="5" minor_ver="0" guid="{root}">',
        "  <tool_bar_groups>",
        f'    <tool_bar_group guid="{group_guid}" dock="top" visable="true" '
        f'active_tool_bar="{tab}" hide_single_tab="False">',
        "      <text>",
        "        <locale_1033>LoopFlow R2X</locale_1033>",
        "      </text>",
        f'      <tool_bar_group_item guid="{tab}" major_version="1" minor_version="1">',
        "        <text>",
        "        <locale_1033>LoopFlow R2X</locale_1033>",
        "        </text>",
        f"        <tool_bar_id>{tab}</tool_bar_id>",
        "      </tool_bar_group_item>",
        "    </tool_bar_group>",
        "  </tool_bar_groups>",
        "  <tool_bars>",
        f'    <tool_bar guid="{tab}" bitmap_id="{icon_guid}">',
        "      <text>",
        "        <locale_1033>LoopFlow R2X</locale_1033>",
        "      </text>",
    ]
    macros = []
    icons = [icon]
    for index, (buttons, group_macros, group_icons) in enumerate(groups):
        if index:
            spacer = gid("spacer " + str(index))
            parts.append(
                f'      <tool_bar_item guid="{spacer}" button_style="spacer" />'
            )
        parts.extend(buttons)
        macros.extend(group_macros)
        icons.extend(group_icons)
    parts.extend(
        [
            "    </tool_bar>",
            "  </tool_bars>",
            "  <macros>",
        ]
    )
    for macro in macros:
        parts.append("    " + macro.replace("\n", "\n    "))
    parts.append("  </macros>")
    parts.append("  <icons>")
    for icon_block in icons:
        parts.append("    " + icon_block)
    parts.extend(["  </icons>", "</RhinoUI>", ""])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    text_out = "\n".join(parts)
    OUT.write_text(text_out, encoding="utf-8", newline="\n")
    print("buttons", text_out.count("<tool_bar_item "))
    print("separators", text_out.count('button_style="spacer"'))
    for token in (
        "! _RBOpen",
        "! _RBModels",
        "! _RBObjects",
        "! _RBCamera",
        "! _RBCameraPush",
        "! _RBLight",
        "! _RBLightPush",
        "! _ROOpen",
        "! _ROReMaterials",
        "! _ROModels",
        "! _ROObjects",
        "! _ROCamera",
        "! _ROCameraPush",
        "! _ROPoint",
        "! _RMOpen",
        "! _RMStorey",
        "! _RMModels",
        "! _RMInbound",
    ):
        if token not in text_out:
            raise SystemExit("missing " + token)
    if "c40c3a2a" in text_out or "653f328d" in text_out:
        raise SystemExit("dangling right-click macro was copied")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
