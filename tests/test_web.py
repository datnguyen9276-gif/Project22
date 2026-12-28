"""Kiểm tra tích hợp website với mô hình đã lưu, không đánh giá lại Test."""
import json
import unittest
from unittest.mock import patch
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient
from app.main import app,SAMPLE
from src.data import FEATURES, ROOT


class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client=TestClient(app).__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None,None,None)

    def test_home(self):
        self.assertIn("Segma",self.client.get("/").text)
        for f in ("style.css","fonts.css","main.js","charts.js","logo.svg","market.svg"):
            self.assertEqual(self.client.get("/static/"+f).status_code,200)
        self.assertEqual(self.client.get("/models/segment.joblib").status_code,404)

    def test_analytics(self):
        with patch("sklearn.cluster.KMeans.fit",side_effect=AssertionError("Unexpected fit")):
            d=self.client.get("/api/dashboard").json()
        self.assertEqual(list(map(len,d["samples"].values())),[308,66,66])
        self.assertEqual(len({p[0] for data in d["samples"].values() for p in data}),440)
        self.assertEqual(len(d["metrics"]),42)
        for k in range(2,9):
            exp=d["experiments"][str(k)]
            self.assertEqual(len(exp["centers"]),k)
            self.assertEqual(len(exp["profiles"]),k)
            self.assertEqual(len(exp["labels"]),308)
            for p in exp["profiles"]:
                self.assertEqual(p["n"],sum(v==p["id"] for v in exp["labels"].values()))
                self.assertEqual(sum(p["channel"]),p["n"])
                self.assertEqual(sum(p["region"]),p["n"])
                self.assertEqual(len(p["median"]),6)

    def test_projection(self):
        model=app.state.model
        data=pd.DataFrame([SAMPLE],columns=FEATURES)
        z=model["pipeline"][:-1].transform(data)
        xy=model["pca"].transform(z)[0]
        pred=self.client.post("/api/segment",json=SAMPLE).json()
        np.testing.assert_allclose(pred["pca"],xy,atol=1e-6)
        self.assertEqual(pred["cluster"],int(model["pipeline"].predict(data)[0]))

    def test_examples(self):
        d=self.client.get("/api/dashboard").json()
        self.assertEqual(d["examples"],json.loads((ROOT/"app/examples.json").read_text(encoding="utf-8")))
        for record in d["examples"].values():
            actual=self.client.post("/api/segment",json=record)
            self.assertEqual(actual.status_code,200)
            self.assertEqual(len(actual.json()["pca"]),2)


    def test_distances_and_percentages(self):
        snapshot = self.client.get("/api/dashboard").json()
        self.assertEqual(len(snapshot["distances"]), 440)
        for n, exp in snapshot["experiments"].items():
            for row_id, label in exp["labels"].items():
                distances = exp["distances"][row_id]
                self.assertEqual(len(distances), int(n))
                self.assertEqual(label, int(np.argmin(distances)))
                if int(n) == 2:
                    np.testing.assert_allclose(distances, snapshot["distances"][row_id], atol=2e-6)
            for profile in exp["profiles"]:
                self.assertAlmostEqual(sum(profile["share"]), 1)

    def test_steps_and_status(self):
        snapshot = self.client.get("/api/dashboard").json()
        statuses = dict(tap_hoa="typical", do_tuoi="typical",
                        gan_ranh_gioi="boundary", xa_tam="review")
        for name, values in snapshot["examples"].items():
            prediction = self.client.post("/api/segment", json=values).json()
            self.assertEqual(prediction["status"], statuses[name])
            c = prediction["calculation"]
            y = np.log1p([values[f] for f in FEATURES])
            z = (y - c["mean"]) / c["std"]
            np.testing.assert_allclose(c["log_value"], y)
            np.testing.assert_allclose(c["standardized"], z)
            squares = (z - np.asarray(c["centers"])) ** 2
            np.testing.assert_allclose(c["squared_terms"], squares)
            dist = np.sqrt(squares.sum(axis=1))
            self.assertEqual(prediction["cluster"], int(dist.argmin()))
            np.testing.assert_allclose(sorted(dist), [prediction["distance"],
                                       prediction["second_distance"]], atol=1e-6)
            if statuses[name] != "typical":
                self.assertTrue(prediction["warnings"])
                self.assertNotIn("Ưu tiên", prediction["profile"]["interpretation"])

    def test_scale_demo(self):
        snapshot = self.client.get("/api/dashboard").json()
        centers = np.asarray(snapshot["shareExperiment"]["centers"])
        x = np.asarray([SAMPLE[f] for f in FEATURES])
        np.testing.assert_allclose(centers.sum(axis=1), 1)
        def closest(v):
            return np.linalg.norm(centers - v / v.sum(), axis=1).argmin()
        self.assertEqual(closest(x), closest(x/4))
        self.assertEqual(sum(snapshot["shareExperiment"]["sizes"]), 308)
        clusters = [self.client.post("/api/segment", json={k:v/factor for k,v in SAMPLE.items()}).json()["cluster"]
                    for factor in (1,4)]
        self.assertEqual(clusters, [0, 1])

