"""Cue words of open: unit -> [(cue word, nth, scene, beat)]; see scripts/shots.py."""
S = {
    # c4 The turn: WEEB; the E drops; WEB; the E flies back; the wordmark;
    # the anime vibe; "a pretty solid web framework"; its underline.
    "el-004": [('', 0, None, 0), ('e', 0, None, 1), ('web', 0, None, 2), ('put', 0, None, 3),
               ('elysia', 0, None, 4), ('anime', 0, None, 5), ('solid', 0, None, 6), ('framework', 0, None, 7)],
    # c5 The answer: the branch; three tags; end to end; the chart; the
    # landing-page claims; the test boxes; the tease; the spoiler.
    "el-005": [('', 0, None, 0), ('three', 0, None, 1), ('ergonomic', 0, None, 2), ('typesafe', 0, None, 3),
               ('end', 0, None, 4), ('fast', 0, None, 5), ('benchmark', 0, None, 6), ('claims', 0, None, 7),
               ('test', 0, None, 8), ('bloom', 0, None, 9), ('spoiler', 0, None, 10)],
    # Rewind: the greeting; this episode; the promises; their tests; the
    # store API; bun create; the tree; the blank file.
    "el-006": [('', 0, None, 0), ('episode', 0, None, 1), ('promises', 0, None, 2), ('test', 0, None, 3),
               ('store', 0, None, 4), ('bun', 0, None, 5), ('scaffolds', 0, None, 6), ('blank', 0, None, 7)],
    # Runs anywhere: Bun; Elysia beside it; Bun-first; fastest; measure;
    # not locked; the web standard; Request; Response; the ring; Node; its
    # adapter; Cloudflare; ahead of time; the route code doesn't change.
    "el-007": [('', 0, None, 0), ('elysia', 0, None, 1), ('bunfirst', 0, None, 2), ('fastest', 0, None, 3),
               ('measure', 0, None, 4), ('locked', 0, None, 5), ('standard', 0, None, 6), ('request', 0, None, 7),
               ('response', 0, None, 8), ('every', 0, None, 9), ('node', 0, None, 10), ('adapter', 0, None, 11),
               ('cloudflare', 0, None, 12), ('ahead', 0, None, 13), ('either', 0, None, 14)],
}
