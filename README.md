<a href="https://norulab.com/en/watch-faces/#atelier-15"><img src="https://norulab.com/assets/portfolio/norulab-studio.png" width="56" height="56" alt="Norulab"></a>

# Atelier • Huawei Watch Fit and Band

[简体中文安装指南](README.zh-CN.md) · [Français](README.fr.md) · [Español](README.es.md) · [Català](README.ca.md)

Three free watch faces by Norulab. The hour and minute use a 24-hour clock. The date shows the day first and the month second. A low-light outline clock is included in the versions marked AOD.

[Choose a design and your Huawei model](https://norulab.com/en/watch-faces/#atelier-huawei) for a preview and the matching download. The selector is also available in [French](https://norulab.com/fr/cadrans/#atelier-huawei), [Spanish](https://norulab.com/es/esferas/#atelier-huawei) and [Catalan](https://norulab.com/ca/esferes/#atelier-huawei).

[Download the HWT files](https://github.com/Norulab/Huawei-Atelier/releases/tag/v0.1.0)

**Preview release.** These independent files are not Huawei Themes listings. The compatibility targets below are based on the display and HWT format. Physical transfer, firmware support and the always-on display still need testing on a watch. No custom animation.

| Choose a file ending in | Target | Display |
| --- | --- | --- |
| `-watch-fit-0.1.0.hwt` | Original Watch Fit, with AOD | 280 × 456 |
| `-watch-fit-2-0.1.0.hwt` | Watch Fit 2, with AOD | 336 × 480 |
| `-watch-fit-mini-band-0.1.0.hwt` | Watch Fit mini and Band 6–10, no custom AOD | 194 × 368 |
| `-band-8-10-aod-0.1.0.hwt` | Band 8–10 with AOD | 194 × 368 |

**Band 8–10** · [Compare all four designs in active and always-on modes](band-8-10.png) · [Rivage · Crique Azur 1.0.0 HWT](https://norulab.com/assets/portfolio/rivage-crique-azur-band-8-10-aod-1.0.0.hwt)

The first part of the filename selects the design. **En marge** pairs large serif numerals with a vertical rule. **Magnétique** uses two rows of magnetic dots. **Banquise** places the hours above the ice and the minutes underwater with an orca.

On a supported Android device already paired using Gadgetbridge, open the matching HWT with its installer. Check the preview and Norulab author before transferring. If your installer rejects the format, stop there. These files are not for Watch Fit 3, 4 or 5 or for GT watches.

For a photo background in Huawei Health, use the separate Crique Azur guide for [Watch Fit and Fit 2](https://norulab.com/en/watch-faces/crique-azur/#huawei-fit-gallery), [Band 6–11 and Watch Fit mini](https://norulab.com/en/watch-faces/crique-azur/#huawei-band-gallery), or [Watch Fit 5 and Fit 5 Pro](https://norulab.com/en/watch-faces/crique-azur/#huawei-fit5). These guides use a PNG in Gallery. The HWT files above remain limited to the models in the table.

![Each design on Watch Fit, Fit 2 and Band in active and ambient modes](preview.png)

## Building and checking

Use Python 3 with Pillow 12.3, Node 26 and [Huawei Watchface Editor](https://github.com/404foundOwO/huawei-watchface-editor/tree/b7de0c6dea454f281a6b92c78bb94d77ed912b4c) at the linked revision. The editor is a separate dependency.

    python3 build.py 0 /path/to/huawei-watchface-editor
    python3 build.py 1 /path/to/huawei-watchface-editor
    python3 build.py 2 /path/to/huawei-watchface-editor

Each run builds one design in all four profiles. The checks reopen the HWT, compare decoded images and layout, validate the archive, preview sizes, hashes, 1,440 different minutes per display mode and 366 calendar dates. See [release checks](validation.json) for the recorded sizes and digests. Source and original artwork are MIT licensed. The DejaVu fonts retain their [font license](licence-chiffres.txt).

## More from Norulab

[Explore the Atelier collection](https://norulab.com/en/watch-faces/#atelier-15) or [ask about a custom design for a Huawei watch or band](https://norulab.com/en/watch-faces/#watch-face-licensing).

**Free Garmin editions** · [En marge](https://norulab.com/en/watch-faces/garmin-collection/en-marge/) · [Magnétique](https://norulab.com/garmin-watch-faces/magnetique/) · [Banquise](https://norulab.com/garmin-watch-faces/banquise/)

[Compare ten paid Garmin designs and see prices for France and Spain](https://norulab.com/en/watch-faces/#atelier-garmin) · [Check compatibility by watch model](https://norulab.com/en/watch-faces/garmin-collection/#finder)

**Wear OS 4+** · [Papier, a separate paid watch face](https://norulab.com/en/watch-faces/papier-wear-os/) · [Explore the Wear OS collection](https://norulab.com/en/watch-faces/wear-os/)
