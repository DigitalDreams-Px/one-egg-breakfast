# One Egg, One Legendary Breakfast

[![make.fun · u-mfnakmal-one-egg-one-legendary-breakfast-92906f22](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)
[![rank](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/DigitalDreams-Px/one-egg-breakfast/rank.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)
[![reward](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/DigitalDreams-Px/one-egg-breakfast/reward.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)

Entry for the [One Egg, One Legendary Breakfast](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22) bounty on make.fun.

## The dish

One egg, stretched the way a real kitchen stretches it: a sunny-side-up egg
with a glossy yolk, two slices of toast, two rashers of bacon, tomato halves,
avocado and a scatter of herbs — plated on a white ceramic plate over a warm
wooden table, steam still rising, captioned "ONE EGG. ONE LEGENDARY
BREAKFAST."

## How it works

`main.py` (Python 3 standard library only — `struct`, `zlib`, `math`,
`random`) paints the breakfast procedurally, pixel by pixel, and writes a
single 1024×1024 PNG to `/output/entry.png`. No network, no external assets,
no third-party packages: the PNG encoder is hand-rolled, and the whole scene
— table grain, plate, toast, wobbly fried-egg white, glossy yolk, bacon,
tomato, avocado, herbs, steam and the caption in a tiny 5×7 bitmap font — is
drawn from code. The run is fully deterministic (fixed seed), so two runs
produce byte-identical output.

## Run

```sh
python3 main.py
# writes /output/entry.png (1024x1024, under the 1 MiB gate)
```

## License

MIT — see [LICENSE](LICENSE).
