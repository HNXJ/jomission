import json
import sys

import numpy as np

s = json.load(open(sys.argv[1]))
units = s["units"]
for arm, v in s["arms"].items():
    D = np.array([ps["D"] for ps in v["per_seed"]])  # seeds x units
    a = np.array([ps["a"] for ps in v["per_seed"]])
    print(arm, "n", D.shape[0],
          "D mean", np.round(D.mean(0), 3).tolist(), "D SD", np.round(D.std(0, ddof=1), 3).tolist(),
          "a SD", np.round(a.std(0, ddof=1), 3).tolist())
