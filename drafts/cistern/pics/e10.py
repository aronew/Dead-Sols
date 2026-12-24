import sys; sys.path.insert(0, 'pics')
from ed import Ed
c = Ed('pics/colours.py')
c.rep('''"#454e45", "#171a16"], "kind": "painted"}''', '''"#454e45", "#171a16"], "night": ["#606b5c", "#394640", "#27322e"], "kind": "painted"}''')
c.rep('''"#3a5042", "#161d18"], "kind": "painted"}''', '''"#3a5042", "#161d18"], "night": ["#46654f", "#2d4437", "#22362c"], "kind": "painted"}''')
c.rep('''"cistern_moss": {"rain": ["#8cb563", "#5b844b", "#416140", "#18221a"]}''', '''"cistern_moss": {"rain": ["#8cb563", "#5b844b", "#416140", "#18221a"], "night": ["#7f9c57", "#48663f", "#304b34"]}''')
c.rep('''"cistern_moss_b": {"rain": ["#5f8f56", "#436b45", "#31503a", "#18221a"]}''', '''"cistern_moss_b": {"rain": ["#5f8f56", "#436b45", "#31503a", "#18221a"], "night": ["#587d4a", "#36553a", "#274130"]}''')
c.save()
