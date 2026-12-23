"""Her with the motor sword. Its picture is laid in afterwards (art/weapons/lay.py); here is only what her fists close round: the
throttle at its end and, far ahead of it, the bar of the handle above the blade."""
import hero

D = dict(hero.D, blade=1.67, apart=(), exact=(), second=(0.70, 0.284), long=1.42,
         points={"pipe": ["weapon", 0, 0.13, -0.29], "nose": ["weapon", 0, 1.55, 0.02]}, plates={"motor": ["weapon", "NF?"]})


def build():
    return hero.build_with(D, [["weapon", (-0.14, 0), (0.17, 0)], ["weapon", (0.60, 0.322), (0.84, 0.228)]])
