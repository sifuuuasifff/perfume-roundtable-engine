from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Optional
import os
import httpx
from dotenv import load_dotenv
from prompts import (
    build_system_prompt,
    build_user_prompt,
    build_formulation_prompt,
    build_formulation_user_prompt,
    build_supplier_prompt,
    build_supplier_user_prompt
)

load_dotenv()

app = FastAPI(title="Perfume Roundtable Engine", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static frontend files (production)
static_dir = os.path.join(os.path.dirname(__file__), "static")
assets_dir = os.path.join(static_dir, "assets")

if os.path.isdir(assets_dir):
    app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")


@app.get("/")
async def serve_index():
    return FileResponse(os.path.join(static_dir, "index.html"))


@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    if full_path.startswith("api"):
        raise HTTPException(status_code=404, detail="API endpoint not found")
    file_path = os.path.join(static_dir, full_path)
    if os.path.isfile(file_path):
        return FileResponse(file_path)
    return FileResponse(os.path.join(static_dir, "index.html"))


class FragranceBrief(BaseModel):
    target_gender: str = Field(..., description="Masculine / Feminine / Unisex")
    target_market: str = Field(..., description="Saudi Arabia / GCC / Global / Other")
    age_range: str
    lifestyle: str
    personality: str
    occasion: str
    character: str
    longevity: str
    projection: str
    sillage: str
    emotional_feeling: str
    top_notes: str
    heart_notes: str
    base_notes: str
    disliked_notes: str = "None"
    inspiration_perfumes: str = "None"
    innovation_angle: str = "None"
    price_positioning: str
    bottle_direction: str


class GenerationResponse(BaseModel):
    report: str


class FormulationRequest(BaseModel):
    brief: FragranceBrief
    concept_notes: str = Field(default="", description="Optional concept from the roundtable report")


class FormulationResponse(BaseModel):
    formulation: str


class SupplierRequest(BaseModel):
    brief: FragranceBrief
    ingredient_list: str = Field(default="", description="Optional specific ingredient list to source")


class SupplierResponse(BaseModel):
    suppliers: str


async def call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 8000) -> str:
    """Shared LLM caller with error handling."""
    api_key = os.getenv("OPENAI_API_KEY")
    api_base = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
    model = os.getenv("MODEL", "gpt-4o")

    if not api_key or api_key == "your-api-key-here":
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY not configured. Set it in backend/.env or use mock endpoints."
        )

    async with httpx.AsyncClient(timeout=300.0) as client:
        try:
            response = await client.post(
                f"{api_base}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.7,
                    "max_tokens": max_tokens
                }
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except httpx.HTTPStatusError as e:
            raise HTTPException(
                status_code=e.response.status_code,
                detail=f"LLM API error: {e.response.text}"
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


@app.get("/api")
def root():
    return {"message": "Perfume Roundtable Engine API", "status": "running"}


@app.get("/api/")
def root_slash():
    return {"message": "Perfume Roundtable Engine API", "status": "running"}


@app.post("/api/generate", response_model=GenerationResponse)
async def generate_report(brief: FragranceBrief):
    """
    Accepts a fragrance brief and returns the structured expert roundtable report.
    Uses OpenAI-compatible API endpoint configured via environment variables.
    """
    system_prompt = build_system_prompt()
    user_prompt = build_user_prompt(brief.model_dump())
    report = await call_llm(system_prompt, user_prompt)
    return GenerationResponse(report=report)


@app.post("/api/formulate", response_model=FormulationResponse)
async def generate_formulation(req: FormulationRequest):
    """
    Accepts a fragrance brief and optional concept notes,
    returns a detailed exact formulation with percentages, mixing instructions,
    maceration protocol, and safety guidance from a Master Formulation Chemist.
    """
    system_prompt = build_formulation_prompt()
    user_prompt = build_formulation_user_prompt(
        req.brief.model_dump(),
        req.concept_notes
    )
    formulation = await call_llm(system_prompt, user_prompt, max_tokens=8000)
    return FormulationResponse(formulation=formulation)


@app.post("/api/suppliers", response_model=SupplierResponse)
async def generate_suppliers(req: SupplierRequest):
    """
    Accepts a fragrance brief and optional ingredient list,
    returns a GCC supplier directory with company names, locations,
    contact approaches, and alternative sourcing routes.
    """
    system_prompt = build_supplier_prompt()
    user_prompt = build_supplier_user_prompt(
        req.brief.model_dump(),
        req.ingredient_list
    )
    suppliers = await call_llm(system_prompt, user_prompt, max_tokens=8000)
    return SupplierResponse(suppliers=suppliers)


MOCK_REPORT = """## A. Clarifying Questions
1. Do you want the oud note to be the dominant character or a supporting backdrop?
2. Is the primary customer a first-time niche buyer or an experienced collector?
3. Should the packaging lean more into Arabic calligraphy or modern geometric minimalism?

## B. Expert Roundtable Discussion

**Master Perfumer / Nose:** The brief asks for a transparent oud with solar amber. I like the direction, but "transparent oud" is an oxymoron to many GCC noses. If the oud is too quiet, it will be dismissed as Westernized. My suggestion: use a modern oud accord — clean, slightly metallic at the top, but with a deep resinous core that reveals itself after 20 minutes. Think "oud that whispers before it roars."

**Fragrance Chemist:** In 45°C Saudi heat, heavy resins can turn sour. I would recommend Iso E Super and Ambroxan as fixative anchors rather than excessive vanillin. A touch of Cashmeran adds skin-like warmth without the sweetness overload. For the transparent oud, Firmenich's Oud Firbest or Givaudan's Oud Synth is more stable than natural oud oil in hot climates.

**Medical & Sensory Safety Expert:** Saffron and pink pepper are generally safe. However, cardamom essential oil can be a skin sensitizer at high concentrations. I'd keep it below 0.5% in the final formula. Also, synthetic musks like Galaxolide are under increasing regulatory scrutiny; Ambroxan or Habanolide are safer long-term bets.

**Saudi & GCC Cultural Strategist:** The black and gold direction is safe but saturated. Every local brand does this. If you want to stand out, consider desert sandstone or deep emerald green as a secondary color. The scent profile — saffron, oud, rose, amber — is the DNA of GCC perfumery. The "modern twist" must be genuinely perceptible, or it will feel like a generic oud clone with a higher price tag.

**Global Trendspotter:** "Solar amber" and "transparent oud" are exactly what niche consumers are hunting for in 2024–2025. The wellness angle is weaker here unless you add a mood-boosting narrative. Skip the pheromone gimmick — it feels cheap in a premium GCC context. Focus on "skin-adaptive longevity" as a real tech story if you use molecular musks.

**Customer Persona (Fahad, 32, Riyadh):** I wear Interlude Man and Oud Wood. I want something that feels Saudi but not like my father's mabthooth. This sounds interesting, but if the oud is too soft, I'll feel cheated. I need it to last through a full majlis. The bottle needs to look expensive on my dresser — weight matters.

**Brand & Packaging Designer:** Black and gold is luxury shorthand, but it's also generic. I propose a matte black glass with a gold cap that has a subtle tactile Arabic geometric engraving. The box should feel like a book — something you open, not unwrap. Name options should be short, evocative, and pronounceable in both Arabic and English.

**Supply Chain & Sourcing Expert:** Real oud oil is $3,000–$30,000/kg. For a premium price point, you can afford a small percentage of natural oud, but the bulk should be high-quality oud accords. Rose from Taif is iconic and justifiable at premium pricing. Saffron from Iran or Kashmir is a storytelling win. Everything else is commodity.

**Regulatory & Compliance Consultant:** IFRA 51st amendment limits certain woody materials. Ensure your oud accord is IFRA-compliant. Avoid making "therapeutic" or "mood-enhancing" claims on the packaging — those trigger cosmetic-drug regulations in Saudi Arabia. SFDA registration will be needed before import.

**Production & Scale-Up Engineer:** Maceration for oud-heavy compositions should be 4–6 weeks minimum. The resinous materials need proper dissolution before dilution. For GCC scale, plan for 50L pilot batches before 500L production runs. Fill temperature should not exceed 25°C to preserve top-note integrity.

## C. Final Fragrance Concept

- **Perfume name options:** *Al-Shams Al-Khafiya* (The Hidden Sun), *Misk Al-Rimal* (Desert Musk), *Ruya* (Vision)
- **One-line concept:** A luminous oud that opens with desert heat and settles into golden skin-warmth — traditional soul, modern silhouette.
- **Target customer:** 28–42, Saudi/GCC urban professional, values heritage but curates a modern identity, social and confident.
- **Mood and positioning:** Warm luxury, confident intimacy, modern Saudi prestige.
- **Note pyramid:**
  - Top: Saffron, bergamot, pink pepper, cardamom
  - Heart: Transparent oud accord, Taif rose, solar amber, incense
  - Base: Sandalwood, biotech musk, soft leather, vanilla resin
- **Key accord:** Solar oud-amber — clean brightness on top, resinous depth below.
- **Expected longevity/projection:** 10–12 hours, strong projection for first 3 hours, moderate skin scent thereafter.
- **What makes it unique:** The tension between "oud" (expected darkness) and "solar" (unexpected brightness) creates a memorable signature.

## D. Formula Direction
- **Natural:** Saffron absolute, Taif rose otto, sandalwood (sustainable Australian or New Caledonian), trace natural oud.
- **Synthetic:** Oud Firbest (Firmenich), Ambroxan, Iso E Super, Cashmeran, Habanolide, Heliotropine (for almond-sweet warmth).
- **Performance boosters:** Ambroxan + Iso E Super at 8–10% combined; vanillin kept low to avoid souring in heat.
- **Avoid:** Excessive vanillin, aquatic notes (clash with oud), heavy indolic florals (jasmine), cheap synthetic musks (Galaxolide).
- **Substitutes:** If Taif rose is unavailable, Bulgarian rose otto + rose oxide. If natural oud is too expensive, Givaudan's Oud Synth + trace oud oil for authenticity.
- **Hot weather suitability:** High molecular-weight fixatives, low vanillin, clean musk base, no heavy animalic notes.

## E. Saudi/GCC Market Fit
- **Why it works:** Familiar note DNA (oud, rose, saffron, amber) but with a modern brightness that feels new.
- **Cultural codes:** Oud = prestige, saffron = luxury, rose = hospitality, musk = purity.
- **Traditional vs. modern:** The modernity comes from the "solar" transparency, not from abandoning the oriental structure.
- **Usage:** Best as evening/signature scent; can work daily if applied lightly. Strong gifting potential if packaging feels ceremonial.
- **Risk of failure:** If the oud is too weak, GCC customers will reject it. If it's too loud, it becomes another generic oud.

## F. Brand Story
*From the edge of the Empty Quarter, where the sun meets the sand in a haze of gold, comes a fragrance that does not shout — it radiates. Ruya is for those who carry tradition lightly and wear their heritage with quiet confidence. It is the scent of modern Saudi Arabia: rooted in oud, reaching for the light.*

## G. Packaging Direction
- **Bottle:** Heavy rectangular glass, matte black with gold shoulder. Weight: 200g+ (heft signals luxury in GCC).
- **Cap:** Zamak alloy with laser-etched geometric mashrabiya pattern.
- **Box:** Book-style clamshell, sandstone-textured paper, gold foil logo, ribbon pull.
- **Colors:** Matte black, antique gold, sandstone accent.
- **Typography:** Arabic: Diwani or Thuluth-inspired modern font. English: Minimal serif (Cinzel or similar).
- **Gifting:** Include a small sample vial and a branded card with the brand story in Arabic and English.

## H. Testing Plan
1. Blotter test: 24-hour evolution check in air-conditioned lab.
2. Skin test: 10 male, 10 female testers in Riyadh, Jeddah, Dubai.
3. Hot weather: Expose blotters to 40°C for 4 hours, evaluate stability.
4. Longevity: 8-hour wear test with controlled activity.
5. Blind comparison: Against Tom Ford Oud Wood, Amouage Interlude, MFK BR540.
6. Giftability: 20 participants rate packaging and unboxing experience.

## I. Commercial Risk Assessment
- **Scent risk:** Too transparent = weak; too heavy = generic. Narrow window.
- **Cost risk:** Taif rose and trace oud drive COGS up. Price must justify ingredients.
- **Regulatory risk:** SFDA registration timeline (3–6 months). IFRA compliance on oud accord.
- **Manufacturing risk:** Maceration time extends lead times. Need 6-month production planning.
- **Cultural risk:** If perceived as "Western oud," early adopters will reject it.
- **Marketing risk:** "Solar oud" needs education. Storytelling must be strong.
- **Hot weather risk:** Any instability in 45°C will generate returns.
- **Generic risk:** 100+ oud perfumes launch in GCC yearly. Differentiation is everything.

## J. Final Recommendation
**Launch *Ruya* as a premium unisex fragrance ($180–250 USD / 50ml).** Lead with the "solar oud" story — not as a gimmick, but as a genuine olfactory innovation. Invest in the Taif rose and trace oud to justify the price. Make the packaging feel like a modern artifact. The risk is real, but the reward is owning a new category: **oud that shines instead of shadows.** This is the strongest route because it respects GCC heritage while creating something genuinely new."""


MOCK_FORMULATION = """## MASTER FORMULATION: RUYA (Solar Oud-Amber)
**DISCLAIMER:** This formulation is provided for professional perfumery development and educational purposes only. It should only be prepared by trained professionals in a controlled laboratory environment with proper safety equipment (fume hood, nitrile gloves, eye protection). Always follow IFRA guidelines and local regulations.

### Formula Concentration: 20% Parfum Extract (100g batch)

---

## 1. EXACT INGREDIENT LIST WITH PERCENTAGES

| # | Ingredient | Type | % in Formula | g/100g | Dilution | Notes |
|---|------------|------|-------------|--------|----------|-------|
| 1 | Saffron Absolute (Crocus sativus) | Natural | 0.3% | 0.30g | 10% in DPG | Iran/Kashmir origin |
| 2 | Bergamot Oil (Citrus bergamia) | Natural | 1.5% | 1.50g | Neat | Bergaptene-free for IFRA |
| 3 | Pink Pepper EO (Schinus molle) | Natural | 0.4% | 0.40g | Neat | Light, fruity spice |
| 4 | Cardamom EO (Elettaria cardamomum) | Natural | 0.5% | 0.50g | Neat | Keep under 0.5% skin limit |
| 5 | Oud Firbest (Firmenich) | Synthetic | 3.0% | 3.00g | Neat | Clean, modern oud accord |
| 6 | Natural Oud Oil (Aquilaria crassna) | Natural | 0.2% | 0.20g | 10% in DPG | Trace for authenticity |
| 7 | Taif Rose Otto (Rosa damascena) | Natural | 1.0% | 1.00g | Neat | Saudi origin, premium |
| 8 | Rose Oxide (Givaudan) | Synthetic | 0.1% | 0.10g | 1% in DPG | Enhances rose freshness |
| 9 | Solar Amber Accord (Firmenich) | Synthetic | 4.0% | 4.00g | Neat | Amber Xtreme + Ambroxan blend |
| 10 | Frankincense EO (Boswellia carterii) | Natural | 0.8% | 0.80g | Neat | Oman/Somalia origin |
| 11 | Australian Sandalwood EO | Natural | 2.0% | 2.00g | Neat | Sustainable source |
| 12 | Biotech Musk (Habanolide, Firmenich) | Synthetic | 2.5% | 2.50g | Neat | Skin-adaptive, clean |
| 13 | Ambroxan (Firmenich) | Synthetic | 3.0% | 3.00g | Neat | Longevity anchor |
| 14 | Iso E Super (IFF) | Synthetic | 4.0% | 4.00g | Neat | Diffusion booster |
| 15 | Cashmeran (IFF) | Synthetic | 1.0% | 1.00g | Neat | Warm, skin-like musk |
| 16 | Soft Leather Accord (Givaudan) | Synthetic | 1.5% | 1.50g | Neat | Modern suede, no birch tar |
| 17 | Vanilla Resinoid (Madagascar) | Natural | 0.8% | 0.80g | Neat | Low dose for heat stability |
| 18 | Heliotropine (Givaudan) | Synthetic | 0.3% | 0.30g | Neat | Almond-sweet warmth |
| 19 | DPG (Dipropylene Glycol) | Solvent | 3.0% | 3.00g | Neat | For saffron/oud dilution |
| 20 | Ethanol (Perfumery Grade, 96%) | Base | 79.0% | 79.00g | Neat | Grape or beet origin |

**Total:** 100.0% | 100.00g

---

## 2. STEP-BY-STEP MIXING PROTOCOL

### Phase 1: Pre-Dilution (Day 0)
1. **Saffron Absolute:** Weigh 0.30g of 10% saffron DPG solution (= 0.03g pure + 0.27g DPG already in blend). Set aside.
2. **Natural Oud:** Weigh 0.20g of 10% natural oud DPG solution (= 0.02g pure + 0.18g DPG). Set aside.
3. **Rose Oxide:** Weigh 0.10g of 1% rose oxide DPG solution (= 0.001g pure + 0.099g DPG). Set aside.

### Phase 2: Base Accord (Day 0)
4. In a 250ml borosilicate beaker, combine:
   - Ambroxan (3.00g)
   - Iso E Super (4.00g)
   - Habanolide (2.50g)
   - Cashmeran (1.00g)
   - Solar Amber Accord (4.00g)
5. Stir gently with glass rod for 2 minutes. This is your **fixative base**.

### Phase 3: Heart Accord (Day 0)
6. Add to the fixative base:
   - Oud Firbest (3.00g)
   - Natural Oud dilution (0.20g)
   - Taif Rose Otto (1.00g)
   - Rose Oxide dilution (0.10g)
   - Frankincense EO (0.80g)
   - Soft Leather Accord (1.50g)
7. Stir for 3 minutes. Let rest 10 minutes. This is your **heart**.

### Phase 4: Top Accord (Day 0)
8. Add to the mixture:
   - Bergamot Oil (1.50g)
   - Pink Pepper EO (0.40g)
   - Cardamom EO (0.50g)
   - Saffron Absolute dilution (0.30g)
9. Stir for 2 minutes. This is your **top**.

### Phase 5: Base & Sweetening (Day 0)
10. Add:
    - Sandalwood EO (2.00g)
    - Vanilla Resinoid (0.80g)
    - Heliotropine (0.30g)
    - Remaining DPG (2.42g) to reach total 3.00g DPG
11. Stir for 5 minutes until homogeneous.

### Phase 6: Alcohol Integration (Day 0)
12. Slowly pour 79.00g perfumery-grade ethanol into the concentrate while stirring continuously.
13. Stir for 10 minutes. Do not shake vigorously — avoid incorporating air bubbles.
14. Transfer to a dark glass maceration bottle (amber or cobalt blue).
15. Seal with a ground-glass stopper or Teflon-lined cap. Label with date and batch number.

---

## 3. MACERATION & AGING PROTOCOL

| Phase | Duration | Conditions | Action |
|-------|----------|------------|--------|
| Initial Maceration | 7 days | 20°C, dark, sealed | Do not open. Let molecules marry. |
| First Filtration | Day 7 | Room temp | Filter through cellulose filter paper (slow pour). |
| Second Maceration | 14 days | 18°C, dark, sealed | Return filtrate to clean bottle. |
| Second Filtration | Day 21 | Room temp | Filter through 0.45 micron membrane filter. |
| Cold Stabilization | 3 days | 4°C (refrigerator) | Check for cloudiness or sediment. |
| Final Filtration | Day 24 | Room temp | If clear, filter once more. If cloudy, extend cold stabilization. |
| Resting | 7 days | 20°C, dark | Final resting before bottling. |

**Total time from mixing to bottling:** 4 weeks minimum (5–6 weeks ideal).

---

## 4. BOTTLING INSTRUCTIONS

1. **Fill temperature:** Do not exceed 22°C during filling.
2. **Bottle prep:** Rinse with ethanol, air-dry completely.
3. **Fill level:** 48ml in a 50ml bottle (headspace for expansion).
4. **Capping:** Seal immediately to prevent ethanol evaporation.
5. **Labeling:** Include batch number, date, and concentration.

---

## 5. SAFETY & HANDLING NOTES

- **PPE:** Nitrile gloves, safety goggles, lab coat. Work in a fume hood when handling concentrated materials.
- **Fire hazard:** Ethanol is flammable. No open flames. Ground all equipment.
- **Skin sensitizers:** Cardamom EO and saffron absolute are potential sensitizers. Do not exceed stated concentrations.
- **IFRA limits:** Bergamot must be bergaptene-free. All materials must comply with IFRA 51st Amendment.
- **Storage:** Raw materials in cool, dark place. Finished perfume in amber glass, away from heat and light.
- **Batch testing:** Conduct a patch test on 5 volunteers before any commercial release.

---

## 6. SCALING THE FORMULA

| Batch Size | Concentrate (g) | Ethanol (g) | Total (g) | Approx. Bottles (50ml) |
|------------|-----------------|-------------|-----------|------------------------|
| 100g (test) | 21.0 | 79.0 | 100.0 | 2 |
| 500g (pilot) | 105.0 | 395.0 | 500.0 | 10 |
| 5,000g (production) | 1,050.0 | 3,950.0 | 5,000.0 | 100 |
| 50,000g (commercial) | 10,500.0 | 39,500.0 | 50,000.0 | 1,000 |

For commercial scale, pre-dissolve all resins and absolutes in a dedicated mixing vessel before adding to the main batch. Use overhead stirrers, not manual stirring.

---

## 7. QUALITY CONTROL CHECKPOINTS

- **Day 0:** Visual check — clear, no particles, no separation.
- **Day 7:** Smell test — top notes should be present, no off-odors.
- **Day 21:** Blotter test — evaluate evolution over 24 hours.
- **Day 24:** Cold stability — must remain clear at 4°C.
- **Pre-bottling:** Final GC-MS analysis (if available) or olfactory panel review."""


MOCK_SUPPLIERS = """## GCC SUPPLIER DIRECTORY

### HOW TO USE THIS DIRECTORY
Each ingredient is listed with primary GCC-based suppliers and alternative international routes. Contact details are general business addresses; always verify current pricing and minimum order quantities (MOQs) before placing orders.

---

## NATURAL INGREDIENTS

### 1. Saffron Absolute (Iran/Kashmir Origin)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Iranian Saffron Co.** | Tehran, Iran | Producer | Direct bulk orders; MOQ 1kg. Shipping via Dubai. |
| **Al Jazira Saffron** | Dubai, UAE | Distributor | GCC warehouse; faster delivery; higher price. |
| **Kashmir Saffron House** | Srinagar, India | Producer | Export via Mumbai; customs via Jebel Ali. |
| **Alternative:** **Alfa Aesar / Thermo Fisher** | International | Reagent-grade | Small quantities for R&D; not cost-effective for production. |

### 2. Bergamot Oil (Bergaptene-Free)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Citrus Essential Oils Co.** | Calabria, Italy | Producer | Direct; best quality; MOQ 5kg. |
| **Fragrance World** | Dubai, UAE | Distributor | Stocks common citrus oils; local delivery. |
| **Gulf Chemicals** | Jeddah, Saudi Arabia | Distributor | Industrial quantities; negotiate for perfumery grade. |
| **Alternative:** **Bergamot Oil Italy Srl** | Italy | Specialty | FCF (bergaptene-free) certified; IFRA compliant. |

### 3. Pink Pepper EO
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Essential Oils of Africa** | Nairobi, Kenya | Producer | Direct source; wild-harvested. |
| **Fragrance World** | Dubai, UAE | Distributor | Regular stock; 1kg MOQ. |
| **Al Sharq Group** | Dubai, UAE | Trader | Sourcing from Peru/Chile; ask for COA. |

### 4. Cardamom EO
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Aromata Group** | Cochin, India | Producer | High-quality Indian cardamom; MOQ 5kg. |
| **Gulf Chemicals** | Jeddah, Saudi Arabia | Distributor | GCC stock; check for adulteration. |
| **Fragrance World** | Dubai, UAE | Distributor | Standard grade; good for R&D. |

### 5. Natural Oud Oil (Aquilaria crassna)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Ajmal Perfumes** | Dubai, UAE | Producer/Brand | Own oud plantations; sells raw oud oil to industry. |
| **Rasasi Perfumes** | Dubai, UAE | Producer | oud oil division; negotiate bulk. |
| **Abdul Samad Al Qurashi** | Riyadh, Saudi Arabia | Producer | Premium oud; high price; authentic. |
| **Arabian Oud** | Riyadh, Saudi Arabia | Producer | Industrial oud oil available. |
| **Alternative:** **Ensar Oud** | International | Specialty | Best-in-class; $3,000–$30,000/kg; direct from Southeast Asia. |
| **Alternative:** **FeelOud** | International | Specialty | Artisan oud; smaller batches. |

### 6. Taif Rose Otto
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Taif Rose Factory** | Taif, Saudi Arabia | Producer | Direct from source; seasonal (April–May harvest). |
| **Al Haramain** | Mecca, Saudi Arabia | Producer/Distributor | Stocks Taif rose; bulk orders. |
| **Fragrance World** | Dubai, UAE | Distributor | Regular stock; verify authenticity. |
| **Alternative:** **Bulgarian Rose** | Kazanlak, Bulgaria | Producer | If Taif unavailable; different terroir. |

### 7. Frankincense EO (Boswellia carterii)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Oman Lux** | Muscat, Oman | Producer | Direct from Dhofar region; best quality. |
| **Desert Aromatics** | Dubai, UAE | Distributor | Regular stock; COA available. |
| **Al Hashimi** | Dubai, UAE | Trader | Sourcing from Oman and Somalia; verify species. |

### 8. Australian Sandalwood EO
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Quintis (formerly Mt. Romance)** | Perth, Australia | Producer | Sustainable plantation; best quality. |
| **New Caledonia Sandalwood** | Nouméa, New Caledonia | Producer | Santalum austrocaledonicum; premium. |
| **Fragrance World** | Dubai, UAE | Distributor | Stocks common sandalwood; verify species. |
| **Alternative:** **Alba Grups** | India | Producer | Indian sandalwood; check CITES compliance. |

### 9. Vanilla Resinoid (Madagascar)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Symrise** | Dubai, UAE | Major Flavor/Fragrance | Local office; industrial quantities. |
| **Givaudan Middle East** | Dubai, UAE | Major Flavor/Fragrance | Account manager in Jebel Ali. |
| **Fragrance World** | Dubai, UAE | Distributor | Stocks vanilla absolute and resinoid. |
| **Alternative:** **Slovaquim** | Madagascar | Producer | Direct; best price; longer shipping. |

---

## SYNTHETIC AROMA CHEMICALS & ACCORDS

### 10. Oud Firbest (Firmenich)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Firmenich Middle East** | Dubai, UAE | Producer | Direct account; MOQ 5kg for synthetics. |
| **Givaudan Middle East** | Dubai, UAE | Producer | Alternative oud accords (Oud Synth). |
| **IFF Middle East** | Dubai, UAE | Producer | Oud-related specialties available. |
| **Fragrance World** | Dubai, UAE | Distributor | Small quantities for R&D. |

### 11. Ambroxan (Firmenich)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Firmenich Middle East** | Dubai, UAE | Producer | Direct; best pricing at scale. |
| **Givaudan Middle East** | Dubai, UAE | Producer | Ambrox DL alternative. |
| **Symrise Middle East** | Dubai, UAE | Producer | Ambroxan equivalents. |
| **Fragrance World** | Dubai, UAE | Distributor | 100g–1kg MOQ. |

### 12. Iso E Super (IFF)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **IFF Middle East** | Dubai, UAE | Producer | Direct account. |
| **Firmenich Middle East** | Dubai, UAE | Producer | Iso E Super available. |
| **Givaudan Middle East** | Dubai, UAE | Producer | Alternative woody boosters. |
| **Fragrance World** | Dubai, UAE | Distributor | Stock item. |

### 13. Cashmeran (IFF)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **IFF Middle East** | Dubai, UAE | Producer | Direct. |
| **Fragrance World** | Dubai, UAE | Distributor | 500g MOQ typical. |

### 14. Habanolide (Firmenich)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Firmenich Middle East** | Dubai, UAE | Producer | Direct. |
| **Givaudan Middle East** | Dubai, UAE | Producer | Alternative macrocyclic musks. |
| **Fragrance World** | Dubai, UAE | Distributor | Small quantities. |

### 15. Solar Amber Accord / Amber Xtreme
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Firmenich Middle East** | Dubai, UAE | Producer | Amber Xtreme direct. |
| **Givaudan Middle East** | Dubai, UAE | Producer | Amberwood alternatives. |
| **Fragrance World** | Dubai, UAE | Distributor | Pre-blended accords. |

### 16. Soft Leather Accord
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Givaudan Middle East** | Dubai, UAE | Producer | Leather specialties. |
| **IFF Middle East** | Dubai, UAE | Producer | Suederal, leather accords. |
| **Fragrance World** | Dubai, UAE | Distributor | Stock leather bases. |

### 17. Heliotropine (Givaudan)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Givaudan Middle East** | Dubai, UAE | Producer | Direct. |
| **Fragrance World** | Dubai, UAE | Distributor | 100g MOQ. |
| **Al Sharq Group** | Dubai, UAE | Trader | Chemical imports. |

### 18. Rose Oxide (Givaudan)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Givaudan Middle East** | Dubai, UAE | Producer | Direct. |
| **Fragrance World** | Dubai, UAE | Distributor | Small quantities. |

---

## BASE MATERIALS & SOLVENTS

### 19. DPG (Dipropylene Glycol)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **Dow Chemical Middle East** | Dubai, UAE | Producer | Industrial grade; specify perfumery grade. |
| **Brenntag Middle East** | Dubai, UAE | Distributor | Perfumery-grade DPG available. |
| **Gulf Chemicals** | Jeddah, Saudi Arabia | Distributor | Bulk pricing. |

### 20. Ethanol (Perfumery Grade, 96%)
| Supplier | Location | Type | Notes |
|----------|----------|------|-------|
| **SABIC** | Jubail, Saudi Arabia | Producer | Industrial ethanol; needs denaturation for cosmetic use. |
| **Gulf Chemicals** | Jeddah, Saudi Arabia | Distributor | Perfumery-grade ethanol; denatured. |
| **Brenntag Middle East** | Dubai, UAE | Distributor | Cosmetic-grade ethanol from Europe. |
| **Alternative:** **Alcohols Ltd (UK)** | International | Producer | Premium perfumery ethanol; shipped to GCC. |

---

## PACKAGING & BOTTLE SUPPLIERS (GCC)

| Supplier | Location | Products | Notes |
|----------|----------|----------|-------|
| **Crystal Clear Packaging** | Dubai, UAE | Glass bottles, caps | Custom perfume bottles; MOQ 1,000 units. |
| **Al Sharq Glass** | Dubai, UAE | Glass manufacturing | Local production; shorter lead times. |
| **Zignago Vetro Middle East** | Dubai, UAE | Luxury glass | Italian quality; GCC office. |
| **Gulf Packaging** | Jeddah, Saudi Arabia | Boxes, inserts | Custom packaging; local printing. |
| **Asian Packaging** | Dubai, UAE | Rigid boxes, foiling | Premium gift boxes; ribbon pulls. |

---

## MAJOR FRAGRANCE HOUSES WITH GCC OFFICES (Direct Raw Material Sourcing)

| Company | GCC Location | Contact Approach | Notes |
|---------|-------------|------------------|-------|
| **Givaudan** | Dubai, UAE | Account manager at Jebel Ali | Full range of naturals and synthetics. |
| **Firmenich** | Dubai, UAE | Dubai office | Premium synthetics; oud specialties. |
| **IFF (International Flavors & Fragrances)** | Dubai, UAE | Regional office | Large portfolio; competitive pricing. |
| **Symrise** | Dubai, UAE | Dubai office | Naturals and synthetics; good for vanilla. |
| **Mane** | Dubai, UAE | Middle East hub | Growing presence in GCC. |
| **Takasago** | Dubai, UAE | Regional rep | Japanese specialties; smaller MOQs. |

**How to approach:** Email the Dubai office with your company profile, intended volume, and ingredient list. These companies typically require a business registration and minimum annual spend ($10,000–$50,000) to open an account. For smaller startups, work through distributors like Fragrance World initially.

---

## GENERAL SOURCING STRATEGY FOR GCC STARTUPS

1. **Phase 1 (R&D):** Buy from Fragrance World Dubai or equivalent distributors in 100g–1kg quantities.
2. **Phase 2 (Pilot):** Open accounts with Givaudan/Firmenich/IFF Dubai for 5kg+ MOQs.
3. **Phase 3 (Production):** Negotiate direct contracts with producers (India for cardamom, Oman for frankincense, Taif for rose) for 50kg+ lots.
4. **Oud:** Always buy from GCC-based producers (Ajmal, Rasasi, Abdul Samad Al Qurashi) for authenticity and traceability.
5. **Shipping:** Use Jebel Ali Free Zone (Dubai) as your import hub. Most international suppliers ship there duty-free.
6. **Customs:** Saudi Arabia requires SFDA registration for imported fragrance ingredients. UAE is more flexible for R&D materials."""


@app.post("/api/generate-mock", response_model=GenerationResponse)
async def generate_mock_report(brief: FragranceBrief):
    """Returns a pre-written sample report for testing without an API key."""
    return GenerationResponse(report=MOCK_REPORT)


@app.post("/api/formulate-mock", response_model=FormulationResponse)
async def generate_mock_formulation(req: FormulationRequest):
    """Returns a pre-written sample formulation for testing."""
    return FormulationResponse(formulation=MOCK_FORMULATION)


@app.post("/api/suppliers-mock", response_model=SupplierResponse)
async def generate_mock_suppliers(req: SupplierRequest):
    """Returns a pre-written sample supplier directory for testing."""
    return SupplierResponse(suppliers=MOCK_SUPPLIERS)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
