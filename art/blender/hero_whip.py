"""Her with the whip sword. Only handle and winch are in the drawing; the plates of the blade run on a cable, and the game draws
them (game/src/arms/chain.gd): shut into a sword when she runs, let out into a whip when she stands or strikes."""
import hero

GRIP = 0.15                                            # from the front fist to the back one
D = dict(hero.D, blade=0.383, apart=(), exact=(), second=(-GRIP, 0.0), points={"hub": ["weapon", 0, 0.288, 0], "crank": ["weapon", 0, 0.383, -0.157]},
         plates={"whip": ["weapon", "NF?"]})


def build():
    return hero.build_with(D, [["weapon", (-0.15, 0), (0.38, 0)]])
