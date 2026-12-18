"""Cue words of act3: unit -> [(cue word, nth, scene, beat)]; see scripts/shots.py."""
S = {
    # the "Fast" opener over the field, then 3.1 on "let's talk about that benchmark chart"
    "el-025": [("", 0, 41, 0),
               ("let", 0, 24, 0), ("benchmark", 0, 24, 1), ("homepage", 0, 24, 2), ("fine", 0, 24, 3),
               ("techempower", 0, 24, 4), ("json", 0, 24, 5), ("february", 0, 24, 6), ("before", 0, 24, 7),
               ("first", 0, 24, 8)],
    # 3.2a Bun, then 3.2 Elysia reads your handler
    "el-026": [("", 0, 37, 0), ("one", 0, 37, 1), ("benchmark", 0, 37, 2), ("twice", 0, 37, 3),
               ("routing", 0, 37, 4), ("native", 0, 37, 5), ("less", 0, 37, 6),
               ("two", 0, 25, 0), ("reads", 0, 25, 1), ("doesnt", 0, 25, 2), ("text", 0, 25, 3),
               ("parts", 0, 25, 4), ("query", 0, 25, 5), ("switch", 0, 25, 6), ("body", 0, 25, 7),
               ("handler", 2, 25, 8), ("flips", 1, 25, 9)],
    # 3.3 a function for each route, 3.3a same shape, back to 3.3 for new Function
    "el-027": [("", 0, 26, 0), ("function", 0, 26, 1), ("only", 0, 26, 2), ("no", 0, 26, 3),
               ("skips", 0, 26, 4), ("add", 0, 26, 5), ("parsing", 1, 26, 6), ("validator", 0, 26, 7),
               ("three", 0, 38, 0), ("small", 0, 38, 1), ("every", 0, 38, 2), ("engine", 0, 38, 3),
               ("machine", 0, 38, 4), ("alike", 0, 38, 5), ("monomorphic", 0, 38, 6), ("general", 0, 38, 7),
               ("slower", 0, 38, 8),
               ("builds", 0, 26, 8), ("2023", 0, 26, 9)],
    # 3.4 when the function is built
    "el-028": [("", 0, 27, 0), ("first", 0, 27, 1), ("pays", 0, 27, 2), ("precompile", 0, 27, 3),
               ("startup", 0, 27, 4), ("ahead", 0, 27, 5), ("build", 0, 27, 6), ("cloudflare", 0, 27, 7),
               ("timed", 0, 27, 8)],
    # 3.5 the honest answer
    "el-029": [("", 0, 28, 0), ("actual", 0, 28, 1), ("axum", 0, 28, 2), ("second", 0, 28, 3),
               ("beat", 0, 28, 4), ("rocket", 0, 28, 5), ("half", 0, 28, 6), ("headline", 0, 28, 7),
               ("node", 0, 28, 8), ("gap", 0, 28, 9), ("predates", 0, 28, 10), ("release", 0, 28, 11)],
    # 3.6 fast, with costs
    "el-030": [("", 0, 29, 0), ("throws", 0, 29, 1), ("generated", 0, 29, 2), ("actual", 0, 29, 3),
               ("type", 0, 29, 4), ("slow", 0, 29, 5), ("fan", 0, 29, 6), ("fast", 0, 29, 7),
               ("rocket", 0, 29, 8), ("axum", 0, 29, 9), ("promise", 0, 29, 10)],
}
