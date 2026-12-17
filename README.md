# Robot Baker — The Lopsided Loaf

[![make.fun bounty](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/xieerbtanm-ship-it/robot-baker-lopsided-loaf/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/xieerbtanm-ship-it/robot-baker-lopsided-loaf/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

A tiny, earnest kitchen robot — dusted head to toe in flour, chef hat
tilted, rosy cheeks glowing — proudly hoists a tray overhead bearing a
hilariously lopsided sourdough loaf: one huge bulging dome rearing up on
the left, the other side flat and sagging clean over the edge of the
tray. It does not care. It baked that. It is magnificent.

Entry for the make.fun bounty
[One Image: A Friendly Robot Trying to Bake Bread](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef).

## How it works

`main.py` is pure Python standard library — no Pillow, no dependencies.
It contains a small hand-written rasterizer (signed-distance-field shapes
with distance-based anti-aliasing, gradients, and soft shadows) plus a
hand-rolled PNG encoder built on `zlib` and `struct`.

## Run

```sh
python3 main.py
```

This writes a single 1024×1024 PNG to `/output/entry.png`.

## License

MIT — see [LICENSE](LICENSE).
