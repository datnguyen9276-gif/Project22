"""Kiểm tra đối chứng bằng dữ liệu huấn luyện và xác thực, không gán lại Test."""
import json
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from fastapi.testclient import TestClient
from scipy.spatial.distance import cdist
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score

from app.main import app
from src.comparison import METHODS, SNAPSHOT, align, fit_pair, score_table
from src.data import FEATURES, OUT
from src.finalize import parts
from src.segment import FILE, digest, read_bundle


class TestComparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        cls.model = read_bundle()
        train, val, _ = parts()
        cls.frames = {"train":train[FEATURES], "validation":val[FEATURES]}
        cls.z = {p:cls.model["pipeline"][:-1].transform(f) for p,f in cls.frames.items()}

    def test_only_designated_rows(self):
        d = self.data
        self.assertEqual(set(d["points"]), set(self.frames))
        self.assertEqual(d["features"], FEATURES)
        self.assertEqual(d["model_sha"], digest(FILE))
        self.assertEqual([m["method"] for m in d["methods"]], list(METHODS))
        df = pd.read_csv(OUT/"comparison_labels.csv")
        self.assertEqual(df.row_id.nunique(), 374)
        self.assertEqual(len(df), 374)
        for name, frame in self.frames.items():
            points = np.array(d["points"][name])
            np.testing.assert_array_equal(points[:,0], frame.index)
            np.testing.assert_allclose(points[:,1:], self.model["pca"].transform(self.z[name]), atol=1e-7)
            for m in d["methods"]:
                np.testing.assert_array_equal(df.loc[df.split == name, m["method"]], m[name]["labels"])

    def test_assignments_and_ward_extension(self):
        km = self.model["pipeline"]
        a, b = self.frames["train"], self.frames["validation"]
        y = km.predict(a)
        for i, method in enumerate(METHODS):
            if method == "kmeans":
                t, u = y, km.predict(b)
            else:
                t, u, _ = fit_pair(method, self.z["train"], self.z["validation"])
                if method == "ward":
                    centers = [self.z["train"][t==j].mean(axis=0) for j in range(2)]
                    np.testing.assert_array_equal(u, cdist(self.z["validation"], centers).argmin(axis=1))
                t,u = align(y,t,u)
            m = self.data["methods"][i]
            np.testing.assert_array_equal(t, m["train"]["labels"])
            np.testing.assert_array_equal(u, m["validation"]["labels"])
            self.assertEqual(m["validation"]["changed"], int(np.sum(u != km.predict(b))))

    def test_metrics_and_counts(self):
        pd.testing.assert_frame_equal(score_table(self.data),pd.read_csv(OUT/"comparison_scores.csv"),
                                      check_exact=False,atol=1e-9)
        for m in self.data["methods"]:
            for p,x in self.z.items():
                r = m[p]
                y = np.array(r["labels"])
                counts = np.bincount(y)
                self.assertEqual(r["sizes"],counts.tolist())
                self.assertAlmostEqual(r["ratio"],counts.max()/counts.min())
                self.assertAlmostEqual(r["minority"],counts.min()/len(y))
                self.assertAlmostEqual(r["sil"],silhouette_score(x,y))
                self.assertAlmostEqual(r["db"],davies_bouldin_score(x,y))
                self.assertAlmostEqual(r["ch"],calinski_harabasz_score(x,y))

    def test_stability_pairs(self):
        pairs = pd.read_csv(OUT/"comparison_stability.csv")
        self.assertEqual(len(pairs),225)
        self.assertEqual(self.data["sub_n"],277)
        for m in self.data["methods"]:
            for mode, summary in m["stability"].items():
                rows = pairs[(pairs.method==m["method"]) & (pairs.variation==mode)]
                if (m["method"], mode) == ("ward","init"):
                    self.assertIsNone(summary)
                    self.assertTrue(rows.empty)
                else:
                    self.assertEqual(len(rows[["a","b"]].drop_duplicates()),45)
                    self.assertTrue((rows.a<rows.b).all())
                    self.assertTrue(rows.ari.between(-1,1).all())
                    self.assertAlmostEqual(summary["mean"],rows.ari.mean())
                    self.assertAlmostEqual(summary["low"],rows.ari.min())
                    self.assertAlmostEqual(summary["high"],rows.ari.max())

    def test_hierarchy_and_correlation(self):
        tree = self.data["ward"]
        self.assertLess(tree["previous"],tree["cut"])
        self.assertLess(tree["cut"],tree["last"])
        self.assertEqual(len(tree["leaves"]),12)
        self.assertEqual(len(tree["x"]),11)
        self.assertEqual(sum(max(y)>tree["cut"] for y in tree["y"]),1)
        self.assertEqual([sum(l["n"] for l in tree["leaves"] if l["label"]==i) for i in (0,1)],
                         self.data["methods"][1]["train"]["sizes"])
        np.testing.assert_allclose(self.frames["train"].corr(),self.data["corr"],atol=1e-10)

    def test_web_uses_snapshot(self):
        with TestClient(app) as client, patch("src.comparison.compare",side_effect=AssertionError):
            self.assertIn("comparison.js", client.get("/").text)
            for file in ("comparison.css","comparison.js"):
                self.assertEqual(client.get("/static/"+file).status_code,200)
            self.assertEqual(client.get("/static/comparison.json").json(), self.data)
