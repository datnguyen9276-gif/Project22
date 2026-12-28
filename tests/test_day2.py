"""Chỉ dùng Train, mẫu giả lập và các phép so trên tệp báo cáo đã lưu."""
import json
import unittest
from unittest.mock import patch
import numpy as np
from fastapi.testclient import TestClient
from sklearn.cluster import KMeans
from app.main import app, SAMPLE
from src.data import FEATURES, ROOT, OUT, split_data, load_data
from src.segment import read_bundle, digest, FILE


class TrainingChecks(unittest.TestCase):
    def test_profile_and_pca(self):
        b = read_bundle()
        x = split_data(load_data())[0][FEATURES]
        model = b["pipeline"]
        self.assertEqual(model["scale"].n_samples_seen_, 308)
        self.assertEqual(b["pca"].n_samples_, 308)
        self.assertEqual(model["km"].n_features_in_, 6)
        np.testing.assert_allclose(model["scale"].mean_,np.log1p(x).mean())
        y = model.predict(x)
        d = model.transform(x).min(axis=1)
        for cid,p in b["profiles"].items():
            self.assertEqual(p["median"], x[y==cid].median().to_dict())
            self.assertAlmostEqual(p["far_threshold"],np.quantile(d[y==cid],.95))
            self.assertEqual(p["count"], sum(p["channel_counts"].values()))
            self.assertEqual(p["count"], sum(p["region_counts"].values()))

    def test_report_matches_model(self):
        result=json.loads((OUT/"test_final.json").read_text(encoding="utf-8"))
        self.assertEqual(result["model_sha256"],digest(FILE))
        self.assertEqual(result["samples"],66)
        self.assertTrue(all(sum(x["sizes"])==66 for x in result["comparisons"]))


class ApiChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client=TestClient(app).__enter__()
        cls.demo=json.loads((ROOT/"app/examples.json").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None,None,None)

    def post(self,payload):
        return self.client.post("/api/segment",json=payload)

    def test_health_and_schema(self):
        self.assertEqual(self.client.get("/health").json()["status"],"ok")
        self.assertEqual(self.client.get("/api/model").json()["features"],FEATURES)
        self.assertIn("/api/segment",self.client.get("/openapi.json").json()["paths"])
        self.assertEqual(self.client.get("/api/segment").status_code,405)

    def test_known_inputs(self):
        for name,cid in [("tap_hoa",0),("do_tuoi",1)]:
            payload=self.demo[name]
            res=self.post(dict(reversed(list(payload.items()))))
            self.assertEqual(res.status_code,200)
            got=res.json()
            self.assertEqual(got["cluster"],cid)
            self.assertFalse(got["warnings"])
            self.assertEqual(set(got["profile"]["median"]),set(FEATURES))
            self.assertLess(got["distance"],got["second_distance"])

    def test_warnings(self):
        near=self.post(self.demo["gan_ranh_gioi"]).json()
        self.assertTrue(near["near_boundary"])
        self.assertFalse(near["far_from_center"])
        out=self.post(self.demo["xa_tam"]).json()
        self.assertTrue(out["far_from_center"])
        self.assertIn("Milk",out["outside_train"])
        self.assertGreaterEqual(len(out["warnings"]),2)

    def test_invalid(self):
        for value in [-3, True, "5", None, [], {}]:
            with self.subTest(value=value):
                res=self.post({**SAMPLE,"Milk":value})
                self.assertEqual(res.status_code,422)
                self.assertEqual(res.json()["detail"][0]["field"],"Milk")
        for payload in [{},{**SAMPLE,"Region":1},{**SAMPLE,"Channel":1},dict.fromkeys(FEATURES,0)]:
            self.assertEqual(self.post(payload).status_code,422)

    def test_media_and_malformed(self):
        url="/api/segment"
        self.assertEqual(self.client.post(url,content="{}",headers={"content-type":"text/plain"}).status_code,415)
        self.assertEqual(self.client.post(url,content="{",headers={"content-type":"application/json"}).status_code,400)
        bad=json.dumps(SAMPLE).replace("5300","1e999")
        self.assertEqual(self.client.post(url,content=bad,headers={"content-type":"application/json"}).status_code,422)

    def test_no_fit_and_no_reload(self):
        with patch.object(KMeans,"fit",side_effect=AssertionError("fit trong request")), \
             patch("joblib.load",side_effect=AssertionError("nạp lại model")):
            self.assertEqual(self.post(SAMPLE).json(),self.post(SAMPLE).json())
