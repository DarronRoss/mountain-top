# Mountain Top — Experience design brief
Decision record · 2026-12-08 · Proposed next-generation design, not a shipped implementation

## Objective
Seeing is believing; evidence determines what we see. Show the lived conditions and realistic opportunities of families born into different places, times and economic circumstances. Test, rather than assume, national advantage. Preserve the dignity of people depicted and the distinction between material living standards, legal rights, access and outcomes.

## Design references
- Ancestry: person/family profile, event timeline, records, gallery and source provenance. See https://help.ancestry.com/hc/en-us/articles/53933348187923-Managing-Facts-Events-and-Sources-in-Trees and https://www.ancestry.com/c/ancestry-blog/ancestry-news/redesigned-record-page-fosters-easier-discoveries/
- Shopify BFCM: a full-screen data-driven scene with responsive movement, geographic selection and inspectable objects. See https://bfcm.shopify.com/ and https://shopify.engineering/how-we-built-shopifys-bfcm-2023-globe, https://shopify.engineering/2025-bfcm-live-globe, https://shopify.engineering/bfcm-3d-data-visualization. The current live WebGL scene could not be visually inspected in the research interface; the technical patterns are supported by official engineering articles.
- Carousel of Progress: original paired stage sets that rotate through time and show family routines, domestic objects and innovation. Do not reproduce protected stage designs, scripts or branding.

## Single-screen interaction
Exactly two country/city stages, each with its own complete profile card. One shared year, 1400–2025 every 25 years (26 historical stops), with 2026 separately labeled. Each stage has three interchangeable income lenses: lower (bottom 10%, optional 20%/25%), middle (median or explicit percentile band), upper (top 5%, optional top 2% threshold or band). Clearly distinguish thresholds, group means, and intervals. Before survey evidence, use documented social/occupational groups, not fabricated quantiles.
Choose either city independently using a compact searchable globe or draggable card tray; tap/keyboard alternatives. Swap sides; link/unlink class filters. On wider displays use two equal stages. Mobile: preserve two-side comparison where legible, allow full-width focus/swipe and a persistent comparison toggle. A TV presentation mode has minimal chrome and large typography.
One timeline, previous/next, optional play/pause, reduced-motion and keyboard navigation. No scrolling dashboard on the opening view. Use a bottom drawer for facts/sources, a family profile on each side, and an optional migration map. Keep the historical scene in view when inspecting an object.

## Three visual pillars
Both stages use the same composition and camera angle for a given era. Select lower, middle or upper within either stage, not six simultaneously competing sets. The three income layers change household scene, statistics and source records together. Show data absence rather than silently reusing a higher class scene.
A scene contains home, people, clothing, hearth/kitchen, furniture, sanitation, lighting, occupation, educational objects, faith objects where documented, and transportation. Add spatial hotspots for resources, time use, education, freedom, health, mobility and public support. Motion conveys a change in date, location or adoption; never implies unsourced progress. Use chronological jump cuts, not fabricated continuous interpolation.

## Visual evidence contract
Each scene asset has scene_id, geography/boundary and historic polity, chapter year and actual evidence date/range, household group and statistic population, source identifiers, depicted items and supporting citations, portrait or reconstruction status, creator/credit/license, reviewer and audit status. Period imagery is validated against museums, photographs, portraits, archaeology, material-culture collections, census and local records. Label archival image, modern museum reconstruction, source-based composite, or unresolved. AI-generated images are never archival evidence.
Use local period-specific population composition and the top three documented ancestral/origin groups as context where available; do not infer an individual's appearance from origin, assign stereotyped faces, invent race or ancestry, presume religion, or use contemporary population proportions for historic dates. Named people require verified likenesses; otherwise show documented objects or explicitly labeled composites. Show health through documented access, mortality, nutrition and clinical/epidemiological evidence, not inferred from a person's face or physique. Show wealth through documented assets, tenure, occupations and welfare measures, not clothing alone. Keep observation date separate from display chapter and scene date.
Do not ship an image presented as accurate until its factual visual attributes and license are reviewed. Do not fake historical numbers or remove evidence gaps.

## Data card
Both cards show the same ordered fields: family/occupation, monthly earned income, cash transfers, tax/tribute, net resources, housing/food/utilities, local and global welfare percentile, work/unpaid care and family time, education and school day, healthcare, personal freedoms and labor status, transportation and technology, generational and lifetime mobility. Separate legal rights from actual access and outcomes. No invented school hours, wages, adoption or odds of reaching global top 1–3%. Never use a national average as an income-group observation. Distinguish purchasing-power measures and income/consumption, cash/noncash aid, actual receipt and program maximum. Source drawer shows record, date, population, method, limitations and link.
For immigration paths show origins, motivations documented in records, travel risks/costs, arrival, integration and intergenerational outcomes; distinguish voluntary, forced and displaced populations. Include Indigenous histories, slavery and compulsory labor, emancipation and religious restrictions as relevant context rather than an all-purpose ranking. Retain 25 priority countries, the additional regional lens and the 50-state household opportunity tools.
Global rank needs global population coverage beyond the 25 storytelling anchors.

## Architecture
Recommend one UI framework: React + TypeScript + Vite with optional Three.js/React Three Fiber for a globe and stage transitions. Angular is a viable alternative, but mixing two frameworks is unnecessary for this static app. Retain HTML/accessibility for controls and fact cards; canvas is progressive enhancement, with static 2D fallback. Use shared state (year, two independently selected locations and income groups, household type, focus), versioned typed scene manifests, CSV/JSON exports and offline source snapshots where permissible. Separate dataset, rendering and narrative layers. Lazy-load compressed images/scene assets; preload adjacent chapters; avoid full rerenders during slider movement; reduced-motion mode. Static GitHub Pages, no paid APIs, no commercial ancestry data ingestion, no recurring cost. Keep current website intact until the new pilot passes acceptance.
Suggested visual identity: ink charcoal #101B24, warm archival ivory #F3EDDF, muted bronze #BD9B63, restrained teal #6FA7A3. Museum typography (Georgia or similar local serif headings, system sans UI); natural period lighting; quiet dark stage, neutral cream evidence drawers. Avoid ornamental fake parchment, excessive glow, animated counter noise, giant hero titles and nested cards.

## Acceptance gates
1. Two complete, comparable, source-audited pilot scenes at the same date and clearly defined population group, with six interchangeable class states only where evidence exists.
2. Each visible claim can be traced from depicted object or stat to original record. No unreviewed image provenance, no demographic inference, and no substituted missing values.
3. Year/location/class changes update both scene and matching facts, including boundaries and observation date. No mismatched images or statistics.
4. Actual browser testing on desktop, iPhone portrait/landscape, TV-size viewport, keyboard, reduced motion and offline/low bandwidth fallbacks. No overflow or broken images.
5. Measure coverage of 650 city-date positions and 1,950 class-specific positions separately from configuration; no percentage-complete claims based on scaffolding.
6. Preserve the existing live v0.14 site and data. Build the new pilot independently, test it, then publish only after review. $0 external spending.

## Sponsor-approved experience North Star — Carousel of Progress (2026-12-11)

This is the governing creative reference for every Mountain Top city and all subsequent state experiences. The sponsor's supplied description of Walt Disney's Carousel of Progress (1994-era version) is the inspiration for staged, lived history. It is a design reference, not an independently verified attraction operating history. Do not reproduce Disney characters, dialogue, songs, branding, scenic artwork, or specific gags.

Reference links supplied by the sponsor:
- Official attraction: https://disneyworld.disney.go.com/attractions/magic-kingdom/walt-disney-carousel-of-progress/
- Show recording: https://www.youtube.com/watch?v=Cy0KxZJJXDI
- Historical script reference: https://www.disneyparkscripts.com/carousel-of-progress-magic-kingdom-1994-version/

### Translate the theatrical method, not the proprietary show

The sponsor describes six fixed bays: a load/prologue, four historical acts (turn of the twentieth century, 1920s, 1940s, and contemporary setting), and unload/epilogue; a synchronized audience ring advances 60 degrees between bays. Domestic routines, period technology, changing household environments and family interactions explain change through ordinary life. The source description distinguishes central action, side scenes and a final shared household stage. Mountain Top adopts that storytelling grammar, with its own original visual language and narration.

Mountain Top retains 23 historical stops per Wave 1 city (1475–2025 every 25 years), plus a separately labeled 2026 epilogue where applicable. A prologue explains the historic geography and people before the first stop; an epilogue reflects on evidence and opportunity. Neither is a substitute for a dated chapter. The six-bay reference does not reduce the 23-stop timeline or require a literal six-bay implementation.

### One click = one lived moment

- Shared date, independently chosen cities and household resource scenarios; both stages advance together exactly one 25-year stop. Show actual source dates where they differ from the chapter.
- Keep camera, room scale, visual style and placement of interactive information consistent across dates and cities. Use restrained original transitions, with reduced-motion and manual navigation. No mandatory music, autoplay or fixed waiting period.
- Center stage: ordinary family life, home and livelihood. Left zone: domestic work, food, water, health and care. Right zone: education, paid work, transport, community and institutions. These are adaptable storytelling zones, not a required architectural layout or gender assignment.
- Each chapter must document what stayed the same, what changed since the preceding checkpoint, who could access the change, and who could not. Include invention versus adoption, availability versus affordability, and law versus lived access.
- Highlight relevant period objects (lighting, water, heating, food storage, tools, transport, schooling, communication) only when their date, location and access are supported. Objects open their own evidence cards.
- Write original short narration and interactions grounded in actual evidence; avoid copying the attraction's jokes, holidays or dialogue. Select culturally meaningful ordinary routines or events when documented. No fabricated quotes, voices of named historical people, or invented family biographies presented as fact.
- Three resource lenses must change the scene and relevant data where evidence permits. Historical occupational archetypes are not measured percentiles. Do not equate expensive props with wealth or cleanliness with health.
- Include displacement, disease, scarcity, coerced labor, discrimination and reversals of progress where supported. Do not romanticize or demean Indigenous peoples or other communities. Before colonization, depict documented Indigenous societies using tribal, archaeological and museum evidence, not European domestic templates imposed on them.
- Preserve evidence-first comparison: prominent real wages, resources, essential costs, time, health, education, rights and realistic opportunity. A technology's presence does not prove universal ownership. Do not imply all societies follow one path or that progress is inevitable.

### Required per-checkpoint production record

Stable city/date/profile IDs; historic polity and boundary; dated context; original narration outline; scene and camera direction; three household resource scenarios; center/left/right action; period object list with source locators and adoption limitations; before/after changes; hardship and access constraints; quantitative evidence IDs and nulls; hotspot-to-card mapping; comparison question; asset type/creator/license; review status and browser test results. Where evidence is absent, keep the scene or object specification pending rather than silently inventing details. A chapter outline is not a completed illustration.

### Acceptance and sequence

London is the reference implementation. Preserve its 23 chapter IDs and 69 scenario IDs. Apply this North Star to the existing London runbook and canonical carousel before advancing to Plymouth/Boston, then Jamestown/Williamsburg, Amsterdam and Paris. Continue the locked 25-city order and separate 50-state experience. A chapter is not released until content, data, visual accuracy, synchronized interactions, accessibility and actual-device testing satisfy the existing gates. No extra external spending. This design direction supersedes any competing creative interpretation; existing evidence and geographic scope rules remain in force.

### Sponsor clarification — primarily visual inspiration (2026-12-11)
Carousel of Progress is foremost an image and scenic-art reference, not a mandate to recreate its theater mechanics. Prioritize visually compelling, original museum-diorama illustrations: a wide eye-level view of an inhabited period home or culturally appropriate living environment; natural gestures, worn materials, believable lighting and period-specific objects; a legible city or regional setting behind the domestic activity. Keep composition, scale and rendering style consistent across eras and resource scenarios while allowing historically necessary differences in housing, dress, family activities and surroundings. The viewer should recognize what everyday life was like before reading any cards. Treat center/side action as optional composition guidance; neither a literal circular theater, animation, narration nor Disney-style characters is a prerequisite for the first image. Preserve the current synchronized timeline and factual data contract. Original artwork must be clearly labeled reconstruction and reviewed against documented material culture. No idealized faces, invented poverty markers or imported European domestic assumptions.

### Sponsor clarification — two synchronized revolving stages (2026-12-11)
The visual metaphor also governs navigation: London occupies the left carousel and Plymouth (Patuxet region before English settlement) the right carousel. Both rotate together on a shared historical timeline; household resource choices and evidence inspection remain independent. A chronological step advances both visible stages by one click. Direct year selection may jump to a chapter. Preserve original imagery, same camera/scale and independent data cards. The first implementation is a lightweight animated two-dimensional turntable with stage transition, not a complete 3D theater. Reduced-motion users receive immediate changes. Keep the paired prototype as the reference for future cities.
