#!/usr/bin/env python3
"""
MSX Graphic DB Visual & Hardware Inspector Generator
Scans msx_gfx_db/ and produces:
  1. previews/inspector.html         : Self-contained interactive visual inspector (pixel-art zoom,
                                       8x8 grid toggle, background toggle, filters, palette swatches,
                                       automatic MONO/MSX1/MSX2 quality & constraint warnings)
  2. previews/inspection_report.json : Machine-readable QA report for CLI/automation
"""

import argparse
import base64
import html
import json
import os
import sys
from typing import Dict, List, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from msx_palette import TMS9918A_NAMES, TMS9918A_PALETTE, validate_constraints
from png_codec import read_png_indexed


def inspect_png(path: str, mode: str) -> Dict[str, object]:
    w, h, indices, _ = read_png_indexed(path)
    rep = validate_constraints(indices, mode=mode)
    total_px = w * h
    opaque_px = sum(1 for row in indices for c in row if c != 0)
    fill_ratio = (opaque_px / total_px) if total_px else 0.0

    # Extra visual quality heuristics
    qa_flags: List[str] = []
    if mode == "mono":
        if fill_ratio >= 0.95:
            qa_flags.append(f"MONOベタ塗り疑い ({fill_ratio*100:.0f}%点灯)")
        elif fill_ratio <= 0.05:
            qa_flags.append(f"MONOドット消失疑い ({fill_ratio*100:.0f}%点灯)")
    elif mode == "msx1":
        if rep["msx1_bg_violation_count"] > 0:
            qa_flags.append(f"MSX1 BG 8px2色違反 ({rep['msx1_bg_violation_count']}箇所)")
        if rep["msx1_spr_layers"] > 1:
            qa_flags.append(f"MSX1 SPR {rep['msx1_spr_layers']}色重ね")

    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")

    mono_bytes = ((w + 7) // 8) * h
    msx2_bytes = ((w + 1) // 2) * h

    return {
        "path": path,
        "width": w,
        "height": h,
        "fill_ratio": round(fill_ratio, 3),
        "used_colors": rep["used_colors"],
        "used_opaque_colors": rep["used_opaque_colors"],
        "msx1_bg_violations": rep["msx1_bg_violation_count"],
        "msx1_spr_layers": rep["msx1_spr_layers"],
        "mono_bytes": mono_bytes,
        "msx2_bytes": msx2_bytes,
        "qa_flags": qa_flags,
        "data_uri": f"data:image/png;base64,{b64}",
    }


def scan_db(db_root: str) -> List[Dict[str, object]]:
    """Group DB entries by (theme, size, filename) across modes (msx2, msx1, mono)."""
    grouped: Dict[Tuple[str, str, str], Dict[str, str]] = {}
    if not os.path.isdir(db_root):
        return []

    for theme in sorted(os.listdir(db_root)):
        theme_dir = os.path.join(db_root, theme)
        if not os.path.isdir(theme_dir):
            continue
        for mode in ("msx2", "msx1", "mono"):
            mode_dir = os.path.join(theme_dir, mode)
            if not os.path.isdir(mode_dir):
                continue
            for size_dir in sorted(os.listdir(mode_dir)):
                s_path = os.path.join(mode_dir, size_dir)
                if not os.path.isdir(s_path):
                    continue
                for fn in sorted(os.listdir(s_path)):
                    if not fn.lower().endswith(".png"):
                        continue
                    key = (theme, size_dir, fn)
                    grouped.setdefault(key, {})[mode] = os.path.join(s_path, fn)

    records: List[Dict[str, object]] = []
    for (theme, size_dir, fn), mode_paths in sorted(grouped.items()):
        stem = os.path.splitext(fn)[0]
        category = stem.split("_")[0] if "_" in stem else "other"
        modes_info: Dict[str, object] = {}
        all_flags: List[str] = []

        for m in ("msx2", "msx1", "mono"):
            if m in mode_paths:
                info = inspect_png(mode_paths[m], m)
                modes_info[m] = info
                all_flags.extend(info["qa_flags"])
            else:
                all_flags.append(f"{m}欠損")

        # Determine severity: 'error' for MONO blob/vanish or missing mode or MSX1 BG violation;
        # 'notice' for MSX1 multi-layer sprite info; 'ok' otherwise.
        has_hard_warn = any(
            ("ベタ塗り" in fl or "消失" in fl or "BG 8px2色違反" in fl or "欠損" in fl)
            for fl in all_flags
        )
        has_notice = any("SPR" in fl for fl in all_flags)
        status = "warn" if has_hard_warn else ("notice" if has_notice else "ok")

        records.append(
            {
                "theme": theme,
                "size": size_dir,
                "filename": fn,
                "stem": stem,
                "category": category,
                "status": status,
                "flags": all_flags,
                "modes": modes_info,
            }
        )
    return records


def render_html(records: List[Dict[str, object]], out_html: str) -> None:
    sizes = sorted({r["size"] for r in records})
    categories = sorted({r["category"] for r in records})
    total = len(records)
    warn_cnt = sum(1 for r in records if r["status"] == "warn")
    notice_cnt = sum(1 for r in records if r["status"] == "notice")
    ok_cnt = sum(1 for r in records if r["status"] == "ok")

    pal_hex = {
        idx: f"#{r:02x}{g:02x}{b:02x}" for idx, (r, g, b) in enumerate(TMS9918A_PALETTE)
    }

    cards_html: List[str] = []
    for r in records:
        flags_html = "".join(
            f'<span class="badge {"badge-warn" if ("ベタ塗り" in f or "消失" in f or "BG" in f or "欠損" in f) else "badge-notice"}">{html.escape(f)}</span>'
            for f in r["flags"]
        )
        if not flags_html:
            flags_html = '<span class="badge badge-ok">OK</span>'

        mode_cols = []
        for m in ("msx2", "msx1", "mono"):
            info = r["modes"].get(m)
            if not info:
                mode_cols.append(f'<div class="mode-col"><div class="mode-lbl">{m}</div><div class="missing">MISSING</div></div>')
                continue
            swatches = "".join(
                f'<span class="sw" title="{c}: {TMS9918A_NAMES.get(c,"")}" style="background:{pal_hex[c]}"></span>'
                for c in info["used_opaque_colors"]
            )
            meta = f'{len(info["used_opaque_colors"])}色 / {int(info["fill_ratio"]*100)}%'
            if m == "msx2":
                meta += f' / {info["msx2_bytes"]}B'
            elif m == "mono":
                meta += f' / {info["mono_bytes"]}B'
            mode_cols.append(
                f'<div class="mode-col">'
                f'<div class="mode-lbl">{m.upper()}</div>'
                f'<div class="sprite-box" data-w="{info["width"]}" data-h="{info["height"]}">'
                f'<img src="{info["data_uri"]}" width="{info["width"]}" height="{info["height"]}" alt="{html.escape(r["stem"])}_{m}"/>'
                f'<div class="grid-overlay"></div>'
                f'</div>'
                f'<div class="swatches">{swatches}</div>'
                f'<div class="meta">{meta}</div>'
                f'</div>'
            )

        cards_html.append(
            f'<div class="card status-{r["status"]}" '
            f'data-size="{html.escape(r["size"])}" '
            f'data-cat="{html.escape(r["category"])}" '
            f'data-status="{html.escape(r["status"])}" '
            f'data-name="{html.escape(r["stem"].lower())}">'
            f'<div class="card-head">'
            f'<span class="title">{html.escape(r["stem"])}</span>'
            f'<span class="size-tag">{html.escape(r["size"])}</span>'
            f'</div>'
            f'<div class="modes">{"".join(mode_cols)}</div>'
            f'<div class="badges">{flags_html}</div>'
            f'</div>'
        )

    size_opts = "".join(f'<option value="{s}">{s}</option>' for s in sizes)
    cat_opts = "".join(f'<option value="{c}">{c}</option>' for c in categories)

    page = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8" />
<title>MSX Graphic DB Inspector</title>
<style>
  :root {{ --zoom: 6; --bg: #080810; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #12141c; color: #e6e9f0; }}
  header {{ position: sticky; top: 0; z-index: 10; background: #1b1f2b; border-bottom: 1px solid #2e3446; padding: 12px 18px; display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between; }}
  h1 {{ margin: 0; font-size: 16px; letter-spacing: 0.03em; }}
  .stats {{ font-size: 13px; color: #aab2c5; display: flex; gap: 10px; }}
  .stats b {{ color: #fff; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  select, input[type=text], button {{ background: #262b3a; color: #e6e9f0; border: 1px solid #3c445c; border-radius: 6px; padding: 5px 9px; font-size: 12px; }}
  button {{ cursor: pointer; }}
  button.active {{ background: #3b6ef6; border-color: #5b88ff; color: #fff; }}
  main {{ padding: 16px; display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 14px; }}
  .card {{ background: #1a1e29; border: 1px solid #2b3142; border-radius: 10px; padding: 12px; display: flex; flex-direction: column; gap: 10px; }}
  .card.status-warn {{ border-color: #e05252; }}
  .card-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
  .title {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; font-weight: 600; word-break: break-all; }}
  .size-tag {{ font-size: 11px; background: #2b3245; color: #9db4ff; padding: 2px 6px; border-radius: 4px; white-space: nowrap; }}
  .modes {{ display: flex; gap: 8px; justify-content: space-between; }}
  .mode-col {{ flex: 1; display: flex; flex-direction: column; align-items: center; gap: 4px; background: #13161f; border-radius: 6px; padding: 6px 4px; }}
  .mode-lbl {{ font-size: 10px; font-weight: 700; color: #8c96ad; letter-spacing: 0.06em; }}
  .sprite-box {{ position: relative; display: flex; align-items: center; justify-content: center; padding: 4px; border-radius: 4px; background: var(--bg); overflow: hidden; }}
  body.bg-checker .sprite-box {{ background-image: linear-gradient(45deg, #1b1f2c 25%, transparent 25%), linear-gradient(-45deg, #1b1f2c 25%, transparent 25%), linear-gradient(45deg, transparent 75%, #1b1f2c 75%), linear-gradient(-45deg, transparent 75%, #1b1f2c 75%); background-size: 12px 12px; background-position: 0 0, 0 6px, 6px -6px, -6px 0; background-color: #0e1018; }}
  body.bg-blue .sprite-box {{ background: #1c2460; }}
  .sprite-box img {{ image-rendering: pixelated; image-rendering: crisp-edges; display: block; }}
  .grid-overlay {{ display: none; position: absolute; inset: 4px; pointer-events: none; background-image: linear-gradient(to right, rgba(255,255,0,0.35) 1px, transparent 1px), linear-gradient(to bottom, rgba(255,255,0,0.35) 1px, transparent 1px); }}
  body.show-grid .grid-overlay {{ display: block; }}
  .swatches {{ display: flex; flex-wrap: wrap; gap: 2px; justify-content: center; min-height: 10px; }}
  .sw {{ width: 9px; height: 9px; border-radius: 2px; border: 1px solid rgba(255,255,255,0.25); display: inline-block; }}
  .meta {{ font-size: 10px; color: #8f99b0; text-align: center; }}
  .badges {{ display: flex; flex-wrap: wrap; gap: 4px; }}
  .badge {{ font-size: 10px; padding: 2px 6px; border-radius: 4px; font-weight: 600; }}
  .badge-ok {{ background: #1d3b2a; color: #6de29c; }}
  .badge-notice {{ background: #36301b; color: #f2c96b; }}
  .badge-warn {{ background: #451c1c; color: #ff8585; }}
  .missing {{ font-size: 11px; color: #ff6b6b; padding: 16px 4px; }}
</style>
</head>
<body class="bg-checker">
<header>
  <div>
    <h1>MSX Graphic DB Inspector</h1>
    <div class="stats">
      <span>Total: <b id="vis-cnt">{total}</b> / {total}</span>
      <span>OK: <b style="color:#6de29c">{ok_cnt}</b></span>
      <span>Notice(SPR多色): <b style="color:#f2c96b">{notice_cnt}</b></span>
      <span>Warn(要確認): <b style="color:#ff8585">{warn_cnt}</b></span>
    </div>
  </div>
  <div class="controls">
    <select id="f-size"><option value="">全サイズ</option>{size_opts}</select>
    <select id="f-cat"><option value="">全カテゴリ</option>{cat_opts}</select>
    <select id="f-status">
      <option value="">全ステータス</option>
      <option value="warn">Warnのみ</option>
      <option value="notice">Notice(SPR多色)のみ</option>
      <option value="ok">OKのみ</option>
    </select>
    <input type="text" id="f-q" placeholder="名前で検索 (例: slime, hero)" />
    <select id="zoom">
      <option value="3">3x</option>
      <option value="4">4x</option>
      <option value="6" selected>6x</option>
      <option value="8">8x</option>
    </select>
    <select id="bg-mode">
      <option value="bg-checker" selected>背景: チェック</option>
      <option value="bg-black">背景: MSX黒</option>
      <option value="bg-blue">背景: MSX青</option>
    </select>
    <button id="btn-grid" type="button">8x8グリッド</button>
  </div>
</header>
<main id="grid">
{"".join(cards_html)}
</main>
<script>
  const cards = Array.from(document.querySelectorAll('.card'));
  const fSize = document.getElementById('f-size');
  const fCat = document.getElementById('f-cat');
  const fStatus = document.getElementById('f-status');
  const fQ = document.getElementById('f-q');
  const zoomSel = document.getElementById('zoom');
  const bgSel = document.getElementById('bg-mode');
  const btnGrid = document.getElementById('btn-grid');
  const visCnt = document.getElementById('vis-cnt');

  function applyZoom() {{
    const z = parseInt(zoomSel.value, 10);
    document.querySelectorAll('.sprite-box').forEach(box => {{
      const w = parseInt(box.dataset.w, 10);
      const h = parseInt(box.dataset.h, 10);
      const scale = w >= 32 ? Math.max(2, Math.floor(z * 0.6)) : z;
      const img = box.querySelector('img');
      img.style.width = (w * scale) + 'px';
      img.style.height = (h * scale) + 'px';
      const ov = box.querySelector('.grid-overlay');
      ov.style.backgroundSize = (8 * scale) + 'px ' + (8 * scale) + 'px';
    }});
  }}

  function applyFilter() {{
    const s = fSize.value, c = fCat.value, st = fStatus.value, q = fQ.value.trim().toLowerCase();
    let shown = 0;
    cards.forEach(card => {{
      const ok = (!s || card.dataset.size === s)
              && (!c || card.dataset.cat === c)
              && (!st || card.dataset.status === st)
              && (!q || card.dataset.name.includes(q));
      card.style.display = ok ? '' : 'none';
      if (ok) shown++;
    }});
    visCnt.textContent = shown;
  }}

  [fSize, fCat, fStatus].forEach(el => el.addEventListener('change', applyFilter));
  fQ.addEventListener('input', applyFilter);
  zoomSel.addEventListener('change', applyZoom);
  bgSel.addEventListener('change', () => {{
    document.body.classList.remove('bg-checker', 'bg-black', 'bg-blue');
    document.body.classList.add(bgSel.value);
  }});
  btnGrid.addEventListener('click', () => {{
    btnGrid.classList.toggle('active');
    document.body.classList.toggle('show-grid');
  }});
  applyZoom();
</script>
</body>
</html>
"""
    os.makedirs(os.path.dirname(os.path.abspath(out_html)), exist_ok=True)
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(page)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build MSX Graphic DB visual & QA inspector.")
    parser.add_argument("--db-root", default="msx_gfx_db")
    parser.add_argument("--out-html", default="previews/inspector.html")
    parser.add_argument("--out-json", default="previews/inspection_report.json")
    args = parser.parse_args()

    records = scan_db(args.db_root)
    render_html(records, args.out_html)

    # Save JSON report without embedded base64 images to keep it compact
    compact = []
    for r in records:
        c_modes = {}
        for m, info in r["modes"].items():
            c_modes[m] = {k: v for k, v in info.items() if k != "data_uri"}
        compact.append({**r, "modes": c_modes})

    os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
    with open(args.out_json, "w", encoding="utf-8") as f:
        json.dump(compact, f, ensure_ascii=False, indent=2)

    warns = [r for r in records if r["status"] == "warn"]
    notices = [r for r in records if r["status"] == "notice"]
    oks = [r for r in records if r["status"] == "ok"]
    print(f"[Inspector] Scanned {len(records)} asset groups -> OK={len(oks)}, Notice={len(notices)}, Warn={len(warns)}")
    for r in warns:
        print(f"  [WARN] {r['size']}/{r['stem']}: {', '.join(r['flags'])}")
    print(f"[Inspector] HTML : {args.out_html}")
    print(f"[Inspector] JSON : {args.out_json}")


if __name__ == "__main__":
    main()
