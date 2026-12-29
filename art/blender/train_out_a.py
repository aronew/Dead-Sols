"""Outside the moving train, first strip: inns and flats on the canal. See train_city.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from train_city import City, sag

C = City("train_out_a", 9)
S = C.S
C.house(0.8, 9.6, 12.4, "plaster"); C.house(18.8, 8.4, 6.6, "brick", kind="plain"); C.house(27.8, 9.8, 10.2, "wall"); C.house(45.4, 10.4, 13.9, "plaster", kind="office")
C.shop(0.9, 9.4, ("banner", "cloth"), lamps=5); C.shop(18.9, 8.2, ("cloth_b", "cloth")); C.shop(27.9, 9.6, ("cloth_c", "cloth"), lamps=4); C.shop(45.5, 10.2, ("navy", "cloth"))
C.sign("ラーメン", 11.35, 13.0, 1.25, "neon_a"); C.sign("ホテル", 44.4, 13.2, 1.45, "neon_b")
C.roofs(("tank", 23.6, 6.9), ("hut", 33.6, 10.6), ("mast", 4.6, 12.8), ("mast", 53.0, 14.3), ("tank", 30.4, 10.5))
C.washing(19.6, 22.0, 7.0); C.washing(5.8, 9.8, 12.8)
C.trees((13.2, 1.7, 1.5), (16.0, 1.5, 1.3), (39.6, 1.8, 1.6), (42.0, 1.4, 1.2), (58.0, 1.7, 1.4))
C.far((11.0, 9.0, 21.0, 33, "wall"), (36.5, 8.0, 17.0, 34, "plaster"), (52.0, 9.0, 24.0, 40, "wall"), (22.5, 12.0, 25.0, 48, "plaster"))
with S.part("wires over the street", fog=0.12, line=0.55, cast=0) as p:
    sag(p, (10.4, 17.4, 9.0), (18.8, 17.4, 6.2), 0.8); sag(p, (37.6, 17.4, 8.6), (45.4, 17.4, 9.6), 0.9)

if __name__ == "__main__":
    C.save()
