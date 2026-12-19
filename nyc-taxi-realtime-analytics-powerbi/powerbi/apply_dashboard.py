"""Stage reviewed dashboard definitions into a user-created EMPTY PBIP.
No credentials, PBIX files, publication, or refresh settings are touched.
"""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parent
DRAFT = ROOT / "draft"

def read_json(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def inside(root, relative):
    if not isinstance(relative, str):
        raise ValueError("Project reference must be a relative path.")
    p = (root / relative.replace("\\", "/")).resolve()
    if p == root.resolve() or root.resolve() not in p.parents:
        raise ValueError(f"Project reference leaves the project directory: {relative}")
    return p

def inspect(pbip):
    pbip=Path(pbip).resolve()
    if pbip.suffix.lower() != ".pbip" or not pbip.is_file():
        raise ValueError("Select a real .pbip file previously saved by Power BI Desktop.")
    doc=read_json(pbip)
    refs=[a["report"]["path"] for a in doc.get("artifacts",[]) if "report" in a]
    if len(refs)!=1:
        raise ValueError("Expected a single local report artifact in the .pbip.")
    report=inside(pbip.parent,refs[0])
    bypath=read_json(report/"definition.pbir").get("datasetReference",{}).get("byPath",{})
    model=(report/bypath.get("path","").replace("\\","/")).resolve()
    if not bypath.get("path") or pbip.parent not in model.parents or model==report:
        raise ValueError("A local semantic model must be referenced by this report.")
    rdef=report/"definition"; mdef=model/"definition"
    if not (rdef/"report.json").is_file() or not (rdef/"pages").is_dir():
        raise ValueError("Report must already use enhanced PBIR format; save/update it in Desktop.")
    if not (mdef/"model.tmdl").is_file() or not (mdef/"database.tmdl").is_file():
        raise ValueError("Semantic model must already use TMDL format. Save the project with TMDL enabled.")
    if list((mdef/"tables").glob("*.tmdl")) or (mdef/"relationships.tmdl").exists():
        raise ValueError("Target model is not empty. Use a separate, blank Power BI Project.")
    other_model_items=[p for p in mdef.rglob("*.tmdl") if p.name not in ("database.tmdl","model.tmdl") and "cultures" not in p.parts]
    if other_model_items:
        raise ValueError(f"Nonblank model metadata: {other_model_items[0].name}. Use an empty project.")
    if list((rdef/"pages").rglob("visual.json")) or (rdef/"bookmarks").exists() or (rdef/"reportExtensions.json").exists():
        raise ValueError("Target report has visuals, bookmarks, or extensions. Use a new blank report.")
    pages=list((rdef/"pages").rglob("page.json"))
    if len(pages)>1:
        raise ValueError("Target report has multiple pages. Use a new blank report.")
    for page in pages:
        if read_json(page).get("filterConfig",{}).get("filters"):
            raise ValueError("Target report contains a page filter. Use a new blank report.")
    if read_json(rdef/"report.json").get("filterConfig",{}).get("filters"):
        raise ValueError("Target report contains a report filter. Use a new blank report.")
    model_text=(mdef/"model.tmdl").read_text(encoding="utf-8-sig")
    if re.search(r"^\s*ref table\b", model_text,re.M):
        raise ValueError("Target semantic model references tables. Use a blank project.")
    return pbip, report, model, rdef, mdef, model_text

def install(pbip, apply=False):
    pbip, report, model, rdef, mdef, model_text = inspect(pbip)
    print(f"Project: {pbip}\nReport: {report}\nSemantic model: {model}")
    print("Draft: 2 DirectQuery tables, 11 DAX measures, single active pickup relationship, two native report pages.")
    print("Will replace the blank report pages and add the draft table/relationship metadata; existing PBIP and report settings retained.")
    if not apply:
        print("Dry run only. Review powerbi/draft/ and rerun with --apply after closing Desktop.")
        return None
    # Back up the original project definitions before modifying them.
    stamp=dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup=pbip.parent/("TaxiDashboardBackup-"+stamp)
    backup.mkdir()
    shutil.copytree(rdef,backup/"ReportDefinition")
    shutil.copytree(mdef,backup/"ModelDefinition")
    try:
        shutil.rmtree(rdef/"pages")
        shutil.copytree(DRAFT/"report"/"pages", rdef/"pages")
        shutil.copytree(DRAFT/"model"/"tables",mdef/"tables",dirs_exist_ok=True)
        shutil.copy2(DRAFT/"model"/"relationships.tmdl",mdef/"relationships.tmdl")
        model_text=re.sub(r"(?m)^\s*annotation PBI_QueryOrder\s*=.*\n?","\n",model_text)
        lines=model_text.rstrip().splitlines()
        idx=next((i for i,s in enumerate(lines) if s.startswith("ref ")),len(lines))
        lines[idx:idx]=['\tannotation PBI_QueryOrder = ["FactTripsLive","DimZone"]','']
        # Refs are metadata order declarations; standalone TMDL table files hold table definitions.
        lines[idx+2:idx+2]=["ref table FactTripsLive","ref table DimZone",""]
        (mdef/"model.tmdl").write_text("\n".join(lines)+"\n",encoding="utf-8")
    except Exception:
        for current, saved in [(rdef,backup/"ReportDefinition"),(mdef,backup/"ModelDefinition")]:
            shutil.rmtree(current)
            shutil.copytree(saved,current)
        raise
    print(f"Draft applied. Rollback backup: {backup}")
    print("Reopen the .pbip in Desktop. Enter database credentials, import the theme, enable 5-second page refresh and validate. No publish performed.")
    return backup

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project",type=Path,help="Path to Desktop-saved blank .pbip")
    parser.add_argument("--apply",action="store_true",help="Explicitly apply reviewed drafts to the blank project (backed up first).")
    args=parser.parse_args()
    try:install(args.project,args.apply)
    except (ValueError,OSError,KeyError,json.JSONDecodeError) as e:
        print(f"Not applied: {e}",file=sys.stderr)
        return 1
    return 0
if __name__=="__main__":raise SystemExit(main())
