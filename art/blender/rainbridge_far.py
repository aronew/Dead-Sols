"""Everything across the river behind the rain bridge: two wooded hills, and between them the valley the river comes from, with the moon in it.
The middle arch of the bridge (x 44 to 54) looks up that valley, so the moon stands in it, and in the water it stands upside down between the piers.
In the air none of the far windows burns. rainbridge.py calls far(S). The tools are those of village_far.py.
"""
from village_far import forest, moon, row
from village_kit import V

MOON = (49.0, 19.3, 84.0, 5.6)


def far(S):
    h = V + "hill_"
    forest(S, "farthest woods", 90, [(-120, 26), (-90, 31), (-60, 34), (-40, 30), (-20, 25), (0, 20), (18, 15), (32, 11), (44, 8.5), (56, 8), (68, 10.5), (84, 16), (104, 23), (126, 30), (150, 33), (200, 30)], h + "d", 3.2, 4, (-70, 168), clumps=.10, n=5)
    forest(S, "left woods", 74, [(-110, 30), (-80, 35), (-60, 33), (-40, 36), (-22, 34), (-6, 29), (8, 27), (18, 21), (27, 14), (34, 8), (40, 3), (44, -2)], h + "c", 2.6, 1, (-62, 44), clumps=.35, n=7)
    forest(S, "right woods", 74, [(54, -2), (59, 3), (65, 9), (73, 14), (82, 21), (92, 24), (104, 30), (118, 33), (134, 30), (150, 34), (170, 33)], h + "c", 2.6, 9, (54, 158), clumps=.3, n=7)
    forest(S, "near left woods", 63, [(-90, 20), (-66, 27), (-48, 24), (-30, 25), (-14, 20), (0, 21), (12, 14.5), (21, 11), (29, 6), (36, 1), (39, -2)], h + "a", 2.1, 2, (-56, 39), clumps=.5, n=7)
    forest(S, "near right woods", 63, [(60, -2), (64, 2), (71, 7), (80, 10), (90, 17), (101, 18), (114, 23), (130, 21), (146, 26), (164, 24)], h + "a", 2.1, 7, (60, 152), clumps=.5, n=7)
    S.clouds(112, -90, 190, 2, 78, V + "cloud_a", 1.0, 3)
    x, z, y, r = MOON
    moon(S, x, z, y, r)
    row(S, "left bank", -13, 40.0, 53.5, 5, .50); row(S, "left bank, behind", 14, 38, 58.5, 6, .64, 1.35, True)
    row(S, "right bank", 57.5, 112, 53.5, 8, .48); row(S, "right bank, behind", 60, 86, 58.5, 9, .62, 1.3, True)
    with S.part("dull lanterns on the far bank", fog=.16, line=0, sun=0, cast=0) as p:      # nobody has taken them in, on either side of the valley
        for x, z in ((3.0, 7.2), (21.5, 5.4), (33.6, 6.3), (38.7, 4.6), (59.8, 5.2), (66.4, 7.0), (74.2, 5.0), (90.5, 6.4)):
            p.mark([(x - .30, z - .8), (x + .30, z - .8), (x + .44, z - .4), (x + .44, z + .4), (x + .30, z + .8), (x - .30, z + .8), (x - .44, z + .4), (x - .44, z - .4)], 51.0, V + "lan_hot")
            p.mark([(x - .20, z - .5), (x + .20, z - .5), (x + .20, z + .2), (x - .20, z + .2)], 51.0, V + "lan_core", .1)
            p.mark([(x - .07, z - 1.5), (x + .07, z - 1.5), (x + .07, z - .8), (x - .07, z - .8)], 51.0, V + "lan_hot", .1)
    f = V + "fog_"
    S.mist(86, -2, 11, f + "d", .75, seed=3); S.mist(72, -2, 9, f + "e", .75, seed=5); S.mist(59, -2.6, 7, f + "a", .9, seed=8, cut=.3)
    S.mist(49.6, -2.8, 2.6, f + "a", .95, -60, 160, 13, .18); S.mist(48.8, -2.6, .7, f + "b", .60, -60, 160, 17, .3)
    S.mist(36, -2.6, 1.3, f + "f", .80, -40, 140, 11, .2); S.mist(29, -2.3, -.2, f + "b", .72, seed=12, cut=.25)
