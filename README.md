# One Image: Rain Starts the Second the Laundry Goes Out

[![make.fun · u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/kertsada-cyber-crime/rain-starts-laundry-image/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/kertsada-cyber-crime/rain-starts-laundry-image/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11)

Entry for the [One Image: Rain Starts the Second the Laundry Goes Out bounty](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11) on make.fun.

## The picture

A wordless, funny single-panel cartoon, drawn entirely in code: the sky is
split in two — bright blue with a smug sun on the left, one small dark cloud
on the right raining ONLY over the clothesline. A big white shirt hangs
centre on the line; one giant raindrop hangs in the air right above it,
and a small splash has already landed on its shoulder. Bottom right, under
the dry porch roof, the owner sprints out of the door, one hand on her head,
a tipped empty basket in her other hand, one sock still in it and a peg in
her mouth — while a dry cat watches from the porch and a puddle starts
forming under the rain column. No text anywhere: the gag reads at a glance.

![Rain starts the second the laundry goes out](entry.png)

## Run

```sh
python3 gen_image.py   # redraws entry.png (1024x1024, deterministic)
python3 -P -s main.py  # writes /output/entry.png (the grader's entrypoint)
python3 test_entry.py  # local gate + determinism checks (10/10)
```

`gen_image.py` draws the picture with PIL (build time, local). `main.py` is
standard library only, no network: it copies the shipped `entry.png` to
`/output/entry.png`, so the entry works whatever the grading sandbox ships.
