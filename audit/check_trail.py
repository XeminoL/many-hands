import json
import subprocess
import unittest
from pathlib import Path

import numpy as np

from books.measured import use_measured_work
from books.world import read_reach, read_world

WALKER = Path(__file__).parent / "walk.js"
WALKS = 400
DEEPEST = 5
CHOICES = 12
CLOSE = 1e-4


class Trail(unittest.TestCase):
    def test_the_page_walks_back_like_the_books(self):
        world = read_world()
        reach = read_reach(world)
        world, _ = use_measured_work(world)
        behind = world.hours @ reach
        pick = np.random.default_rng(1)
        busy = np.flatnonzero(world.output > 1)
        starts = [
            {"node": int(pick.choice(busy)), "turns": pick.integers(0, CHOICES, pick.integers(0, DEEPEST + 1)).tolist()}
            for _ in range(WALKS)
        ]
        answer = subprocess.run(["node", str(WALKER)], input=json.dumps(starts), capture_output=True, text=True, check=True)
        for start, walked in zip(starts, json.loads(answer.stdout)):
            node, spent = start["node"], 1.0
            for turn in start["turns"]:
                supplier = np.argsort(-world.recipe[:, node] * behind)[turn]
                spent *= world.recipe[supplier, node]
                node = supplier
            whole = spent * behind[node]
            listed = np.sort(world.recipe[:, node] * behind)[::-1][:CHOICES].sum() * spent
            here = spent * world.hours[node]
            self.assertEqual(walked["node"], node)
            self.assertLessEqual(abs(walked["hours"] - whole), CLOSE * whole)
            self.assertLessEqual(abs(walked["here"] - here), CLOSE * whole)
            self.assertLessEqual(abs(sum(walked["next"]) - listed), CLOSE * whole)
            self.assertLessEqual(abs(walked["here"] + sum(walked["next"]) + walked["unlisted"] - whole), CLOSE * whole)


if __name__ == "__main__":
    unittest.main()