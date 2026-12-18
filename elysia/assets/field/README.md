# The field: Elysia's landing-page landscape

"Greenfield" illustration by 寂しくない, day and night. It's from the ElysiaJS site
(next.elysiajs.com, listed on its Illust page). The owner approved using it directly
(2026-12-18). Credit it in the video and the description: "Greenfield illustration: 寂しくない (elysiajs.com)".

Each layer is a 1920x1200 PNG, full frame and registered to the others (converted from the site's webp).
Stack them in z order. Blending is "normal", except `add`, which is CSS `plus-lighter`
(nippo `Blend` that adds light). The site crops to cover. For 1920x1080, drop 60 px top and bottom.

| layer | z | clip (inset t r b l) | blend | ambient motion |
| --- | --- | --- | --- | --- |
| day_sky | 1 | - | | |
| day_cloud_overview | 2 | 0 0 43% | | |
| day_cloud_back | 3 | 0 0 55% | | drift 10 px, 80 s |
| day_cloud_left | 4 | 18% 49% 48% 0 | | drift 14 px, 60 s |
| day_cloud_right | 4 | 22% 0 43% 48% | | drift 12 px, 66 s |
| day_sea | 5 | 34% 0 0 | | |
| day_mt_back | 6 | 30% 58% 38% 0 | | |
| day_tulip | 7 | 40% 22% 0 0 | | sway 0.25 deg, 7 s |
| day_mt_front | 8 | 48% 46% 0 0 | | |
| day_observatory | 8 | 22% 0 12% 59% | | |
| day_observatory_tree | 9 | 42% 0 26% 56% | | |
| day_fg | 10 | 60% 0 0 | | bottom 2rem fades out |
| day_flower (left half / right half) | 12 | 63% 50% 0 0 / 63% 0 0 50% | | drift 4/5 px, sway 0.2/0.25 deg, 5.4/4.6 s |
| night_sky | 1 | - | | |
| night_stars_back | 2 | 0 0 47% | add | drift 5 px, 96 s |
| night_stars_color | 3 | 10% 0 66% | add | drift 7 px, 84 s |
| night_stars_front | 4 | 0 0 57% | add | drift 8 px, 72 s |
| night_lake | 5 | 34% 0 0 | | |
| night_reflection | 5 | - | add | |
| night_hills | 6 | 30% 58% 38% 0 | | |
| night_observatory | 7 | 22% 0 12% 59% | | |
| night_tulips | 7 | 40% 22% 0 0 | | |
| night_field_lights | 7 | 32% 39% 5% 0 | add | |
| night_trees | 8 | 42% 0 26% 56% | | |
| night_slope | 9 | 48% 46% 0 0 | | |
| night_grass | 10 | 60% 0 0 | | |
| night_haze | 10 | 36% 0 0 | add | |
| night_flowers (left / right) | 12 | as day_flower | | as day_flower |
| night_fireflies | 12 | 52% 0 0 | add | |

The site's parallax works like this:
- **Depth:** depth = (z - 1) / 11.
- **Scale:** each layer is drawn at 1.1 * (1 + 0.09 * depth).
- **Pointer:** moves a layer by (-56 x, -32 y) px * depth, with x and y in -0.5..0.5, eased with a 0.16 s time constant.
- **Scroll:** moves a layer down by scroll * (1 - depth) * 0.5, so the near layers leave first and the field gives way to the white page.
- **Drift and sway:** sine loops of the listed size and period. Each layer's phase is its index * 1.7.
- **Intro:** the layers with z >= 5 rise from below over 1.8 s, eased cubic-bezier(0.32, 0.72, 0, 1). Layers with z < 7 start 35vh low. Layers with z >= 7 start (85 + 25 * depth)vh low.
