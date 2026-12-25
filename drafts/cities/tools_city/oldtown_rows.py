from rows import put
N, B = "Lamps", "Last light"
light = lambda n, b=None: {N: [n], B: [b or n]}
two = lambda n, b: {N: n.split(), B: b.split()}
rows = {
 "a": two("#4d586f #414c62 #384357 #2b3443", "#725f7e #62506e #594864 #453750"), "a_dark": two("#424e63 #394457 #394457 #2b3443", "#645270 #574661 #574661 #453750"),
 "a_rib": two("#465167 #3b475b #3b475b #2b3443", "#6a5876 #5c4b68 #5c4b68 #453750"), "a_roof": two("#5b667d #4d586f #4d586f #2b3443", "#94748a #725f7e #725f7e #453750"),
 "t": two("#474e65 #3b465d #374056 #2f384c", "#6f5d80 #604f71 #584868 #4a3b5a"), "t_dark": two("#3a4359 #343d51 #343d51 #2f384c", "#625273 #554666 #554666 #4a3b5a"),
 "t_rib": two("#3f4960 #374258 #374258 #2f384c", "#675679 #59496b #59496b #4a3b5a"), "t_roof": two("#565e76 #474e65 #474e65 #2f384c", "#8f718c #6f5d80 #6f5d80 #4a3b5a"),
 "road": two("#424e64 #384459 #303b4e #28313f", "#6b5977 #5c4b68 #52425d #453750"), "road_dark": two("#39455a #313c50 #2c3647 #28313f", "#5e4d69 #524260 #4b3c56 #453750"), "road_roof": two("#525d75 #424e64 #424e64 #28313f", "#8d6f86 #6b5977 #6b5977 #453750"),
 "c": two("#565973 #4d506a #494c65 #42455f", "#7f6486 #735a7b #6e5575 #624c6a"), "c_dark": two("#4e516b #474a63 #474a63 #42455f", "#745b7c #6a5272 #6a5272 #624c6a"),
 "d": two("#74668a #6c5f82 #6c5f82 #665a7c", "#94718f #8b6987 #8b6987 #82627e"), "d_dark": two("#6c5f82 #665a7c #665a7c #665a7c", "#8b6987 #82627e #82627e #82627e"),
 "peach": light("#f3b796", "#ffc8a0"), "peach_b": light("#c4937f", "#dfa78e"), "amber": light("#f4d3a2", "#ffdfa6"), "amber_b": light("#d3b18e", "#ecc597"), "cream": light("#ece0b9", "#ffeac4"), "cream_b": light("#beb79f", "#dcc8ae"),
 "green": light("#a3d8ac", "#b9dcb4"), "green_b": light("#7fae97", "#9fb99f"), "violet": light("#bfa3dc", "#d2b0dc"), "violet_b": light("#9584b4", "#b294b8"),
 "screen": light("#98799f", "#b88aa4"), "screen_b": light("#c5a0c4", "#dcaec0"), "pink": light("#ba87a9", "#cf93a6"), "pink_b": light("#deafc6", "#eebbc4"),
 **{"mist_" + k: {N: [n + a], B: [b + a]} for k, a, n, b in zip("abcdef", ("58", "49", "39", "29", "19", "0c"), ("#8f95ba",) * 2 + ("#9196bb",) * 4,
        ("#ebae91", "#ebae91", "#e8ac98", "#e3a9a4", "#e3a9a4", "#e3a9a4"))},   # the two lowest have the colour of the sky at the foot: no bands between the houses
}
kinds = {**{k: "light" for k in rows if k.split("_")[0] in ("peach", "amber", "cream", "green", "violet", "screen", "pink")}, **{k: "clear" for k in rows if k.startswith("mist")}}
put("oldtown", {N: ["#8f749f", "#a585ad", "#a794b9", "#9299bb"]}, {}, rows, kinds)
