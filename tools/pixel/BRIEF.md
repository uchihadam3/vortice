# Vórtice: card illustrations in pixel art

Vórtice is a card game set on **Auren**, an alien planet. The player is a human in **Porto Âmbar**, a small harbour
town with an amber sky, two moons (a big pale lavender one and a small teal one), and six species living together.
The cards are magical. Every card illustration is **hand-drawn pixel art made with code**, at **128×179 pixels**,
scaled ×4 with nearest-neighbour to **512×716**.

## The quality bar
`tools/pixel/doran.py` (Capitão Doran) is the approved reference; the owner loved it. Every card must
reach that level or better:
- **Scene:** a full background (sky gradient with ordered dithering, moons/stars or the location's own light,
  silhouettes in depth layers, small lit details) behind one character drawn big and with personality.
- **Shading:** 4–5 tone ramps per material; key light from one side plus a coloured rim light from the scene's
  main light; cool shadows on the other side.
- **Outline:** 1px "sel-out" via `Canvas.outline`, with small sparkle details (embers, bubbles, motes, rain…).
- **Readability:** a clear silhouette and a face/head with expression (eyes with highlights).
- **No text or letters** anywhere in the art.
- **Uniqueness:** every card must look different from the others (pose, framing, palette, location).

## Card layout: keep these areas free of important detail
The game prints over the art:
- **Top-left** (x < 40, y < 40 in 128×179 space): a big number.
- **Top-right** (x > 98, y < 30): a species badge.
- **Bottom ~45 px** (y > 134): darkened under the card name and ability text. Bodies and props can continue
  there, but the **face/head should sit roughly between y = 45 and y = 115**.

## Tools
- `tools/pixel/px.py`: the `Canvas` class with `set`, `rect`, `ellipse(cond=...)`, `poly`, `line`, `vgrad`
  (dithered gradient), `glow`, `stars`, `moon`, `outline(layer, fn)`, `image(scale)`; also `hexc`, `mix` and `BAYER`.
  **Do not edit px.py** (other artists use it at the same time). If you need more helpers, put them in your own
  file `tools/pixel/sp_<species>.py`.
- Each card: write `tools/pixel/<card_id>.py`, modelled on `doran.py`. Run it as
  `python3 -I tools/pixel/<card_id>.py tools/pixel assets/art/<card_id>_raw.png` from `/home/user/vortice`
  (argv[1] is the folder holding px.py, argv[2] the output PNG).
- **Look at every result** with the Read tool (it shows images) and improve it. Iterate until it is genuinely
  beautiful; usually 2–4 passes per card.
- Touch only your own cards' files. Do not run Godot, do not commit, and do not change other files.

## Species look (keep them consistent across cards)
- **Humanos:** human settlers, sailors, mercenaries, diplomats. Warm skin tones, cloth and leather, brass details.
- **Vael:** tall beings made of translucent faceted crystal (cyan/ice blue), glowing inner light, angular heads
  with facet highlights, no hair.
- **Ossari:** insectoid hive folk with amber/orange chitin. Compound eyes (many small facets catching light),
  mandibles, antennae, segmented armour plates, sometimes four arms. Miners and soldiers.
- **Murk:** frog-like swamp people. Wide mouths, big glossy eyes on top of the head, moist green skin with
  spots and a lighter belly. Love hats, scarves and merchant trinkets.
- **Pyrr:** living volcanic rock. Black obsidian/basalt bodies with glowing orange-red lava cracks and ember
  eyes; heat shimmer, sparks.
- **Nhul:** floating jellyfish-like beings from the void. Translucent violet bells, trailing glowing tentacles,
  bioluminescent spots, ethereal, around stars/nebulae.
