"""Image prompts from plan.json -> N PDFs (one per batch) + prompts.csv. Free, local.
usage: python prompt_pdf.py <project_dir> [batches]
If batches is given, assets are split evenly in plan order (characters first) and `batch` is written back to plan.json."""
import csv, json, sys
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, KeepTogether
from reportlab.lib import colors

ORDER = {"ch": 0, "pr": 1, "bg": 2, "fx": 3, "card": 4}


def run(project: Path, batches: int | None = None):
    plan_p = project / "plan.json"
    plan = json.loads(plan_p.read_text(encoding="utf-8"))
    # built-ins are drawn in code; "reused" assets already have images (copied from another project)
    assets = [a for a in plan.get("assets", []) if not a["id"].startswith(("bg-builtin-", "fx-builtin-")) and not a.get("reused")]
    used = {}
    for s in plan.get("scenes", []):
        for L in s.get("layers", []):
            used.setdefault(L["asset"], []).append(s["id"])
    if batches:
        assets.sort(key=lambda a: ORDER.get(a.get("kind"), 9))
        n = len(assets)
        for i, a in enumerate(assets):
            a["batch"] = 1 + i * batches // max(1, n)
        by_id = {a["id"]: a for a in assets}
        for a in plan["assets"]:
            if a["id"] in by_id:
                a["batch"] = by_id[a["id"]]["batch"]
        plan_p.write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
    nb = max([a.get("batch", 1) for a in assets] or [1])
    title = plan.get("meta", {}).get("title", project.name)
    missing = [a["id"] for a in assets if not a.get("prompt") or a["prompt"].strip() in ("", "…")]
    h = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=16, leading=20, spaceAfter=4)
    sm = ParagraphStyle("s", fontName="Helvetica", fontSize=9, leading=12, textColor=colors.HexColor("#555555"))
    fn = ParagraphStyle("f", fontName="Helvetica-Bold", fontSize=11, leading=14)
    body = ParagraphStyle("b", fontName="Helvetica", fontSize=10, leading=13.5)
    out = []
    for b in range(1, nb + 1):
        items = [a for a in assets if a.get("batch", 1) == b]
        pdf = project / f"prompts_batch_{b}.pdf"
        doc = SimpleDocTemplate(str(pdf), pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=14 * mm, bottomMargin=14 * mm)
        story = [Paragraph(f"{title} — image prompts, batch {b} of {nb}", h),
                 Paragraph(f"{len(items)} images. Save each one with exactly the file name shown. Characters and props "
                           f"are on a flat green (or magenta) screen; the app cuts them out. Put all files in one folder "
                           f"or zip and choose it in Studio → step 2.", sm), Spacer(1, 6)]
        for i, a in enumerate(items, 1):
            kind = {"bg": "Background 16:9", "ch": "Character cutout", "pr": "Prop cutout"}.get(a.get("kind"), a.get("kind", ""))
            screen = a.get("screen", "green") if a.get("kind") in ("ch", "pr") else "-"
            meta = f"{kind} · screen: {screen} · used in {len(used.get(a['id'], []))} scenes"
            t = Table([[Paragraph(f"{i}. {a['id']}.png", fn), Paragraph(meta, sm)],
                       [Paragraph((a.get("prompt") or "(prompt missing)").replace("&", "&amp;").replace("<", "&lt;"), body), ""]],
                      colWidths=[95 * mm, 83 * mm])
            t.setStyle(TableStyle([("SPAN", (0, 1), (1, 1)), ("BACKGROUND", (0, 0), (1, 0), colors.HexColor("#F3E3C3")),
                                   ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#999999")),
                                   ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 5),
                                   ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
            story += [KeepTogether([t]), Spacer(1, 6)]
        doc.build(story)
        out.append(pdf.name)
    with open(project / "prompts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["batch", "file", "kind", "screen", "prompt", "used_in"])
        for a in sorted(assets, key=lambda a: (a.get("batch", 1), ORDER.get(a.get("kind"), 9))):
            w.writerow([a.get("batch", 1), a["id"] + ".png", a.get("kind"), a.get("screen", "green") if a.get("kind") in ("ch", "pr") else "",
                        a.get("prompt", ""), ";".join(used.get(a["id"], []))])
    return {"pdfs": out, "images": len(assets), "missing_prompts": missing}


if __name__ == "__main__":
    r = run(Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else None)
    print(r)
