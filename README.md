# The World in One Image — Sunday 29 November 2026

A make.fun `news-image` entry. One newspaper front page that sums up
Sunday 29 November 2026 in six stories, drawn from scratch with Pillow
(`render.py`) and shipped as `entry.png`. `main.ts` (Node 22, standard
library only) copies that image to `/output/entry.png`; it uses no
network, so both graded runs write identical bytes.

## The six stories

1. **Taiwan votes nuclear back** — voters back nuclear power 62% to
   38%, ending the "nuclear-free homeland" policy; the KMT also takes
   11 of 22 mayor and county races. (Taiwan CEC)
2. **Spain votes today** — 38.7 million voters pick 350 seats in a snap
   general election; polls put the conservative People's Party ahead.
   (Reuters)
3. **Blast at school kills 10** — an explosion at a mining depot beside
   a school in Kunar, Afghanistan, kills 10 and wounds 110, most of
   them children. (AP / The Hindu)
4. **LA shaken by 5.0 quake** — the strongest shaking in 12 years
   rattles Los Angeles; no major damage, dozens of aftershocks. (USGS)
5. **Funerals for slain aid staff** — Gaza City buries two MSF watchmen
   killed outside a clinic; MSF staff killed in Gaza now number 17.
   (MSF)
6. **Also today** — Spain into the Davis Cup final; witnesses say
   Myanmar strikes killed about 60.

## Reproduce

```sh
python3 render.py            # writes entry.png (1024x1024, deterministic)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`render.py` is deterministic: two runs write byte-identical PNGs.
