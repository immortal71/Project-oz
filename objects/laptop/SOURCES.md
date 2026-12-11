# Laptop sources

All geometry is modelled in `build.py`. All textures are generated with PIL in `gen_textures.py` (fonts: DejaVu Sans Mono, Inter, both system fonts under open licences). Raw logo files are in `dl/`, rasterised copies in `raster/`.

| Sticker | File used | Repo / URL | Repo licence | Trademark note / credit |
|---|---|---|---|---|
| OWASP Cornucopia | `cornucopia.owasp.org/static/images/cornucopia_logo.svg` | https://github.com/OWASP/cornucopia | Repo content CC BY-SA 4.0 (LICENSE.md; CC-BY-SA-3.0 file also present) | Credit "OWASP Cornucopia logo, OWASP Foundation, CC BY-SA". OWASP is a registered trademark of the OWASP Foundation; used here only to show he contributed to the project. |
| PyMC | `docs/logos/svg/PyMC_banner.svg` | https://github.com/pymc-devs/pymc | Apache-2.0 | PyMC name/logo belong to the PyMC project (NumFOCUS fiscally sponsored). Apache-2.0 grants no trademark rights; nominative use as a contributor sticker. |
| MultiQC | `multiqc/templates/default/assets/img/MultiQC_logo.svg` | https://github.com/MultiQC/MultiQC | GPL-3.0 | Logo file ships in a GPL-3.0 repo; MultiQC is maintained by Seqera. Nominative use; credit "MultiQC logo, MultiQC/Seqera". If the site ships it, keep this credit. |
| cBioPortal | `brand_assets/cBioPortalLogo2024.zip` -> `cBioportalLogo2024.svg` (official 2024 brand asset, vector; rasterised with rsvg-convert to `raster/cbioportal_2024.png`, 2160x503) | https://github.com/cBioPortal/cbioportal-frontend | Apache-2.0 (LICENSE file) | cBioPortal name/logo belong to the cBioPortal project (MSK and partners). Nominative use only. |
| Python | `PC/icons/logo.svg` | https://github.com/python/cpython | PSF License | "Python" and the two-snake logo are trademarks of the Python Software Foundation. PSF trademark policy allows community use of the unaltered logo; it is used unaltered. |
| OpenOncology | Real logo of the owner's project: TrackMark "bold" + Wordmark from `web/components/brand/marks.tsx`, dark tone from `web/components/ui/logo-animated.tsx` / `web/app/icon.svg` (ink #EDEBE4, accent #A99CF0 on #1B1626). Rebuilt exactly by `make_oo_logo.py` with IBM Plex Sans 600 (`fonts/IBMPlexSans-600.ttf`, converted from the repo's woff2, SIL OFL 1.1, see `fonts/OFL_IBMPlex.md`). Copies of the source files in `dl/immortal71_OpenOncology/`. | https://github.com/immortal71/OpenOncology | MIT | owner's own project |
| Kathmandu/Himalaya, `git push --force` | generated in `gen_textures.py` | own work | — | none |

No laptop brand logo is used; the lid brand area is left blank.

All other sticker sources (Cornucopia, PyMC, MultiQC, Python SVGs) were re-checked on 2026-12-11 and are byte-identical to the files at upstream HEAD.
