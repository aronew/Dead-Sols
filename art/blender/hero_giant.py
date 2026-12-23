"""Her with the giant sword. Its picture is laid in afterwards (art/weapons/lay.py); here is only what her fists close round."""
import hero

GRIP = 0.23                                            # from the front fist to the back one
D = dict(hero.D, blade=2.05, apart=(), exact=(), second=(-GRIP, 0.0), plates={"giant": ["weapon", "NF?"]})


def build():
    return hero.build_with(D, [["weapon", (-0.33, 0), (0.10, 0)]])
