"""Kiểm thử độc lập, không dự đoán trên tập Test."""
import os
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")
import unittest
from itertools import combinations
import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score, silhouette_score
from threadpoolctl import threadpool_limits
from src.data import load_data, split_data, FEATURES, OUT
from src.train import make_model, safe_silhouette


class Day1Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = load_data()
        cls.tr, cls.va, cls.te = split_data(cls.df)

    def test_disjoint_and_complete(self):
        ids = [set(part.index) for part in (self.tr, self.va, self.te)]
        self.assertEqual(list(map(len, ids)), [308, 66, 66])
        self.assertEqual(set.union(*ids), set(self.df.index))
        self.assertTrue(all(a.isdisjoint(b) for a,b in combinations(ids, 2)))
        manifest = pd.read_csv(OUT / "split.csv")
        for name, expected in zip(["train","validation","test"], ids):
            self.assertEqual(set(manifest.loc[manifest.split == name,"row_id"]), expected)

    def test_scaler_train_only(self):
        x = self.tr[FEATURES]
        with threadpool_limits(limits=1):
            m = make_model("log_scale", 2, 10, 0).fit(x)
            scaler = m.named_steps["scale"]
            self.assertEqual(scaler.n_samples_seen_, 308)
            self.assertEqual(m.named_steps["km"].n_features_in_, 6)
            np.testing.assert_allclose(scaler.mean_, np.log1p(x).mean(axis=0))
            np.testing.assert_allclose(scaler.var_, np.log1p(x).var(ddof=0))
            m.predict(self.va[FEATURES] * 1000)
            np.testing.assert_allclose(scaler.mean_, np.log1p(x).mean(axis=0))

    def test_grid(self):
        runs = pd.read_csv(OUT / "runs.csv")
        self.assertEqual(len(runs), 420)
        self.assertEqual(set(runs.k), set(range(2, 9)))
        self.assertEqual(set(runs.n_init), {1, 10, 20})
        self.assertFalse(runs.duplicated(["mode", "k", "n_init", "seed"]).any())
        self.assertTrue((runs.groupby(["mode", "k", "n_init"]).size()==10).all())
        self.assertTrue((runs.inertia_train>0).all())
        self.assertTrue(runs.sil_ref.between(-1, 1).all())
        self.assertTrue(np.isnan(safe_silhouette([[1],[2]], [1,1])))

    def test_reproduce_validation(self):
        labels = pd.read_csv(OUT / "validation_labels.csv")
        self.assertEqual(list(labels.columns[4:]), [f"row_{i}" for i in self.va.index])
        rows = labels.query("mode=='log_scale' and k==2 and n_init==10")
        with threadpool_limits(limits=1):
            m = make_model("log_scale", 2, 10, 0).fit(self.tr[FEATURES])
            y = m.predict(self.va[FEATURES])
            self.assertEqual(adjusted_rand_score(y, rows.iloc[0, 4:].astype(int)), 1.)
            s = silhouette_score(m[:-1].transform(self.va[FEATURES]), y)
        ref = pd.read_csv(OUT / "runs.csv").query("mode=='log_scale' and k==2 and n_init==10 and seed==0")
        self.assertAlmostEqual(s, ref.sil_val.iloc[0], places=8)

    def test_ari(self):
        pairs = pd.read_csv(OUT / "ari_pairs.csv")
        self.assertEqual(len(pairs), 42*45)
        self.assertTrue((pairs.seed_a < pairs.seed_b).all())
        self.assertTrue((pairs.groupby(["mode","k","n_init"]).size() == 45).all())
        self.assertTrue(pairs.ari.between(-1, 1).all())
        self.assertEqual(adjusted_rand_score([0,0,1], [1,1,0]), 1.)


if __name__ == "__main__":
    unittest.main()
