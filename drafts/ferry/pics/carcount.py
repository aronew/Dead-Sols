import sys, os
sys.path.insert(0, '/tmp/claude-0/s/214224207069/scratchpad/sw/ferry/art/blender')
import cars, place_kit
from place_kit import Place
S = Place("x", seed=1, palette="station")
tri = lambda p, a: sum(len(f) - 2 for f in p.f[a:])
def spy(name):
    old = getattr(cars.Car, name)
    def f(self, *a, **k):
        n = len(self.p.f); r = old(self, *a, **k)
        cost[name] = cost.get(name, 0) + tri(self.p, n); return r
    setattr(cars.Car, name, f)
cost = {}
for n in ("body", "wheels", "cabin", "glaze", "seats", "lid", "bumper", "handle", "plate", "wipers", "ground", "seam"):
    if hasattr(cars.Car, n): spy(n)
with S.part("car") as p:
    at_ = cars.along(57.45, -1.18, -0.26, 2.1, 1)
    with cars.Car(p, at_, 2.1, "hall_cream", "rnt") as c:
        cars.saloon(c, -2.15, 2.35, -0.95, 0.55, 1.62)
    print("all", tri(p, 0)); print(cost)
