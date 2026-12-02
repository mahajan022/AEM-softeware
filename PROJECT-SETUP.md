# AEM Project – Setup Notes

## What's installed (done 2026-11-30)
- Adobe's official **Edge Delivery Services boilerplate** (cloned from github.com/adobe/aem-boilerplate)
- Project dependencies (`npm install`)
- **AEM CLI** v16 (`npm install -g @adobe/aem-cli`)

## Your site (connected 2026-11-30)
| What | Where |
|---|---|
| Code (GitHub) | https://github.com/mahajan022/aem-softeware |
| Edit content (Document Authoring) | https://da.live/#/mahajan022/aem-softeware |
| Preview site | https://main--aem-softeware--mahajan022.aem.page/ |
| Live site | https://main--aem-softeware--mahajan022.aem.live/ |

Steps 1–3 below are **done** (repo created, Code Sync installed, content set up in DA).

## Run the site locally
```bash
cd "/Users/anurag/Downloads/AEM project"
aem up
```
Then open http://localhost:3000. Code changes (in `blocks/`, `styles/`, `scripts/`) show up immediately.
The page *content* currently comes from Adobe's demo site — that changes once we connect your own content.

## Building blocks available (for authors in da.live)
hero · cards · columns · tabs · accordion · carousel · quote · table · video · embed · form · modal · search · fragment · header · footer
(tabs → video added 2026-12-01 from Adobe's official Block Collection)

Test page for blocks (local only): `aem up --html-folder drafts --prefer-plain-html` → http://localhost:3000/drafts/blocks-test

## Node version
Project checks need **Node 24** (installed alongside Node 20, which stays your default). Run checks with:
```bash
PATH="/opt/homebrew/opt/node@24/bin:$PATH" npm run lint
```

## Folder guide
| Folder | What it is |
|---|---|
| `blocks/` | Reusable components (hero, cards, columns, header, footer…). Each = one JS + one CSS file. |
| `styles/` | Site-wide design: fonts, colours, spacing. |
| `scripts/` | Page loading logic (`aem.js` is Adobe's – never edit). |
| `icons/`, `fonts/` | Assets. |

## Next steps (what I need from you)
1. **GitHub account** – create one (free) and a new repo from the template:
   https://github.com/adobe/aem-boilerplate → "Use this template". Tell me the repo name.
2. **Install the AEM Code Sync app** on that repo: https://github.com/apps/aem-code-sync
   (you click Install/approve — I can't approve permissions for you).
3. **Content location** – a Google Drive or SharePoint folder where page content will live.
   Share it with `helix@adobe.com` (per the aem.live tutorial).
4. **Project inputs** – sitemap / list of the 250 pages, designs (Figma/PDF), branding, reference sites.
5. **Adobe license** – contact Adobe sales for *AEM Sites as a Cloud Service with Edge Delivery Services*.
   Needed before go-live, not before we start building.

## Tutorial
https://www.aem.live/developer/tutorial

## FieldMaster demo website (built 2026-12-02)
A made-up tractor brand: 1 landing page + 3 tractor pages (FM 450, FM 650, FM 850).

**See it locally**
```bash
cd "/Users/anurag/Downloads/AEM project"
aem up --html-folder content --html-mount / --prefer-plain-html
```
Then open http://localhost:3000 and http://localhost:3000/tractors/fm-850

**Where things are**
| What | Where |
|---|---|
| Page content (local copies) | `content/` |
| Files to upload into da.live | `content/da-upload/` (index, nav, footer, tractors/…) |
| Script that writes all pages | `tools/demo-content/build.py` (run with `python3 tools/demo-content/build.py`) |
| Image list + AI prompts | `IMAGE-PROMPTS.md` |

**Components (blocks) built for this demo**
hero (with breadcrumb) · section-nav (sticky menu, links built automatically) · columns (overview, stats) ·
card-carousel · feature · tabbed-cards · compare · plans · cards (product, steps, contact) · accordion · quote ·
newsletter · header · footer

**How authors control the page in da.live**
- Section Metadata table → `Style` (sand, dark, compact) and `Nav` (label in the sticky menu)
- Italic line above a heading → small label ("eyebrow")
- **Bold link** → yellow button, *italic link* → outline button, plain link on its own line → arrow link
- `IMAGE: name` → grey placeholder box; replace the text with a real picture
