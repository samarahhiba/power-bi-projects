"""Local structural checks, not Power BI engine/rendering validation."""
import json, re, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"powerbi"))
from apply_dashboard import install

class TestDashboard(unittest.TestCase):
    def test_draft_integrity(self):
        base=ROOT/"powerbi/draft"
        model=base/"model/tables"
        allowed={}
        for f in model.glob("*.tmdl"):
            txt=f.read_text()
            self.assertIn("mode: directQuery",txt)
            cols=re.findall(r"^\tcolumn (.+)$",txt,re.M)
            measures=re.findall(r"^\tmeasure (?:'([^']+)'|(\w+)) =",txt,re.M)
            allowed[f.stem]={"Column":set(cols),"Measure":{a or b for a,b in measures}}
        meta=json.loads((base/"report/pages/pages.json").read_text())
        self.assertEqual(len(meta["pageOrder"]),2)
        self.assertEqual(len(allowed["FactTripsLive"]["Measure"]),11)
        for key in meta["pageOrder"]:
            folder=base/"report/pages"/key
            page=json.loads((folder/"page.json").read_text())
            bounds=[]
            ids=set()
            for vf in folder.glob("visuals/*/visual.json"):
                v=json.loads(vf.read_text())
                self.assertEqual(v["name"],vf.parent.name)
                ids.add(v["name"])
                p=v["position"]; box=(p["x"],p["y"],p["x"]+p["width"],p["y"]+p["height"])
                self.assertTrue(0<=box[0]<box[2]<=page["width"])
                self.assertTrue(0<=box[1]<box[3]<=page["height"])
                self.assertFalse(any(box[0]<b[2] and b[0]<box[2] and box[1]<b[3] and b[1]<box[3] for b in bounds))
                bounds.append(box)
                def visit(o):
                    if isinstance(o,dict):
                        for k,val in o.items():
                            if k in ["Column","Measure"] and isinstance(val,dict):
                                sr=val.get("Expression",{}).get("SourceRef",{})
                                if "Entity" in sr:self.assertIn(val["Property"],allowed[sr["Entity"]][k])
                                elif "Source" in sr:self.assertIn(val["Property"],set().union(*(a[k] for a in allowed.values())))
                            visit(val)
                    elif isinstance(o,list):
                        for a in o:visit(a)
                visit(v)
            self.assertGreaterEqual(len(ids),10)
            for interaction in page["visualInteractions"]:
                self.assertIn(interaction["source"],ids);self.assertIn(interaction["target"],ids)
    def test_install_and_backup_and_refusal(self):
        # Fabricated directory fixture for the installer only; never a deliverable PBIP.
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            pbip=root/"test.pbip"
            pbip.write_text(json.dumps({"artifacts":[{"report":{"path":"test.Report"}}]}))
            report=root/"test.Report"; model=root/"test.SemanticModel"
            (report/"definition/pages/page").mkdir(parents=True)
            (report/"definition.pbir").write_text(json.dumps({"datasetReference":{"byPath":{"path":"../test.SemanticModel"}}}))
            (report/"definition/report.json").write_text("{}")
            (report/"definition/pages/page/page.json").write_text("{}")
            (model/"definition").mkdir(parents=True)
            (model/"definition/database.tmdl").write_text("database\n")
            (model/"definition/model.tmdl").write_text("model Model\n\tculture: en-US\n\tannotation PBI_QueryOrder = []\n\nref cultureInfo en-US\n")
            self.assertIsNone(install(pbip))
            self.assertTrue((report/"definition/pages/page/page.json").exists())
            backup=install(pbip,True)
            self.assertTrue((backup/"ReportDefinition/pages/page/page.json").exists())
            self.assertTrue((model/"definition/tables/FactTripsLive.tmdl").exists())
            self.assertIn("ref table DimZone",(model/"definition/model.tmdl").read_text())
            self.assertEqual(len(list((report/"definition/pages").glob("*/page.json"))),2)
            with self.assertRaises(ValueError):install(pbip,True)
if __name__=="__main__":unittest.main()
