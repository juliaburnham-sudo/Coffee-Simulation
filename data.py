import pygame
import sys
import os
from pathlib import Path

menu_options = [
    {"#": 1, "Item": "Drip coffee", "Price": 3.50, "COGS": 0.70, 
     "Considerations": "Easy prep, fastest service, need to keep hot"},
    {"#": 2, "Item": "Pourover coffee", "Price": 6.00, "COGS": 1.00, 
     "Considerations": "Slow prep, skill required, premium feel"},
    {"#": 3, "Item": "Cold brew", "Price": 5.50, "COGS": 1.40, 
     "Considerations": "Requires overnight prep, easy to serve"},
    {"#": 4, "Item": "Espresso no milk (shots, americano)", "Price": 3.50, "COGS": 0.60, 
     "Considerations": "Additional prep, machine required, crowd-pleaser"},
    {"#": 5, "Item": "Espresso with milk (latte, cappuccino)", "Price": 5.50, "COGS": 1.35, 
     "Considerations": "Additional prep and ingredients, machine required, crowd-pleaser"},
    {"#": 6, "Item": "Hot brewed tea", "Price": 3.00, "COGS": 0.50, 
     "Considerations": "Minimal prep, many flavor options, need hot water"},
    {"#": 7, "Item": "Iced brewed tea", "Price": 3.75, "COGS": 0.45, 
     "Considerations": "Requires overnight prep, easy to service"},
    {"#": 8, "Item": "Matcha", "Price": 6.75, "COGS": 1.80, 
     "Considerations": "Slow prep, skill required, premium feel, high demand w/ young crowds"},
    {"#": 9, "Item": "Hot chocolate", "Price": 3.75, "COGS": 0.95, 
     "Considerations": "Family favorite, easy prep, need hot water"},
    {"#": 10, "Item": "Bottled water (regular / sparkling)", "Price": [1.50, 3.00], "COGS": [0.55, 0.75], 
     "Considerations": "No prep required, ultra-fast service, takes up space, temp-sensitive"},
    {"#": 11, "Item": "Bottled lemonade", "Price": 3.50, "COGS": 0.85, 
     "Considerations": "No prep required, ultra-fast service, takes up space, temp-sensitive"},
    {"#": 12, "Item": "Bottled sports drink", "Price": 3.00, "COGS": 0.50, 
     "Considerations": "No prep required, ultra-fast service, takes up space, temp-sensitive"},
    {"#": 13, "Item": "Croissants (plain / ham & cheese)", "Price": [4.00, 5.00], "COGS": [2.00, 2.50], 
     "Considerations": "Varied demand, assume 20–30% waste, cannot be kept until next day"},
    {"#": 14, "Item": "Bagels (plain / with cream cheese)", "Price": [3.00, 3.75], "COGS": [1.00, 1.40], 
     "Considerations": "Varied demand, assume 10–20% waste, can be kept until next day"},
    {"#": 15, "Item": "Cookies", "Price": 3.00, "COGS": 1.10, 
     "Considerations": "Consistent demand, can be kept multiple days"},
    {"#": 16, "Item": "Muffins", "Price": 3.75, "COGS": 1.80, 
     "Considerations": "Volatile demand, assume 20–30% waste, can be kept multiple days"},
    {"#": 17, "Item": "Packaged chips", "Price": 2.50, "COGS": 0.80, 
     "Considerations": "Space requirements"},
    {"#": 18, "Item": "Protein bars", "Price": 3.00, "COGS": 1.10, 
     "Considerations": "N/A"}]
# ---------- DEMOGRAPHIC & DEMAND CONSTANTS ----------
DEMOS = ["college", "young_pro", "tourist", "family"]

# Per-location passerbys (7am–1pm) and demographic mix (fractions that sum to 1.0)
# Order MUST match CareerStartScreen.locations
LOC_STATS = [
    # Wall St & Broad
    {"passerby": 4200, "mix": {"college": 0.05, "young_pro": 0.75, "tourist": 0.10, "family": 0.10}},
    # Bryant Park
    {"passerby": 4800, "mix": {"college": 0.10, "young_pro": 0.60, "tourist": 0.20, "family": 0.10}},
    # Union Square
    {"passerby": 5200, "mix": {"college": 0.35, "young_pro": 0.35, "tourist": 0.15, "family": 0.15}},
    # Columbus Circle
    {"passerby": 3900, "mix": {"college": 0.10, "young_pro": 0.45, "tourist": 0.30, "family": 0.15}},
    # Washington Sq Park
    {"passerby": 4100, "mix": {"college": 0.55, "young_pro": 0.20, "tourist": 0.10, "family": 0.15}},
    # Met Museum Steps
    {"passerby": 3500, "mix": {"college": 0.10, "young_pro": 0.20, "tourist": 0.50, "family": 0.20}},
    # DUMBO Waterfront
    {"passerby": 3000, "mix": {"college": 0.15, "young_pro": 0.30, "tourist": 0.35, "family": 0.20}},
    # Hudson Yards Plaza
    {"passerby": 4300, "mix": {"college": 0.10, "young_pro": 0.65, "tourist": 0.15, "family": 0.10}},
    # Herald Square
    {"passerby": 4600, "mix": {"college": 0.20, "young_pro": 0.40, "tourist": 0.30, "family": 0.10}},
    # Rockefeller Center
    {"passerby": 5000, "mix": {"college": 0.10, "young_pro": 0.35, "tourist": 0.40, "family": 0.15}},
]

# Preference scores (0–100) for each demo by PRODUCT NAME (must cover all menu items).
# Feel free to tweak—these are sensible defaults for a morning cart.
PREF = {d: {} for d in DEMOS}

def base_prep_seconds(product_name: str) -> int:
    n = product_name.lower()
    # 10s group
    if ("bottled" in n) or ("cookies" in n) or ("muffins" in n) or ("packaged chips" in n) or ("protein bars" in n):
        return 10
    # 20s group
    if ("croissant" in n) or ("bagel" in n) or (n in ["drip coffee", "cold brew", "iced brewed tea"]):
        return 20
    # 60s group
    if n in ["pourover coffee", "hot brewed tea", "hot chocolate"]:
        return 60
    # 120s group
    if ("espresso" in n) or (n == "matcha"):
        return 120
    return 20

def prep_seconds_for(product_name: str, app=None) -> int:
    sec = base_prep_seconds(product_name)
    mult = style_speed_multiplier(app) if app is not None else 1.0
    # round up to keep constraint honest
    return int(max(1, round(sec * mult)))

def format_prep_short(seconds: int) -> str:
    # 10 → "10s", 60 → "1:00", 120 → "2:00"
    if seconds < 60:
        return f"{seconds}s"
    m, s = divmod(seconds, 60)
    return f"{m}:{s:02d}"

def _bulk(demo, mapping, default=45):
    # seed defaults
    for row in menu_options:
        PREF[demo][row["Item"]] = default
    # apply overrides
    PREF[demo].update(mapping)

def _resource_roots():
    roots = []

    # 1) Current working dir
    roots.append(Path.cwd())

    # 2) Directory of this script/module
    try:
        roots.append(Path(__file__).resolve().parent)
    except Exception:
        pass

    # 3) PyInstaller temp dir
    if hasattr(sys, "_MEIPASS"):
        roots.append(Path(sys._MEIPASS))

    # Deduplicate while preserving order
    seen = set(); uniq = []
    for r in roots:
        if r and r not in seen:
            uniq.append(r); seen.add(r)
    return uniq

def _dirs_to_search():
    roots = _resource_roots()
    subdirs = ["", "assets", "assets/carts"]
    out = []
    for root in roots:
        for sub in subdirs:
            out.append((root / sub).resolve())
    # dedupe
    seen = set(); uniq = []
    for p in out:
        if p not in seen:
            uniq.append(p); seen.add(p)
    return uniq

def make_placeholder(size=(640,360), text="MISSING"):
    w,h = size
    s = pygame.Surface(size, pygame.SRCALPHA)
    s.fill((230,230,230,255))
    pygame.draw.rect(s, (120,120,120), s.get_rect(), 4)
    try:
        f = pygame.font.SysFont("arial", 22, bold=True)
        label = f.render(text, True, (120,120,120))
        s.blit(label, label.get_rect(center=(w//2, h//2)))
    except Exception:
        pass
    return s

def load_cart_images(verbose=True):
    if pygame.display.get_surface() is None:
        print("[CARTS] ERROR: display not initialized. Call pygame.display.set_mode(...) BEFORE load_cart_images()", file=sys.stderr)

    names = [f"cart_{i}" for i in range(1,9)]
    exts  = [".png", ".PNG"]
    search_dirs = _dirs_to_search()

    if verbose:
        print(f"[CARTS] Working directory: {Path.cwd()}")
        print(f"[CARTS] Search roots (in order):")
        for d in search_dirs:
            try:
                contents = ", ".join(sorted(os.listdir(d))[:12])
                more = " …" if len(os.listdir(d)) > 12 else ""
            except Exception as e:
                contents, more = f"<unreadable: {e}>", ""
            print(f"         - {d}  [{contents}{more}]")

    imgs = []
    for name in names:
        found = None
        for d in search_dirs:
            for ext in exts:
                p = d / f"{name}{ext}"
                if p.exists():
                    found = p
                    break
            if found:
                break

        if not found:
            print(f"[CARTS] WARNING: {name}.png not found in any search dir.", file=sys.stderr)
            imgs.append(make_placeholder(text=name))
            continue

        try:
            img = pygame.image.load(str(found)).convert_alpha()
            if verbose:
                print(f"[CARTS] Loaded {found}  size={img.get_width()}x{img.get_height()}")
            imgs.append(img)
        except Exception as e:
            print(f"[CARTS] ERROR loading {found}: {e}", file=sys.stderr)
            imgs.append(make_placeholder(text=name))

    return imgs


def blit_contain(surface, image, dest_rect):
    """Scale image to fit inside dest_rect while preserving aspect; center it."""
    iw, ih = image.get_width(), image.get_height()
    if iw == 0 or ih == 0:  # safety
        return
    s = min(dest_rect.w / iw, dest_rect.h / ih)
    new = (max(1, int(iw * s)), max(1, int(ih * s)))
    scaled = pygame.transform.smoothscale(image, new)
    surface.blit(scaled, scaled.get_rect(center=dest_rect.center))
# College / HS
_bulk("college", {
    "Cold brew": 85, "Matcha": 82, "Espresso with milk (latte, cappuccino)": 78,
    "Iced brewed tea": 70, "Bottled sports drink": 62, "Cookies": 65, "Muffins": 60,
    "Protein bars": 55, "Hot chocolate": 52, "Drip coffee": 58, "Bottled water (regular / sparkling)": 60,
})
# Young professionals
_bulk("young_pro", {
    "Drip coffee": 88, "Espresso with milk (latte, cappuccino)": 84, "Cold brew": 80,
    "Espresso no milk (shots, americano)": 76, "Bagels (plain / with cream cheese)": 74,
    "Croissants (plain / ham & cheese)": 70, "Hot brewed tea": 60, "Protein bars": 58,
    "Bottled water (regular / sparkling)": 66,
})
# Tourists
_bulk("tourist", {
    "Bottled water (regular / sparkling)": 88, "Bottled lemonade": 78, "Hot chocolate": 72,
    "Cold brew": 64, "Espresso with milk (latte, cappuccino)": 66, "Cookies": 70,
    "Croissants (plain / ham & cheese)": 68, "Packaged chips": 55,
})
# Family / Other
_bulk("family", {
    "Hot chocolate": 84, "Bottled lemonade": 76, "Bottled water (regular / sparkling)": 80,
    "Bagels (plain / with cream cheese)": 75, "Muffins": 72, "Cookies": 70, "Hot brewed tea": 68,
    "Protein bars": 50, "Packaged chips": 58,
})

# ---------- Product categories ----------
DRINK_ITEMS = {
    "Drip coffee","Pourover coffee","Cold brew",
    "Espresso no milk (shots, americano)",
    "Espresso with milk (latte, cappuccino)",
    "Hot brewed tea","Iced brewed tea","Matcha","Hot chocolate",
    "Bottled water (regular / sparkling)","Bottled lemonade","Bottled sports drink",
}
FOOD_ITEMS = {
    "Croissants (plain / ham & cheese)","Bagels (plain / with cream cheese)",
    "Cookies","Muffins","Packaged chips","Protein bars",
}

# ---------- Asset loading (global) ----------
import os, sys
from pathlib import Path

# Where we’ll look (in order). Edit if you keep assets elsewhere.
ASSET_SEARCH_DIRS = [
    Path.cwd(),
    Path.cwd() / "assets",
    Path.cwd() / "assets" / "rewards",
]

def make_placeholder(size=(96, 96), text="MISSING"):
    s = pygame.Surface(size, pygame.SRCALPHA)
    s.fill((230, 230, 230))
    pygame.draw.rect(s, (120,120,120), s.get_rect(), 3)
    try:
        f = pygame.font.SysFont("arial", 16, bold=True)
        label = f.render(text, True, (120,120,120))
        s.blit(label, label.get_rect(center=(size[0]//2, size[1]//2)))
    except Exception:
        pass
    return s

# ---------- Gameplay tunables ----------
OPS_COST_PER_HOUR = 50
HOURS_MIN, HOURS_MAX = 5, 17              # 5am .. 5pm (inclusive)
HOURS_RANGE = list(range(HOURS_MIN, HOURS_MAX + 1))  # 13 hours

# Optional: add a "touristiness" hint to locations (0..1). If missing, default used.
# e.g., set LOC_STATS[i]["touristiness"] = 0.7 for Times Square, 0.2 for Midtown office core.

# Drink temperature categories (used for weather effects)
HOT_DRINKS = {
    "Drip coffee","Pourover coffee","Espresso no milk (shots, americano)",
    "Espresso with milk (latte, cappuccino)", "Hot brewed tea","Matcha","Hot Chocolate"
}
COLD_DRINKS = {
    "Cold brew","Iced brewed tea","Bottled water (regular / sparkling)",
    "Bottled lemonade","Bottled sports drink"
}

def clamp01(x): return max(0.0, min(1.0, float(x)))

# Hourly preference profiles per demographic for 5am..5pm (13 weights).
# Low demand outside windows; each list is normalized at load.
_DEMO_WEIGHTS_RAW = {
    "college":       [0.01,0.01,0.02,0.03,0.08,0.16,0.16,0.12,0.10,0.08,0.06,0.05,0.04],
    "young_pro":     [0.05,0.08,0.16,0.16,0.10,0.06,0.05,0.05,0.04,0.03,0.02,0.02,0.02],
    "tourist":       [0.01,0.02,0.03,0.08,0.12,0.16,0.16,0.12,0.10,0.08,0.06,0.04,0.02],
    "family_other":  [0.01,0.02,0.03,0.06,0.10,0.12,0.14,0.16,0.12,0.10,0.07,0.05,0.02],
}

# Normalize to sum=1
DEMO_HOURLY_WEIGHTS = {}
for k, arr in _DEMO_WEIGHTS_RAW.items():
    s = sum(arr) or 1.0
    DEMO_HOURLY_WEIGHTS[k] = [x / s for x in arr]

# Put this near your DEMO_HOURLY_WEIGHTS
DEMO_ALIAS = {
    # normalize many possible spellings to the 4 curve keys you defined
    "college": "college",
    "students": "college",

    "young_pro": "young_pro",
    "young-pro": "young_pro",
    "young_professionals": "young_pro",
    "professionals": "young_pro",

    "tourist": "tourist",
    "tourists": "tourist",

    "family": "family_other",
    "families": "family_other",
    "family_other": "family_other",
    "other": "family_other",
}

# ===== Management Styles =====
# Effects:
# - demand_mult: per-category or per-product demand multipliers (e.g., 1.15 = +15%)
# - speed_mult:  preparation speed multiplier applied to prep seconds (e.g., 1.10 = -10% speed -> +10% time)
# - ops_cost_per_hour: overrides fixed hourly operating cost if provided
# - community_bonus: +5% demand per revisit of the SAME location (revisit = visits > 1)
MANAGEMENT_STYLES = {
    "Quality First": {
        "demand_mult": {
            "matcha": 1.15,
            "espresso": 1.15,
        },
        "speed_mult": 1.10,   # -10% speed = +10% prep time
        "ops_cost_per_hour": None,
        "community_bonus": False,
        "icon": "assets/style_quality_first.png",
        "blurb": "+15% demand for Matcha & Espresso, -10% service speed",
    },
    "Community Builder": {
        "demand_mult": {},    # driven by revisit bonus below
        "speed_mult": 1.00,
        "ops_cost_per_hour": None,
        "community_bonus": True,
        "icon": "assets/style_community.png",
        "blurb": "+5% demand each time you revisit a location",
    },
    "Speed Specialist": {
        "demand_mult": {
            "drip": 1.20,
            "bottled": 1.20,
            "packaged_food": 1.20,   # cookies/muffins/chips/protein bars
            "other": 0.80,           # -20% for everything else
        },
        "speed_mult": 1.00,
        "ops_cost_per_hour": None,
        "community_bonus": False,
        "icon": "assets/style_speed.png",
        "blurb": "+20% demand for Drip, Bottled, Packaged; -20% all others",
    },
    "Lean Operations": {
        "demand_mult": {},
        "speed_mult": 1.00,
        "ops_cost_per_hour": 30,    # was 50
        "community_bonus": False,
        "icon": "assets/style_lean.png",
        "blurb": "Operating cost reduced to $30/hour",
    },
}

DEFAULT_OPS_COST_PER_HOUR = 50  # used unless style overrides

# ===== Product categorization helpers (used for demand multipliers) =====
def product_tags(name: str) -> set:
    n = name.lower()
    tags = set()
    # beverages (explicit buckets)
    if "espresso" in n:
        tags.add("espresso")
    if n == "matcha":
        tags.add("matcha")
    if n == "drip coffee":
        tags.add("drip")
    if n == "cold brew":
        tags.add("cold_brew")
    if n == "pourover coffee":
        tags.add("pourover")
    if n == "hot brewed tea":
        tags.add("hot_tea")
    if n == "hot chocolate":
        tags.add("hot_chocolate")
    if n == "iced brewed tea":
        tags.add("iced_tea")
    # bottled drinks
    if "bottled" in n:
        tags.add("bottled")
    # packaged foods
    if any(k in n for k in ["cookies", "muffins", "packaged chips", "protein bars"]):
        tags.add("packaged_food")
    # bagels/croissants are “other” by default
    return tags

def demand_multiplier_for(name: str, app) -> float:
    m = 1.0
    style_name = getattr(app, "selected_management", None)  # ← was selected_management
    if not style_name:
        return m
    style = MANAGEMENT_STYLES.get(style_name, {})

    tags = product_tags(name)
    dm = style.get("demand_mult", {})

    if style_name == "Speed Specialist":
        if "drip" in tags or "bottled" in tags or "packaged_food" in tags:
            if "drip" in tags:          m *= dm.get("drip", 1.0)
            if "bottled" in tags:       m *= dm.get("bottled", 1.0)
            if "packaged_food" in tags: m *= dm.get("packaged_food", 1.0)
        else:
            m *= dm.get("other", 1.0)
    else:
        if "espresso" in tags: m *= dm.get("espresso", 1.0)
        if "matcha"   in tags: m *= dm.get("matcha",   1.0)

    if style.get("community_bonus"):
        loc = getattr(app, "selected_location", 0) or 0
        visits = (getattr(app, "location_visits", {}).get(loc, 0))
        revisits = max(0, visits - 1)
        m *= (1.0 + 0.05 * revisits)

    return m

def style_speed_multiplier(app) -> float:
    style_name = getattr(app, "selected_management", None)  # ← was selected_management
    if not style_name: 
        return 1.0
    return MANAGEMENT_STYLES.get(style_name, {}).get("speed_mult", 1.0)

def effective_ops_cost_per_hour(app) -> int:
    DEFAULT_OPS_COST_PER_HOUR = 50
    style_name = getattr(app, "selected_management", None)  # ← was selected_management
    if style_name:
        v = MANAGEMENT_STYLES.get(style_name, {}).get("ops_cost_per_hour")
        if v is not None:
            return int(v)
    return DEFAULT_OPS_COST_PER_HOUR

def hourly_passers_by_for_location(loc_idx: int) -> list[float]:
    """
    Distribute location's daily passerby volume into 13 hourly buckets (5am..5pm)
    using the location's demographic mix. Handles alias keys safely.
    """
    loc = LOC_STATS[loc_idx]
    daily = float(loc.get("passerby", 0))
    mix_in = loc.get("mix", {})

    # normalize mix keys and ensure weights sum to 1
    mix = {}
    total = 0.0
    for k, v in mix_in.items():
        key = DEMO_ALIAS.get(k, k)  # map alias -> canonical
        if key in DEMO_HOURLY_WEIGHTS:
            mix[key] = mix.get(key, 0.0) + float(v)
            total += float(v)

    if total <= 0:
        # fallback: even split
        mix = {k: 0.25 for k in ("college", "young_pro", "tourist", "family_other")}
        total = 1.0

    # normalize to fractions (0..1)
    for k in list(mix.keys()):
        mix[k] = mix[k] / total

    # weighted hourly profile
    buckets = [0.0] * len(HOURS_RANGE)
    for key, pct in mix.items():
        w = DEMO_HOURLY_WEIGHTS.get(key)
        if not w:
            continue
        for i in range(len(buckets)):
            buckets[i] += pct * w[i]

    # scale to daily count
    s = sum(buckets) or 1.0
    return [daily * b / s for b in buckets]

def apply_special_considerations(loc_idx: int, flags: dict, demand_name: str, base_score: float) -> float:
    """
    Modify demand score by special conditions.
    - Rain: boosts HOT by +10%, reduces COLD by -10%, reduces traffic elsewhere (handled in buyers).
    Returns modified demand score (not buyers).
    """
    s = base_score
    if flags.get("rain", False):
        if demand_name in HOT_DRINKS:  s *= 1.10
        if demand_name in COLD_DRINKS: s *= 0.90
    # add more flags here (e.g., event, holiday) to bias certain products
    return s

def apply_special_to_hourly_passers(hourly: list[float], loc_idx: int, flags: dict) -> list[float]:
    """Modify hourly foot traffic by flags (rain hurts total, esp. touristy locations)."""
    if not flags: return hourly
    out = hourly[:]
    if flags.get("rain", False):
        t = LOC_STATS[loc_idx].get("touristiness", 0.5)  # 0..1
        # base 15% drop, plus up to +15% more if very touristy
        drop = 0.15 + 0.15 * clamp01(t)
        out = [max(0.0, h * (1.0 - drop)) for h in out]
    # add other flags here (e.g., big_event -> bump specific hours)
    return out

def load_png_by_name(filename: str) -> pygame.Surface:
    """Find filename in ASSET_SEARCH_DIRS, load as RGBA; returns placeholder if missing."""
    for base in ASSET_SEARCH_DIRS:
        for ext in ("", ".png", ".PNG"):  # allow passing with or without extension
            p = (base / (filename if filename.endswith(ext) else filename + ext)).resolve()
            if p.exists():
                try:
                    return pygame.image.load(str(p)).convert_alpha()
                except Exception as e:
                    print(f"[ASSET] ERROR loading {p}: {e}")
                    return make_placeholder(text="ERR")
    print(f"[ASSET] WARNING: {filename} not found in {ASSET_SEARCH_DIRS}")
    return make_placeholder(text="MISSING")

# ---------- Rewards: image map (edit filenames to match your actual PNGs) ----------
REWARD_IMAGE_MAP = {
    # cart cosmetics
    "cart_1": "cart_1.png",
    "cart_2": "cart_2.png",
    "cart_3": "cart_3.png",
    "cart_4": "cart_4.png",
    "cart_5": "cart_5.png",
    "cart_6": "cart_6.png",
    "cart_7": "cart_7.png",
    "cart_8": "cart_8.png",

    # perks / boosts (examples — rename to match your PNGs)
    "double_points": "coupon icon.png",
    "service_boost": "discount icon.png",
    "promo_bundle":  "promo_bundle_icon.png",
    "rain_gear":     "loyalty_up.png",
}

def demand_score_for_product(product_name: str, mix: dict) -> float:
    """Weighted preference (0..100) for a product given a demographic mix."""
    return sum(mix[d] * PREF[d][product_name] for d in DEMOS)

def capture_rate_from_avg_score(avg_score: float) -> float:
    """Same capture function used in the sim (clamped)."""
    cr = 0.10 + 0.05 * ((avg_score - 50.0) / 50.0)
    return max(0.03, min(0.22, cr))

def simulate_selection_totals(loc_idx: int, product_indices: list[int]):
    """Return (tot_qty, tot_rev, tot_cogs, tot_profit, buyers) for a location + product set."""
    loc = LOC_STATS[loc_idx]
    passerby, mix = loc["passerby"], loc["mix"]

    # payload for selected products
    prods = []
    scores = []
    for idx in product_indices:
        name = menu_options[idx]["Item"]
        price = float(_avg_or_first(menu_options[idx]["Price"]))
        cogs  = float(_avg_or_first(menu_options[idx]["COGS"]))
        prods.append((name, price, cogs))
        scores.append(demand_score_for_product(name, mix))

    avg_score = sum(scores)/max(1,len(scores))
    capture = capture_rate_from_avg_score(avg_score)
    buyers  = int(round(passerby * capture))

    total_score = max(1e-6, sum(scores))
    qtys = [int(round(buyers * (s/total_score))) for s in scores]

    tot_qty = tot_rev = tot_cogs = 0
    for (name, price, cogs), q in zip(prods, qtys):
        tot_qty  += q
        tot_rev  += q * price
        tot_cogs += q * cogs
    tot_profit = tot_rev - tot_cogs
    return tot_qty, tot_rev, tot_cogs, tot_profit, buyers

def simulate_selection_hourly(loc_idx: int, product_indices: list[int], flags: dict,
                              open_start: int, open_end: int, app):
    """
    Hour-by-hour simulation. Returns:
    hourly_rows: list of dict {hour, buyers, qtys[], rev, cogs, profit, utilization}
    totals: dict qty, rev, cogs, profit
    """
    # Hourly base traffic by location & demo mix
    base_hourly = hourly_passers_by_for_location(loc_idx)
    hourly = apply_special_to_hourly_passers(base_hourly, loc_idx, flags)

    # bounds
    i0 = max(0, open_start - HOURS_MIN)
    i1 = min(len(HOURS_RANGE)-1, open_end - HOURS_MIN)
    hours = list(range(i0, i1+1))

    # product payload
    loc = LOC_STATS[loc_idx]; mix = loc["mix"]
    prods = []
    scores = []
    for idx in product_indices:
        name = menu_options[idx]["Item"]
        price = float(_avg_or_first(menu_options[idx]["Price"]))
        cogs  = float(_avg_or_first(menu_options[idx]["COGS"]))
        prods.append((idx, name, price, cogs))

        # STYLE DEMAND: use selected style multipliers
        base = demand_score_for_product(name, mix) * demand_multiplier_for(name, app)
        scores.append(apply_special_considerations(loc_idx, flags, name, base))

    hourly_rows = []
    total_qty = total_rev = total_cogs = 0

    for h in hours:
        hour_pp = hourly[h]
        avg_score = sum(scores)/max(1,len(scores))
        capture = capture_rate_from_avg_score(avg_score)
        buyers = int(round(hour_pp * capture))

        tot_score = max(1e-6, sum(scores))
        qtys = [int(round(buyers * (s / tot_score))) for s in scores]

        # --- Time capacity cap: 3600 seconds per hour (STYLE SPEED APPLIED) ---
        cap_sec = 3600
        needed_sec = 0
        for (idx, name, price, cogs), q in zip(prods, qtys):
            needed_sec += q * prep_seconds_for(name, app)

        if needed_sec > cap_sec:
            scale = cap_sec / max(1, needed_sec)
            qtys = [int(round(q * scale)) for q in qtys]

        # utilization AFTER scaling
        used_sec = 0
        for (idx, name, price, cogs), q in zip(prods, qtys):
            used_sec   += q * prep_seconds_for(name, app)
        utilization = min(1.0, used_sec / cap_sec)

        # P&L
        rev = cgs = 0.0
        for (idx, name, price, cogs), q in zip(prods, qtys):
            rev += q * price
            cgs += q * cogs
        pr = rev - cgs

        hourly_rows.append({
            "hour": HOURS_RANGE[h],
            "buyers": buyers,
            "qtys": qtys,
            "rev": rev,
            "cogs": cgs,
            "profit": pr,
            "utilization": utilization
        })
        total_qty += sum(qtys); total_rev += rev; total_cogs += cgs

    totals = {"qty": total_qty, "rev": total_rev, "cogs": total_cogs}
    return hourly_rows, totals

def greedy_best_products_for_location(loc_idx: int, k: int = 8) -> list[int]:
    """
    Fast heuristic: rank all products by (weighted_demand * margin) for this location's mix,
    then pick the top-k. This closely tracks the full optimum but in O(N log N).
    """
    mix = LOC_STATS[loc_idx]["mix"]
    scored = []
    for i, row in enumerate(menu_options):
        name = row["Item"]
        price = float(_avg_or_first(row["Price"]))
        cogs  = float(_avg_or_first(row["COGS"]))
        margin = max(0.0, price - cogs)
        score  = demand_score_for_product(name, mix) * margin
        scored.append((score, i))
    scored.sort(reverse=True)
    return [i for _, i in scored[:k]]

    """
    Best across ALL locations + best 8 products (greedy). Returned profit for one day.
    """
    best = 0.0
    for loc_idx in range(len(LOC_STATS)):
        top8 = greedy_best_products_for_location(loc_idx, 8)
        _, _, _, profit, _ = simulate_selection_totals(loc_idx, top8)
        best = max(best, profit)
    return best

def possible_profits_for_day(app, open_start=None, open_end=None):
    """
    Returns a list of dicts covering all locations and K=1..7 products:
      {"loc_idx": int, "k": int, "products": [indices], "profit": float, "rev": float, "cogs": float, "buyers": int}
    Factors in the selected management style, hours, and ops cost override.
    """
    if open_start is None:
        open_start = int(getattr(app, "open_start", HOURS_MIN))
    if open_end is None:
        open_end = int(getattr(app, "open_end", HOURS_MIN + 6))

    flags = getattr(app, "flags_today", {}) or {}
    results = []
    ops_per_hour = effective_ops_cost_per_hour(app)
    hours_open = max(0, int(open_end) - int(open_start))
    ops_cost = int(ops_per_hour * hours_open)

    for loc_idx in range(len(LOC_STATS)):
        for k in range(1, 8):  # 1..7 products
            topk = greedy_best_products_for_location(loc_idx, k)
            hourly_rows, totals = simulate_selection_hourly(
                loc_idx, topk, flags, open_start, open_end, app
            )
            profit = float(totals.get("rev", 0.0)) - float(totals.get("cogs", 0.0)) - ops_cost
            results.append({
                "loc_idx": loc_idx,
                "k": k,
                "products": topk,
                "profit": profit,
                "rev": totals.get("rev", 0.0),
                "cogs": totals.get("cogs", 0.0),
                "buyers": sum(hr.get("buyers", 0) for hr in hourly_rows),
            })
    return results

def best_possible_profit_for_day(app=None, open_start=None, open_end=None) -> float:
    """
    Max profit across all locations and K=1..7 products,
    using style effects, selected hours, and ops cost.
    """
    if app is None:
        # Back-compat (very old call sites): fall back to old behavior
        best = 0.0
        for loc_idx in range(len(LOC_STATS)):
            top8 = greedy_best_products_for_location(loc_idx, 8)
            _, _, _, profit, _ = simulate_selection_totals(loc_idx, top8)
            best = max(best, profit)
        return best

    best = 0.0
    for row in possible_profits_for_day(app, open_start=open_start, open_end=open_end):
        best = max(best, row["profit"])
    return best

def points_from_efficiency(eff: float) -> int:

    """
    Slightly non-linear scaling (anchor points):
      70% -> ~50 pts, 80% -> ~100 pts, 90% -> ~200 pts, 100% -> up to ~400 pts.
    """
    e = max(0.0, min(1.0, eff))
    if e < 0.7:
        pts = 50 * (e / 0.7) ** 2
    elif e < 0.8:
        pts = 50 + 50 * ((e - 0.7) / 0.1) ** 1.3
    elif e < 0.9:
        pts = 100 + 100 * ((e - 0.8) / 0.1) ** 1.3
    else:
        pts = 200 + 200 * ((e - 0.9) / 0.1) ** 1.3
    return int(min(400, round(pts)))

# Simple helpers for numbers that may be lists (e.g., bottled water price range)
def _avg_or_first(x):
    return (x[0] + x[-1]) / 2 if isinstance(x, list) else x

def marginal_profits(item1, item2, item3, item4, item5, item6, item7, item8):
    """
    Takes 8 integers corresponding to menu item numbers (1–18)
    and returns a list of marginal profits for each item.
    """
    item_numbers = [item1, item2, item3, item4, item5, item6, item7, item8]
    profits = []
    
    for num in item_numbers:
        # find the dictionary entry with matching item number
        entry = next((x for x in menu_options if x["#"] == num), None)
        if entry:
            profit = entry["Price"] - entry["COGS"]
            profits.append(round(profit, 2))
        else:
            profits.append(None)  # handles invalid item numbers
    
    return profits
class TextInput:
    def __init__(self, rect, text="", max_len=30, font=None):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.max_len = max_len
        self.font = font or FONT
        self.active = False
        self.caret_visible = True
        self.caret_timer = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.active = self.rect.collidepoint(event.pos)
        if not self.active:
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.active = False
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_ESCAPE:
                self.active = False
            else:
                if event.unicode and len(self.text) < self.max_len and 32 <= ord(event.unicode) <= 126:
                    self.text += event.unicode

    def update(self, dt_ms):
        self.caret_timer += dt_ms
        if self.caret_timer > 500:
            self.caret_timer = 0
            self.caret_visible = not self.caret_visible

    def draw(self, surface):
        pygame.draw.rect(surface, pygame.Color(255,255,255), self.rect, border_radius=10)
        pygame.draw.rect(surface, pygame.Color(0,0,0,60), self.rect, 2, border_radius=10)
        t = self.font.render(self.text, True, pygame.Color(30,30,30))
        surface.blit(t, (self.rect.x+10, self.rect.y + (self.rect.h - t.get_height())//2))
        # caret
        if self.active and self.caret_visible:
            cx = self.rect.x + 10 + t.get_width() + 2
            cy = self.rect.y + 10
            pygame.draw.line(surface, pygame.Color(30,30,30), (cx, cy), (cx, self.rect.bottom-10), 2)

def loyalty_rank_from_points(total_points_earned: int) -> str:
    """
    Rank thresholds (interpreting your bands):
    D: < 2,500
    C: 2,500–4,999
    B: 5,000–9,999
    A: 10,000–19,999
    S: 20,000+
    """
    p = int(total_points_earned)
    if p >= 20000: return "S"
    if p >= 10000: return "A"
    if p >= 5000:  return "B"
    if p >= 2500:  return "C"
    return "D"

class RangeSlider:
    """
    Two-handle horizontal slider for integer hours (e.g., 5..17).
    left/right arrows: drag handles, click track to jump nearest.
    """
    def __init__(self, rect, min_val, max_val, v0, v1, step=1, on_change=None):
        self.rect = pygame.Rect(rect)
        self.min = min_val; self.max = max_val; self.step = step
        self.v0 = v0; self.v1 = v1
        self.on_change = on_change
        self._drag = None  # "low" or "high"
        self.handle_w = 14

    def _val_to_x(self, v):
        t = (v - self.min) / (self.max - self.min)
        return int(self.rect.x + t * self.rect.w)

    def _x_to_val(self, x):
        t = clamp01((x - self.rect.x) / max(1, self.rect.w))
        v = self.min + t * (self.max - self.min)
        # snap to step
        v = round(v / self.step) * self.step
        return int(max(self.min, min(self.max, v)))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.rect.collidepoint((mx,my)):
                # decide nearest handle
                hx0, hx1 = self._val_to_x(self.v0), self._val_to_x(self.v1)
                self._drag = "low" if abs(mx-hx0) <= abs(mx-hx1) else "high"
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._drag:
                self._drag = None
                return True
        elif event.type == pygame.MOUSEMOTION and self._drag:
            mx, my = event.pos
            v = self._x_to_val(mx)
            if self._drag == "low":
                self.v0 = min(v, self.v1)
            else:
                self.v1 = max(v, self.v0)
            if self.on_change: self.on_change(self.v0, self.v1)
            return True
        return False

    def draw(self, surface):
        # track
        pygame.draw.rect(surface, (220,220,220), self.rect, border_radius=6)
        # range fill
        x0, x1 = self._val_to_x(self.v0), self._val_to_x(self.v1)
        sel = pygame.Rect(min(x0,x1), self.rect.y, abs(x1-x0), self.rect.h)
        pygame.draw.rect(surface, (180,220,255), sel, border_radius=6)
        # handles
        for x in (x0, x1):
            pygame.draw.rect(surface, (30,144,255), (x- self.handle_w//2, self.rect.y-4, self.handle_w, self.rect.h+8), border_radius=6)

pygame.init()
pygame.display.set_caption("Coffee Game Demo")

# ---------------------------
# Config / placeholders
# ---------------------------
W, H = 1200, 700
CLOCK = pygame.time.Clock()
FPS = 60
POINTS_START = 2000
SCREEN = pygame.display.set_mode((W, H))  # must come first
CART_IMAGES = load_cart_images(verbose=True)  # then load

# Replace these with your real files if you have them:
PROFILE_IMG_PATH = Path("profile pic.png")  # appears above the Profile button
LOGO_IMG_PATH = Path("logo.png")  # appears above the Profile button
BG_IMG_PATHS = [Path("gtruck 1.png"), Path("gtruck 2.png")]  # cycles like a GIF

BG_SWAP_MS = 300  # 0.2 seconds

FONT = pygame.font.SysFont("arial", 28, bold=True)
TWFR_FONT = pygame.font.SysFont("arial", 24)
SMALL_FONT = pygame.font.SysFont("arial", 20)
TINY_FONT = pygame.font.SysFont("arial", 16)
TITLE_FONT = pygame.font.SysFont("arial", 44, bold=True)

# Colors
WHITE = pygame.Color("white")
BLACK = pygame.Color("black")
GRAY = pygame.Color(220, 220, 220)
DARK = pygame.Color(35, 35, 35)
PRIMARY = pygame.Color(30, 144, 255)
PRIMARY_HOVER = pygame.Color(65, 170, 255)
GLASS = (255, 255, 255, 80)

# ---------------------------
# Helpers
# ---------------------------

def load_image_or_placeholder(path: Path, size, kind="profile", index=0):
    """
    Attempts to load an image and scale it to 'size'.
    If not found, returns a generated placeholder Surface.
    """
    if path.exists():
        img = pygame.image.load(str(path)).convert_alpha()
        return pygame.transform.smoothscale(img, size)

    # Placeholder surfaces
    surf = pygame.Surface(size, pygame.SRCALPHA)
    if kind == "profile":
        surf.fill((240, 240, 240))
        pygame.draw.rect(surf, (210, 210, 210), surf.get_rect(), border_radius=16)
        # silhouette icon
        cx, cy = size[0] // 2, size[1] // 2
        pygame.draw.circle(surf, (180, 180, 180), (cx, cy - 20), 35)
        pygame.draw.rect(surf, (180, 180, 180), (cx - 45, cy + 10, 90, 70), border_radius=18)
    else:
        # background placeholder: subtle patterns
        base = [(30, 144, 255), (50, 205, 50), (255, 140, 0)][index % 3]
        surf.fill(base)
        # diagonal stripes
        stripe = pygame.Surface((size[0], size[1]), pygame.SRCALPHA)
        for x in range(-size[1], size[0], 40):
            pygame.draw.line(stripe, (255, 255, 255, 60), (x, 0), (x + size[1], size[1]), 16)
        surf.blit(stripe, (0, 0))
    return surf
def render_wrapped(text, font, color, max_width):
    """Return a surface rendering wrapped text within max_width."""
    words = text.split()
    lines, line = [], ""
    for w in words:
        test = (line + " " + w).strip()
        if font.size(test)[0] <= max_width or not line:
            line = test
        else:
            lines.append(line)
            line = w
    if line:
        lines.append(line)

    surf = pygame.Surface((max_width, sum(font.get_height() + 6 for _ in lines)), pygame.SRCALPHA)
    y = 0
    for ln in lines:
        img = font.render(ln, True, color)
        surf.blit(img, (0, y))
        y += font.get_height() + 6
    return surf
def blit_alpha(target, source, pos, alpha):
    """Blit with global alpha."""
    temp = source.copy()
    temp.set_alpha(alpha)
    target.blit(temp, pos)

class Scrollbar:
    """
    Vertical scrollbar with:
      - track_rect: where the scrollbar lives (inside a panel)
      - viewport_h: visible content height
      - content_h: total inner content height (can be <= viewport_h)
    Supports: mouse wheel, track clicks (page up/down), and dragging the thumb.
    """
    def __init__(self, track_rect: pygame.Rect, viewport_h: int, content_h: int):
        self.track = track_rect
        self.viewport_h = max(1, viewport_h)
        self.content_h = max(1, content_h)
        self.offset = 0  # pixels from top of content
        self.dragging = False
        self.drag_delta = 0
        self._recalc_thumb()

    def set_content(self, viewport_h: int, content_h: int):
        self.viewport_h = max(1, viewport_h)
        self.content_h = max(1, content_h)
        self.offset = max(0, min(self.offset, self.max_offset()))
        self._recalc_thumb()

    def max_offset(self) -> int:
        return max(0, self.content_h - self.viewport_h)

    def _recalc_thumb(self):
        travel_h = self.track.h
        # thumb size proportional to visible fraction; enforce a min size
        visible_frac = min(1.0, self.viewport_h / self.content_h) if self.content_h > 0 else 1.0
        thumb_h = max(40, int(travel_h * visible_frac))
        self.thumb = pygame.Rect(self.track.x - 3, self.track.y, self.track.w + 6, thumb_h)  # slightly wider for easier drag
        # place thumb based on offset
        self._sync_thumb_to_offset()

    def _sync_thumb_to_offset(self):
        if self.max_offset() == 0:
            self.thumb.top = self.track.top
            return
        travel = self.track.h - self.thumb.h
        rel = self.offset / self.max_offset()
        self.thumb.top = int(self.track.top + rel * travel)

    def _sync_offset_to_thumb(self):
        travel = self.track.h - self.thumb.h
        if travel <= 0:
            self.offset = 0
            return
        rel = (self.thumb.top - self.track.top) / travel
        self.offset = int(rel * self.max_offset())

    def page(self, direction: int):
        """direction: +1 down, -1 up"""
        step = int(self.viewport_h * 0.9)
        self.offset = max(0, min(self.offset + direction * step, self.max_offset()))
        self._sync_thumb_to_offset()

    def wheel(self, dy_units: int):
        """dy_units: +1 up / -1 down (we’ll map mouse wheel into these units)"""
        step = 40
        self.offset = max(0, min(self.offset - dy_units * step, self.max_offset()))
        self._sync_thumb_to_offset()

    def handle_event(self, event, mouse_pos) -> bool:
        """Return True if the scrollbar consumed the event."""
        mx, my = mouse_pos

        # Pygame 2 wheel
        if event.type == pygame.MOUSEWHEEL:
            # Note: event.y>0 is up
            if self.track.collidepoint((mx, my)):
                self.wheel(event.y)
                return True

        # Legacy wheel: buttons 4/5
        if event.type == pygame.MOUSEBUTTONDOWN and event.button in (4, 5):
            if self.track.collidepoint((mx, my)):
                dy = 1 if event.button == 4 else -1
                self.wheel(dy)
                return True

        # Dragging
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.thumb.collidepoint((mx, my)):
                self.dragging = True
                self.drag_delta = my - self.thumb.top
                return True
            # Click track to page
            if self.track.collidepoint((mx, my)):
                if my < self.thumb.top:
                    self.page(-1)
                elif my > self.thumb.bottom:
                    self.page(+1)
                return True

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False

        if event.type == pygame.MOUSEMOTION and self.dragging:
            new_top = my - self.drag_delta
            new_top = max(self.track.top, min(new_top, self.track.bottom - self.thumb.h))
            self.thumb.top = new_top
            self._sync_offset_to_thumb()
            return True

        return False

    def draw(self, surface):
        # Track
        pygame.draw.rect(surface, (220, 220, 220), self.track, border_radius=8)
        # Thumb
        pygame.draw.rect(surface, (160, 160, 160), self.thumb, border_radius=10)

class Button:
    def __init__(self, rect, text, on_click, base_color=PRIMARY, hover_color=PRIMARY_HOVER):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.on_click = on_click
        self.base_color = base_color
        self.hover_color = hover_color

    def draw(self, surface):
        mouse_over = self.rect.collidepoint(pygame.mouse.get_pos())
        color = self.hover_color if mouse_over else self.base_color
        pygame.draw.rect(surface, color, self.rect, border_radius=18)
        pygame.draw.rect(surface, (0, 0, 0, 40), self.rect, width=2, border_radius=18)

        label = FONT.render(self.text, True, WHITE)
        surface.blit(label, label.get_rect(center=self.rect.center))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click()
class ActionButton(Button):

    
    """Button with enable/disable behavior."""
    def __init__(self, rect, text, on_click, base_color=PRIMARY, hover_color=PRIMARY_HOVER, disabled_color=pygame.Color(150, 150, 150)):
        super().__init__(rect, text, on_click, base_color, hover_color)
        self.disabled_color = disabled_color
        self.enabled = True

    def draw(self, surface):
        if not self.enabled:
            color = self.disabled_color
        else:
            mouse_over = self.rect.collidepoint(pygame.mouse.get_pos())
            color = self.hover_color if mouse_over else self.base_color
        pygame.draw.rect(surface, color, self.rect, border_radius=18)
        pygame.draw.rect(surface, (0, 0, 0, 40), self.rect, width=2, border_radius=18)
        label = FONT.render(self.text, True, WHITE)
        surface.blit(label, label.get_rect(center=self.rect.center))

    def handle_event(self, event):
        if not self.enabled:
            return
        super().handle_event(event)

# ---------------------------
# Screens
# ---------------------------

class BaseScreen:
    def __init__(self, app):
        self.app = app

    def update(self, dt): ...
    def draw(self): ...
    def handle_event(self, event): ...

class HomeScreen(BaseScreen):
    def __init__(self, app):
        super().__init__(app)

        # Layout numbers based on sketch
        margin = 30
        hud_rect = pygame.Rect(margin, margin, W - margin * 2, H - margin * 2)

        self.hud_rect = hud_rect

        # Profile image above button (upper-left)
        self.profile_img_size = (160, 160)
        self.profile_img = load_image_or_placeholder(PROFILE_IMG_PATH, self.profile_img_size, "profile")

        profile_img_pos = (hud_rect.x + 26, hud_rect.y + 26)
        self.profile_img_rect = pygame.Rect(profile_img_pos, self.profile_img_size)

        # logo
        self.logo_img_size = (450, 160)
        self.logo_img = load_image_or_placeholder(LOGO_IMG_PATH, self.logo_img_size, "logo")

        logo_img_pos = (hud_rect.x + 350, hud_rect.y + 20)
        self.logo_img_rect = pygame.Rect(logo_img_pos, self.logo_img_size)

        # Buttons at bottom: events (left), play (center), rewards (right), profile under image
        button_w, button_h = 190, 64
        gap = 36
        bottom_y = hud_rect.bottom - button_h - 26

        self.btn_events = Button(
            rect=(hud_rect.x + 180, bottom_y, button_w, button_h),
            text="EVENTS",
            on_click=lambda: self.app.set_screen(EventsScreen(self.app)),
        )
        self.btn_play = Button(
            rect=(hud_rect.centerx - button_w // 2, bottom_y, button_w, button_h),
            text="PLAY",
            on_click=lambda: self.app.set_screen(PlayScreen(self.app)),
        )
        self.btn_rewards = Button(
            rect=(hud_rect.right - 180 - button_w, bottom_y, button_w, button_h),
            text="REWARDS",
            on_click=lambda: self.app.set_screen(RewardsScreen(self.app)),
        )
        self.btn_profile = Button(
            rect=(self.profile_img_rect.x, self.profile_img_rect.bottom + 10, 160, 48),
            text="PROFILE",
            on_click=lambda: self.app.set_screen(ProfileScreen(self.app)),
        )

        self.buttons = [self.btn_profile, self.btn_events, self.btn_play, self.btn_rewards]

        # Background "GIF" frames
        self.bg_frames = []
        for i, p in enumerate(BG_IMG_PATHS):
            self.bg_frames.append(load_image_or_placeholder(p, (W, H), kind="bg", index=i))
        self.bg_index = 0
        self.last_swap = pygame.time.get_ticks()

    def update(self, dt):
        # Cycle background every BG_SWAP_MS
        now = pygame.time.get_ticks()
        if now - self.last_swap >= BG_SWAP_MS:
            self.bg_index = (self.bg_index + 1) % len(self.bg_frames)
            self.last_swap = now

    def handle_event(self, event):
        for b in self.buttons:
            b.handle_event(event)

    def draw(self):
        # Background loop
        SCREEN.blit(self.bg_frames[self.bg_index], (0, 0))

        # Big rounded container (like your frame)
        #pygame.draw.rect(SCREEN, (255, 255, 255, 18), self.hud_rect, border_radius=26)
        # create a translucent glass card
        glass = pygame.Surface(self.hud_rect.size, pygame.SRCALPHA)
        glass.fill(GLASS)
        SCREEN.blit(glass, self.hud_rect)

        # Light border
        pygame.draw.rect(SCREEN, (0, 0, 0, 50), self.hud_rect, width=3, border_radius=26)

        # Title hint (optional)
        #title = TITLE_FONT.render("Coffee Cart Simulator", True, DARK)
        #SCREEN.blit(title, (self.hud_rect.centerx - title.get_width() // 2, self.hud_rect.y + 20))

        # Profile image
        SCREEN.blit(self.profile_img, self.profile_img_rect)
        # Profile image
        SCREEN.blit(self.logo_img, self.logo_img_rect)

        # Buttons
        for b in self.buttons:
            b.draw(SCREEN)

class RewardsScreen(BaseScreen):
    """
    Scrollable rewards catalog:
      - Each reward references an image by key via REWARD_IMAGE_MAP
      - 2-column card grid with picture, title, cost, description, and 'Exchange' button
      - Deducts points and applies unlocks/perks
    """
    def __init__(self, app):
        super().__init__(app)
        # state defaults
        if not hasattr(self.app, "points"): self.app.points = 0
        if not hasattr(self.app, "unlocked_carts"): self.app.unlocked_carts = set([0,1,2,3])

        # Fonts
        self.F_MAIN  = globals().get("FONT")
        self.F_TITLE = globals().get("TITLE_FONT", self.F_MAIN)
        self.F_SMALL = globals().get("SMALL_FONT", self.F_MAIN)
        self.F_TINY  = globals().get("TINY_FONT",  self.F_MAIN)

        # Back button
        self.btn_back = ActionButton((W - 350,20, 120, 45), "‹  BACK", on_click=self.go_back)

        # Viewport + scrollbar
        margin = 28
        self.catalog_panel = pygame.Rect(margin, 90, W - margin*2, H - 150)
        # leave 14px on the right for the scrollbar
        self.vp = self.catalog_panel.inflate(-(20+18), -20)
        self.scrollbar = Scrollbar(
            track_rect=pygame.Rect(self.catalog_panel.right - 22, self.vp.y, 10, self.vp.h),
            viewport_h=self.vp.h,
            content_h=self.vp.h  # temporary; updated after laying out cards
        )

        # Load images once (full size), also prepare thumbnails for cards
        self.images = {k: load_png_by_name(v) for k, v in REWARD_IMAGE_MAP.items()}
        self.thumb_cache = {}  # key -> scaled surface, filled on-demand

        # Reward catalog (edit/extend freely)
        # kind: 'cart' applies unlock, 'perk' toggles a flag on app (example)
        self.REWARD_ITEMS = [
            {"key": "cart_5", "title": "Cart Style #5", "desc": "Unlock a new cart look!", "cost": 120, "kind": "cart", "cart_index": 4},
            {"key": "cart_6", "title": "Cart Style #6", "desc": "Unlock a new cart look!", "cost": 140, "kind": "cart", "cart_index": 5},
            {"key": "cart_7", "title": "Cart Style #7", "desc": "Unlock a new cart look!", "cost": 160, "kind": "cart", "cart_index": 6},
            {"key": "cart_8", "title": "Cart Style #8", "desc": "Unlock a new cart look!", "cost": 180, "kind": "cart", "cart_index": 7},

            {"key": "double_points", "title": "$5 Store Credit", "desc": "Enjoy $5 of goodies on us! (limit 1 per week)", "cost": 1500, "kind": "perk", "flag": "perk_double_points_days", "amount": 1},
            {"key": "service_boost", "title": "20%-Off Token", "desc": "Take 20 percent off of your next order", "cost": 600, "kind": "perk", "flag": "perk_service_boost_days", "amount": 1},
            {"key": "promo_bundle",  "title": "Breakfast Bundle", "desc": "Get a free cookie with your next coffee purchase", "cost": 500, "kind": "perk", "flag": "perk_promo_bundle_days", "amount": 1},
            {"key": "rain_gear",     "title": "XP Boost", "desc": "Earn double points on your next game", "cost": 100,  "kind": "perk", "flag": "perk_rain_negate", "amount": 1},
        ]

        # Layout the card grid (2 columns)
        self.card_rects = []  # list of dicts {idx, rect, img_rect, btn_rect}
        self._layout_cards()

        # Toast
        self._toast_text = ""
        self._toast_ms = 0
        self._toast_rect = pygame.Rect(0, 0, 560, 54)
        self._toast_rect.center = (W//2, H - 90)

    # ---------- layout / utils ----------
    def _thumb(self, key: str, size=(96, 96)) -> pygame.Surface:
        if key in self.thumb_cache: return self.thumb_cache[key]
        img = self.images.get(key) or make_placeholder(size, "MISSING")
        thumb = pygame.transform.smoothscale(img, size)
        self.thumb_cache[key] = thumb
        return thumb

    def _layout_cards(self):
        cols = 2
        gutter = 16
        card_w = (self.vp.w - gutter) // cols
        card_h = 150

        self.card_rects.clear()
        x0, y = self.vp.x, self.vp.y
        for i, item in enumerate(self.REWARD_ITEMS):
            c = i % cols
            if c == 0 and i > 0:
                # new row every 2 items
                y += card_h + gutter
            x = x0 + c * (card_w + gutter)

            rect = pygame.Rect(x, y, card_w, card_h)
            img_rect = pygame.Rect(rect.x + 14, rect.y + 14, 96, 96)
            btn_rect = pygame.Rect(rect.right - 140, rect.bottom - 50, 120, 36)

            self.card_rects.append({"idx": i, "rect": rect, "img_rect": img_rect, "btn_rect": btn_rect})

        # update scrollbar content height
        if self.card_rects:
            last = self.card_rects[-1]["rect"]
            content_h = (last.bottom + 14) - self.vp.y
        else:
            content_h = self.vp.h
        self.scrollbar.set_content(self.vp.h, max(self.vp.h, content_h))

    def toast(self, text, ms=1200):
        self._toast_text, self._toast_ms = text, ms

    # ---------- navigation ----------
    def go_back(self):
        self.app.set_screen(HomeScreen(self.app))

    # ---------- events ----------
    def handle_event(self, event):
        # back & esc
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.go_back(); return
        self.btn_back.handle_event(event)

        mx, my = pygame.mouse.get_pos()

        # Scrollbar first
        if self.scrollbar.track.collidepoint((mx, my)):
            if self.scrollbar.handle_event(event, (mx, my)):
                return

        # Wheel over viewport
        if event.type == pygame.MOUSEWHEEL and self.vp.collidepoint((mx, my)):
            self.scrollbar.wheel(event.y); return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button in (4,5) and self.vp.collidepoint((mx,my)):
            self.scrollbar.wheel(1 if event.button == 4 else -1); return

        # Click exchange buttons
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for cr in self.card_rects:
                btn = cr["btn_rect"].copy(); btn.y -= self.scrollbar.offset
                if btn.collidepoint((mx, my)):
                    self._try_exchange(cr["idx"])
                    break

    def _try_exchange(self, item_idx: int):
        item = self.REWARD_ITEMS[item_idx]
        cost = item["cost"]

        # check already unlocked (for carts)
        if item["kind"] == "cart":
            cart_i = item["cart_index"]
            if cart_i in self.app.unlocked_carts:
                self.toast("Already unlocked."); return

        if self.app.points < cost:
            self.toast("Not enough points."); return

        # apply effect
        if item["kind"] == "cart":
            self.app.unlocked_carts.add(item["cart_index"])
            self.app.points -= cost
            self.toast("Cart unlocked!")
        elif item["kind"] == "perk":
            flag = item["flag"]; amt = item.get("amount", 1)
            cur = getattr(self.app, flag, 0)
            setattr(self.app, flag, cur + amt)
            self.app.points -= cost
            self.toast("Perk applied!")

    def update(self, dt):
        if self._toast_ms > 0:
            self._toast_ms -= dt

    # ---------- draw ----------
    def draw(self):
        SCREEN.set_clip(None)
        SCREEN.fill((245, 247, 250))

        # header
        SCREEN.blit(self.F_TITLE.render("Rewards", True, DARK), (160, 24))
        pts = self.F_SMALL.render(f"Points: {self.app.points}", True, DARK)
        SCREEN.blit(pts, (W - 200, 30))
        self.btn_back.draw(SCREEN)

        # panel
        pygame.draw.rect(SCREEN, WHITE, self.catalog_panel, border_radius=16)
        pygame.draw.rect(SCREEN, (0,0,0,60), self.catalog_panel, width=2, border_radius=16)

        # clip to viewport for card list
        old = SCREEN.get_clip(); SCREEN.set_clip(self.vp)

        for cr in self.card_rects:
            rect = cr["rect"].copy(); rect.y -= self.scrollbar.offset
            img_rect = cr["img_rect"].copy(); img_rect.y -= self.scrollbar.offset
            btn_rect = cr["btn_rect"].copy(); btn_rect.y -= self.scrollbar.offset

            if rect.bottom < self.vp.top or rect.top > self.vp.bottom:
                continue  # skip off-screen

            item = self.REWARD_ITEMS[cr["idx"]]
            key, title, desc, cost = item["key"], item["title"], item["desc"], item["cost"]

            # card bg
            pygame.draw.rect(SCREEN, (252,252,252), rect, border_radius=12)
            pygame.draw.rect(SCREEN, (0,0,0,40), rect, width=1, border_radius=12)

            # image
            SCREEN.blit(self._thumb(key), img_rect)

            # title / desc
            SCREEN.blit(self.F_MAIN.render(title, True, DARK), (img_rect.right + 12, rect.y + 12))
            desc_surf = render_wrapped(desc, self.F_TINY, pygame.Color(80,80,80), rect.w - (img_rect.w + 12 + 16))
            SCREEN.blit(desc_surf, (img_rect.right + 12, rect.y + 38))

            # cost
            SCREEN.blit(self.F_SMALL.render(f"Cost: {cost} pts", True, DARK), (rect.x + 16, rect.bottom - 44))

            # exchange button
            pygame.draw.rect(SCREEN, (235, 245, 255), btn_rect, border_radius=8)
            pygame.draw.rect(SCREEN, (30,144,255), btn_rect, width=2, border_radius=8)
            btxt = self.F_SMALL.render("Exchange", True, (30,144,255))
            SCREEN.blit(btxt, btxt.get_rect(center=btn_rect.center))

            # lock overlay for carts already unlocked
            if item["kind"] == "cart":
                locked = (item["cart_index"] not in self.app.unlocked_carts)
                if not locked:
                    badge = self.F_TINY.render("Unlocked", True, (40,140,40))
                    SCREEN.blit(badge, (btn_rect.x - 96, btn_rect.y + 8))

        SCREEN.set_clip(old)

        # scrollbar
        self.scrollbar.draw(SCREEN)

        # toast
        if self._toast_ms > 0:
            pygame.draw.rect(SCREEN, (0,0,0,150), self._toast_rect, border_radius=10)
            msg = self.F_SMALL.render(self._toast_text, True, WHITE)
            SCREEN.blit(msg, msg.get_rect(center=self._toast_rect.center))

class PlayScreen(BaseScreen):
    """
    Play screen:
      • Left panel: 4 management styles (image slot + title + description, radio select)
      • Right: big cart preview from PNGs cart_1..cart_8
      • Bottom-right: 8 cart style buttons (2x4) with thumbnails; locks respected
      • Start Career → CareerStartScreen, persisting selections on app
    """
    def __init__(self, app):
        super().__init__(app)

        # ---------- persistent app state defaults ----------
        if not hasattr(self.app, "selected_management"):
            self.app.selected_management = None  # 0..3
        if not hasattr(self.app, "selected_cart_style"):
            self.app.selected_cart_style = 0      # 0..7
        if not hasattr(self.app, "unlocked_carts"):
            self.app.unlocked_carts = set([0,1,2,3])  # first 4 unlocked by default

        self.style_names = list(MANAGEMENT_STYLES.keys())
        self.style_idx = self.style_names.index(self.app.selected_management) if self.app.selected_management in self.style_names else 0
        self.style_icons = {}

        for style_name in MANAGEMENT_STYLES.keys():
            try:
                # derive filename automatically (e.g. "speed_specialist.png")
                file_name = f"{style_name.lower().replace(' ', '_')}_icon.png"
                self.style_icons[style_name] = pygame.image.load(file_name).convert_alpha()
            except Exception as e:
                print(f"icon not found for {style_name}: {e}")
                self.style_icons[style_name] = None  # fallback if not found

        # ---------- fonts ----------
        self.F_MAIN  = globals().get("FONT")
        self.F_TITLE = globals().get("TITLE_FONT", self.F_MAIN)
        self.F_SMALL = globals().get("SMALL_FONT", self.F_MAIN)
        self.F_TINY  = globals().get("TINY_FONT",  self.F_MAIN)

        # Back button (top-left)
        self.btn_back = ActionButton(
        (W - 160, 18, 120, 44), "‹  BACK",
        on_click=self.go_back)

        # ---------- management styles data ----------
        # (You can tune copy later; these are placeholders.)
        self.mgmt_styles = [
            {
                "title": "Speed Runner",
                "desc": "Prioritize fast service, shorter lines. (+service, baseline quality)",
            },
            {
                "title": "Quality First",
                "desc": "Meticulous prep & premium feel. (higher demand for espresso/matcha)",
            },
            {
                "title": "Promo Guru",
                "desc": "Aggressive promos & bundles. (boosts traffic conversion)",
            },
            {
                "title": "Community Builder",
                "desc": "Chatty & loyal locals. (repeat customers + social buzz)",
            },
        ]

        # ---------- layout ----------
        margin = 28
        gutter = 24

        # Left panel (management)
        self.left_panel = pygame.Rect(margin, margin + 80, 470, H - margin*2 - 100)

        # Right top (cart preview)
        self.preview_rect = pygame.Rect(self.left_panel.right + gutter, margin + 60, W - (self.left_panel.right + gutter) - margin, 310)

        # Right bottom (cart style grid)
        grid_top = self.preview_rect.bottom + 42
        self.grid_area = pygame.Rect(self.preview_rect.x + 65, grid_top, self.preview_rect.w, 160)

        # Management option rows (image + text)
        self.mgmt_rows = []
        row_h = 110
        for i, s in enumerate(self.mgmt_styles):
            y = self.left_panel.y + 18 + i * row_h
            img_rect  = pygame.Rect(self.left_panel.x + 14, y, 84, 84)     # placeholder portrait slot
            radio_rect= pygame.Rect(img_rect.right + 12, y + 8, 22, 22)
            title_pos = (radio_rect.right + 10, y + 2)
            desc_box  = pygame.Rect(title_pos[0], y + 30, self.left_panel.w - (title_pos[0] - self.left_panel.x) - 16, 60)
            self.mgmt_rows.append({
                "idx": i,
                "img_rect": img_rect,
                "radio_rect": radio_rect,
                "title_pos": title_pos,
                "desc_box": desc_box,
            })

        # Cart style buttons (2 rows × 4 cols)
        self.cart_buttons = []
        bw, bh = 112, 78
        gap_x, gap_y = 18, 14
        start_x = self.grid_area.x
        start_y = self.grid_area.y
        for i in range(8):
            r, c = divmod(i, 4)
            rect = pygame.Rect(start_x + c*(bw+gap_x), start_y + r*(bh+gap_y), bw, bh)
            self.cart_buttons.append((i, rect))

        # Thumbnails
        thumb_w, thumb_h = 96, 58
        self.cart_thumbs = [
            pygame.transform.smoothscale(img, (thumb_w, thumb_h)) for img in CART_IMAGES
        ]

        # Start button
        self.btn_start = ActionButton(
            (W - 280, H - 70, 240, 56),
            "START CAREER",
            on_click=self.start_career
        )

        # tiny toast
        self._toast_text = ""
        self._toast_ms = 0
        self._toast_rect = pygame.Rect(0,0,520,54)
        self._toast_rect.center = (W//2, H - 110)


    # ---------- helpers ----------
    def toast(self, text, ms=1200):
        self._toast_text, self._toast_ms = text, ms

    def go_back(self):
        # Simple: return to Home. If you maintain a nav stack, pop instead.
            self.app.set_screen(HomeScreen(self.app))

    # ---------- events ----------
    def handle_event(self, event):
        # start career button
        self.btn_start.handle_event(event)

        # Esc shortcut
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.go_back(); return

        # Allow the button to consume clicks
        self.btn_back.handle_event(event)

# ... existing code (start button, selecting styles, etc.)


        # select management style
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            x, y = 30, 140
            for i, name in enumerate(self.style_names):
                r = pygame.Rect(x , y+ i*80, 460, 60)
                if r.collidepoint(mx, my):
                    # AFTER (use the actual list you're rendering/clicking):
                    self.style_idx = i
                    self.app.selected_management = self.style_names[i]

            # select cart style
            for idx, rect in self.cart_buttons:
                    if rect.collidepoint((mx, my)):
                        if idx in self.app.unlocked_carts:
                            self.app.selected_cart_style = idx
                        else:
                            self.toast("Locked — unlock on Rewards!")
                        break

    def update(self, dt):
        # enable start only if both chosen
        #maintain enable state
        self.btn_start.enabled = (
            bool(getattr(self.app, "selected_management", None)) and
            (getattr(self.app, "selected_cart_style", 0) in range(8))
)
        ok = (self.app.selected_management is not None) and (self.app.selected_cart_style is not None)
        self.btn_start.enabled = ok

        if self._toast_ms > 0:
            self._toast_ms -= dt

    # ---------- navigation ----------
    def start_career(self):
        if self.app.selected_management is None:
            print ("uhhh")
            self.toast("Pick a management style to continue")
            return
        if self.app.selected_cart_style not in range(8):
            self.toast("Pick a cart style to continue")
            return
        self.app.set_screen(CareerStartScreen(self.app))

    # ---------- draw ----------
    def draw(self):
        SCREEN.fill((245,247,250))

        # Header
        SCREEN.blit(self.F_TITLE.render("New Career", True, DARK), (28, 18))

        SCREEN.blit(self.F_MAIN.render("Select Management Style", True, DARK), (28, 100))

        x, y = 30, 140
        for i, name in enumerate(self.style_names):
            # Create horizontal row layout instead of stacked boxes
            row_y = y + i * 80  # vertical spacing between rows

            # Base container for hover/click area
            r = pygame.Rect(x, row_y, 460, 60)
            pygame.draw.rect(SCREEN, (245, 245, 245), r, border_radius=12)
            pygame.draw.rect(SCREEN, (60, 60, 60), r, 2 if i == self.style_idx else 1, border_radius=12)

            # Draw icon on the left
            ico = self.style_icons.get(name)
            if ico:
                SCREEN.blit(pygame.transform.smoothscale(ico, (48, 48)), (r.x + 10, r.y + 6))

            # Draw NAME label next to icon
            cap = SMALL_FONT.render(name, True, (30, 30, 30))
            SCREEN.blit(cap, (r.x + 70, r.y + 10))

            # Draw description text to the right of name
            blurb = TINY_FONT.render(MANAGEMENT_STYLES[name]["blurb"], True, (80, 80, 80))
            SCREEN.blit(blurb, (r.x + 70, r.y + 35))

            # Draw selection box on far right
            box_size = 20
            box_x = r.right - box_size - 15
            box_y = r.centery - box_size // 2
            pygame.draw.rect(SCREEN, (255, 255, 255), (box_x, box_y, box_size, box_size))
            pygame.draw.rect(SCREEN, (60, 60, 60), (box_x, box_y, box_size, box_size), 2)

            # Fill box if selected
            if i == self.style_idx:
                pygame.draw.rect(SCREEN, (60, 60, 60), (box_x + 4, box_y + 4, box_size - 8, box_size - 8))

        # Right: cart preview
        pygame.draw.rect(SCREEN, WHITE, self.preview_rect, border_radius=16)
        pygame.draw.rect(SCREEN, (0,0,0,60), self.preview_rect, width=2, border_radius=16)
        SCREEN.blit(self.F_MAIN.render("Select Cart Style", True, DARK), (self.preview_rect.x, self.preview_rect.y - 40))

        sel = max(0, min(7, self.app.selected_cart_style))

        pygame.draw.rect(SCREEN, (240,240,255), self.preview_rect, border_radius=16)  # light fill
        pygame.draw.rect(SCREEN, (0,0,0,80), self.preview_rect, width=2, border_radius=16)
        blit_contain(SCREEN, CART_IMAGES[self.app.selected_cart_style], self.preview_rect)
        #blit_contain(SCREEN, CART_IMAGES[sel], self.preview_rect)

        # Cart style grid
        for idx, rect in self.cart_buttons:
            locked = idx not in self.app.unlocked_carts
            is_sel = (idx == sel)

            pygame.draw.rect(SCREEN, (245,245,245), rect, border_radius=10)
            pygame.draw.rect(SCREEN, (0,0,0,60), rect, width=2, border_radius=10)

            # thumbnail centered
            thumb = self.cart_thumbs[idx]
            SCREEN.blit(thumb, thumb.get_rect(center=rect.center))

            if is_sel:
                pygame.draw.rect(SCREEN, (30,144,255), rect.inflate(6,6), width=3, border_radius=12)

            if locked:
                overlay = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
                overlay.fill((0,0,0,120))
                SCREEN.blit(overlay, rect.topleft)
                lock = self.F_TINY.render("LOCK", True, WHITE)
                SCREEN.blit(lock, lock.get_rect(center=rect.center))

        # Start button
        self.btn_start.draw(SCREEN)

        # ... after drawing header/background
        self.btn_back.draw(SCREEN)

        # tiny toast
        if self._toast_ms > 0:
            pygame.draw.rect(SCREEN, (0,0,0,150), self._toast_rect, border_radius=10)
            msg = self.F_SMALL.render(self._toast_text, True, WHITE)
            SCREEN.blit(msg, msg.get_rect(center=self._toast_rect.center))

class SimpleSection(BaseScreen):
    """Used for Profile / Events / Play / Rewards placeholder screens."""
    NAME = "SECTION"

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.set_screen(HomeScreen(self.app))

    def draw(self):
        SCREEN.fill((20, 20, 24))
        label = TITLE_FONT.render(self.NAME, True, WHITE)
        hint = FONT.render("Press Esc to return Home", True, GRAY)
        SCREEN.blit(label, label.get_rect(center=(W // 2, H // 2 - 20)))
        SCREEN.blit(hint, hint.get_rect(center=(W // 2, H // 2 + 30)))

class CareerStartScreen(BaseScreen):
    """
    Day planner with two independently scrollable panels (each has its own visible scrollbar):
      • Left: Special considerations
      • Right-Top: Locations (radio, select 1)
      • Right-Bottom: Products (checkbox, select up to 8)
      • First-visit grey overlay w/ “Sounds good!” button
      • “Set Out!” → DayResultsScreen (placeholder)
    """
    def __init__(self, app):
        super().__init__(app)

        # ---- app state fallbacks ----
        if not hasattr(self.app, "day"): self.app.day = 1
        if not hasattr(self.app, "weekdays"): self.app.weekdays = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
        if not hasattr(self.app, "seen_career_intro"): self.app.seen_career_intro = False
        if not hasattr(self.app, "selected_location"): self.app.selected_location = None
        if not hasattr(self.app, "selected_products"): self.app.selected_products = []

        # Special considerations state
        self.flags = {"rain": False}   # extend later: "event": False, "holiday": False, etc.

        # Hours slider (default: 7am–1pm like before)
        self.open_start = 7
        self.open_end   = 13
        self.hours_slider = RangeSlider(
            rect=(50, 400, 340, 18),
            min_val=HOURS_MIN, max_val=HOURS_MAX,
            v0=self.open_start, v1=self.open_end,
            on_change=lambda a,b: setattr(self, "open_start", a) or setattr(self, "open_end", b)
        )


        # ---- fonts w/ fallbacks ----
        self.F_MAIN  = globals().get("FONT")
        self.F_TITLE = globals().get("TITLE_FONT", self.F_MAIN)
        self.F_SMALL = globals().get("SMALL_FONT", self.F_MAIN)
        self.F_TINY  = globals().get("TINY_FONT",  self.F_MAIN)

        # ---- intro overlay ----
        self.show_intro = not self.app.seen_career_intro
        self.intro_rect = pygame.Rect(0, 0, 660, 270)
        self.intro_rect.center = (W // 2, H // 2)
        self.btn_intro = ActionButton(
            (self.intro_rect.centerx - 140, self.intro_rect.bottom - 64, 280, 50),
            "Sounds good!",
            on_click=self.dismiss_intro
        )

        # ---- layout ----
        self.margin = 30
        self.header_y = 30 + self.margin

        self.left_x = 44
        self.left_w = 360

        self.right_x = self.left_x + self.left_w + 36
        self.right_w = W - self.right_x - 36

        # Panels
        self.loc_panel   = pygame.Rect(self.right_x, self.header_y + 40, self.right_w, 200)
        gap_above = 35
        bottom_margin = 90
        prod_h = max(220, H - (self.loc_panel.bottom + gap_above) - bottom_margin)
        self.prod_panel  = pygame.Rect(self.right_x, self.loc_panel.bottom + gap_above, self.right_w, prod_h)

        # Inner viewports (clip areas)
        self.loc_vp  = self.loc_panel.inflate(-(20+18), -20)  # leave space on right for scrollbar
        self.prod_vp = self.prod_panel.inflate(-(20+18), -20)

        # Scroll offsets will come from scrollbars
        self.max_products = 8

        # ---- data ----
        self.locations = [
            ("Wall St & Broad",        "Financial District, morning rush"),
            ("Bryant Park",            "Commuters + office workers"),
            ("Union Square",           "Students & shoppers"),
            ("Columbus Circle",        "Tourists + locals"),
            ("Washington Sq Park",     "NYU crowd"),
            ("Met Museum Steps",       "Museum traffic"),
            ("DUMBO Waterfront",       "Strollers & photos"),
            ("Hudson Yards Plaza",     "Office/lunch crowd"),
            ("Herald Square",          "Penn Station spillover"),
            ("Rockefeller Center",     "Tourists & office workers"),
        ]

        pool = [
            "Rain expected — hot drinks ↑, foot traffic ↓",
            "Sunny & warm — cold drinks ↑",
            "Nearby event — demand spike at 10–11 AM",
            "Transit delay — commuter spike at 9:30",
            "Local WFH day — office workers ↓",
            "Vendor inspection at open — slower service",
            "Street work nearby — foot traffic ↓",
            "Tour bus drop-off — tourists in waves",
        ]
        import random
        random.seed(pygame.time.get_ticks())
        self.considerations = random.sample(pool, 3)

        # products from menu_options
        self.products = []
        default_desc = {
            "Drip coffee": "Classic hot brew",
            "Pourover coffee": "Hand-brewed cup",
            "Cold brew": "Smooth, overnight steep",
            "Espresso no milk (shots, americano)": "Quick caffeine hit",
            "Espresso with milk (latte, cappuccino)": "Creamy espresso drinks",
            "Hot brewed tea": "Assorted teas, hot",
            "Iced brewed tea": "Chilled teas",
            "Matcha": "Whisked green tea",
            "Hot chocolate": "Rich cocoa",
            "Bottled water (regular / sparkling)": "Grab-and-go",
            "Bottled lemonade": "Sweet & tart",
            "Bottled sports drink": "Electrolytes boost",
            "Croissants (plain / ham & cheese)": "Buttery pastry",
            "Bagels (plain / with cream cheese)": "NYC classic",
            "Cookies": "Freshly baked",
            "Muffins": "Assorted flavors",
            "Packaged chips": "Salty snack",
            "Protein bars": "On-the-go fuel",
        }
        for i, row in enumerate(menu_options):
            self.products.append({
                "idx": i,
                "name": row["Item"],
                "price": row["Price"],  # float or list
                "cogs":  row["COGS"],   # float or list
                "desc": default_desc.get(row["Item"], "Popular item."),
            })

        # ---- geometry: locations (2 columns) ----
        self.loc_rows = []
        loc_row_h = 66
        cols = 2
        col_w = (self.loc_vp.w - 12) // cols
        base_y = self.loc_vp.y + 8
        for i, (title, desc) in enumerate(self.locations):
            r = i // cols
            c = i % cols
            x = self.loc_vp.x + 6 + c * col_w
            y = base_y + r * loc_row_h
            box = pygame.Rect(x, y, 24, 24)
            self.loc_rows.append({
                "idx": i, "box": box, "title": title, "desc": desc,
                "title_pos": (x + 36, y - 4),
                "desc_pos":  (x + 36, y + 20),
            })
        loc_content_h = (self.loc_rows[-1]["box"].bottom + 12) - self.loc_vp.y if self.loc_rows else 0

        # ---- geometry: products (2 columns) ----
        self.prod_rows = []
        p_row_h = 64
        pcols = 2
        pcol_w = (self.prod_vp.w - 12) // pcols
        base_y = self.prod_vp.y + 8
        for i, p in enumerate(self.products):
            r = i // pcols
            c = i % pcols
            x = self.prod_vp.x + 6 + c * pcol_w
            y = base_y + r * p_row_h
            box = pygame.Rect(x, y, 24, 24)
            self.prod_rows.append({
                "idx": p["idx"], "box": box,
                "name_pos": (x + 36, y - 4),
                "meta_pos": (x + 36, y + 20),
            })
        prod_content_h = (self.prod_rows[-1]["box"].bottom + 12) - self.prod_vp.y if self.prod_rows else 0

        # ---- scrollbars (visible) ----
        # Place tracks on the right side inside each panel
        self.loc_scrollbar  = Scrollbar(
            track_rect=pygame.Rect(self.loc_panel.right - 22, self.loc_vp.y, 10, self.loc_vp.h),
            viewport_h=self.loc_vp.h, content_h=max(self.loc_vp.h, loc_content_h)
        )
        self.prod_scrollbar = Scrollbar(
            track_rect=pygame.Rect(self.prod_panel.right - 22, self.prod_vp.y, 10, self.prod_vp.h),
            viewport_h=self.prod_vp.h, content_h=max(self.prod_vp.h, prod_content_h)
        )

        # ---- selections ----
        self.selected_location = self.app.selected_location
        self.selected_products = set(self.app.selected_products)

        # ---- buttons ----
        self.btn_setout = ActionButton((W // 2 - 160, H - 70, 320, 56), "SET OUT!", on_click=self.set_out)

        # ---- toast ----
        self.toast_text = ""
        self.toast_ms = 0
        self.toast_rect = pygame.Rect(0, 0, 560, 56)
        self.toast_rect.center = (W // 2, H - 80)

    # ---------- helpers ----------
    def dismiss_intro(self):
        self.show_intro = False
        self.app.seen_career_intro = True

    def _price_text(self, x):
        if isinstance(x, list): return f"${x[0]:.2f}–${x[-1]:.2f}"
        return f"${x:.2f}"

    def _cogs_text(self, x):
        if isinstance(x, list): return f"${x[0]:.2f}–${x[-1]:.2f}"
        return f"${x:.2f}"

    def toast(self, text, ms=1200):
        self.toast_text, self.toast_ms = text, ms

    # ---------- events ----------
    def handle_event(self, event):
        # overlay eats events except its own button
        if self.show_intro:
            self.btn_intro.handle_event(event)
            return

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.set_screen(HomeScreen(self.app))
            return

        mx, my = pygame.mouse.get_pos()

        # Example: click on a simple rain checkbox (place its rect near your Special Considerations title)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            """"if self.rain_checkbox_rect.collidepoint((mx,my)):
                self.flags["rain"] = not self.flags["rain"]"""

        # Slider
        self.hours_slider.handle_event(event)
        # Send event to the scrollbar under cursor first
        consumed = False
        if self.loc_scrollbar.track.collidepoint((mx, my)):
            consumed = self.loc_scrollbar.handle_event(event, (mx, my))
        elif self.prod_scrollbar.track.collidepoint((mx, my)):
            consumed = self.prod_scrollbar.handle_event(event, (mx, my))

        # Also allow wheel scrolling when cursor is over the viewports
        if not consumed:
            if event.type == pygame.MOUSEWHEEL:
                if self.loc_vp.collidepoint((mx, my)):
                    self.loc_scrollbar.wheel(event.y); consumed = True
                elif self.prod_vp.collidepoint((mx, my)):
                    self.prod_scrollbar.wheel(event.y); consumed = True
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (4, 5):
                dy = 1 if event.button == 4 else -1
                if self.loc_vp.collidepoint((mx, my)):
                    self.loc_scrollbar.wheel(dy); consumed = True
                elif self.prod_vp.collidepoint((mx, my)):
                    self.prod_scrollbar.wheel(dy); consumed = True

        if consumed:
            return

        # Clicks inside scrolled lists
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Locations (radio)
            if self.loc_vp.collidepoint((mx, my)):
                for row in self.loc_rows:
                    r = row["box"].copy()
                    r.y -= self.loc_scrollbar.offset
                    if r.collidepoint((mx, my)):
                        self.selected_location = row["idx"]
                        break
            # Products (checkbox)
            if self.prod_vp.collidepoint((mx, my)):
                for pr in self.prod_rows:
                    r = pr["box"].copy()
                    r.y -= self.prod_scrollbar.offset
                    if r.collidepoint((mx, my)):
                        idx = pr["idx"]
                        if idx in self.selected_products:
                            self.selected_products.remove(idx)
                        else:
                            if len(self.selected_products) < self.max_products:
                                self.selected_products.add(idx)
                            else:
                                self.toast(f"Limit {self.max_products} items.")
                        break

        # Set out
        self.btn_setout.handle_event(event)

    # ---------- update ----------
    def update(self, dt):
   
        self.btn_setout.enabled = (self.selected_location is not None and len(self.selected_products) > 0)
        if self.toast_ms > 0:
            self.toast_ms -= dt

        # (if window resizes or content changes you could call .set_content() again)

    # ---------- draw ----------
    def draw(self):
        SCREEN.set_clip(None)  # hard reset any stale clipping
        SCREEN.fill((245, 247, 250))

        # Header
        day_str = f"Day {self.app.day}  ({self.app.weekdays[(self.app.day-1)%7]})"
        SCREEN.blit(self.F_TITLE.render(day_str, True, DARK), (self.left_x, self.header_y - 14))

        # Left: Special considerations
        SCREEN.blit(self.F_MAIN.render("Special considerations", True, DARK), (self.left_x, self.header_y + 80))
        y = self.header_y + 130
        for i, s in enumerate(self.considerations, 1):
            SCREEN.blit(self.F_MAIN.render(f"{i}. ", True, DARK), (self.left_x, y))
            wrapped = render_wrapped(s, self.F_SMALL, pygame.Color(60, 60, 60), self.left_w - 30)
            SCREEN.blit(wrapped, (self.left_x + 26, y))
            y += wrapped.get_height() + 8

        # ---- Locations panel ----
        pygame.draw.rect(SCREEN, WHITE, self.loc_panel, border_radius=22)
        pygame.draw.rect(SCREEN, (0,0,0,60), self.loc_panel, width=2, border_radius=22)
        SCREEN.blit(self.F_SMALL.render("Location (select 1)", True, DARK),
                    (self.loc_panel.x + 18, self.loc_panel.y - 28))

        old_clip = SCREEN.get_clip()
        SCREEN.set_clip(self.loc_vp)
        for row in self.loc_rows:
            box = row["box"].copy()
            box.y -= self.loc_scrollbar.offset
            title_pos = (row["title_pos"][0], row["title_pos"][1] - self.loc_scrollbar.offset)
            desc_pos  = (row["desc_pos"][0],  row["desc_pos"][1]  - self.loc_scrollbar.offset)

            pygame.draw.rect(SCREEN, (232,232,232), box, border_radius=6)
            pygame.draw.rect(SCREEN, (0,0,0,60), box, width=2, border_radius=6)
            if self.selected_location == row["idx"]:
                pygame.draw.rect(SCREEN, PRIMARY, box.inflate(-6, -6), border_radius=4)

            SCREEN.blit(self.F_SMALL.render(row["title"], True, DARK), title_pos)
            SCREEN.blit(self.F_TINY.render(row["desc"],  True, pygame.Color(80,80,80)), desc_pos)
        SCREEN.set_clip(old_clip)

        # draw the location scrollbar
        self.loc_scrollbar.draw(SCREEN)


        """# Rain checkbox
        if not hasattr(self, "rain_checkbox_rect"):
            self.rain_checkbox_rect = pygame.Rect(self.left_x, self.loc_panel.y + 220, 22, 22)
        pygame.draw.rect(SCREEN, WHITE, self.rain_checkbox_rect)
        pygame.draw.rect(SCREEN, DARK,  self.rain_checkbox_rect, 2)
        if self.flags["rain"]:
            pygame.draw.line(SCREEN, DARK, self.rain_checkbox_rect.topleft, self.rain_checkbox_rect.bottomright, 2)
            pygame.draw.line(SCREEN, DARK, self.rain_checkbox_rect.topright, self.rain_checkbox_rect.bottomleft, 2)
        SCREEN.blit(SMALL_FONT.render("Rain expected", True, DARK), (self.rain_checkbox_rect.right + 8, self.rain_checkbox_rect.y-2))"""
        SCREEN.blit(self.F_MAIN.render("Choose Your Hours", True, DARK), (self.left_x, self.header_y + 270))
        # Hours slider label & widget
        lab = SMALL_FONT.render(f"Hours: {self.open_start}:00 – {self.open_end}:00  (${effective_ops_cost_per_hour(self.app)}/hr cost to run)", True, DARK)
        SCREEN.blit(lab, (self.hours_slider.rect.x, self.hours_slider.rect.y - 24))
        self.hours_slider.draw(SCREEN)


        # ---- Products panel ----
        pygame.draw.rect(SCREEN, WHITE, self.prod_panel, border_radius=22)
        pygame.draw.rect(SCREEN, (0,0,0,60), self.prod_panel, width=2, border_radius=22)
        SCREEN.blit(self.F_SMALL.render(f"Products (select up to {self.max_products})", True, DARK),
                    (self.prod_panel.x + 18, self.prod_panel.y - 28))

        old_clip = SCREEN.get_clip()
        SCREEN.set_clip(self.prod_vp)
        for pr in self.prod_rows:
            box = pr["box"].copy(); box.y -= self.prod_scrollbar.offset
            name_pos = (pr["name_pos"][0], pr["name_pos"][1] - self.prod_scrollbar.offset)
            meta_pos = (pr["meta_pos"][0], pr["meta_pos"][1] - self.prod_scrollbar.offset)

            # product payload
            p = self.products[pr["idx"]]
            price_text = self._price_text(p["price"])
            cogs_text  = self._cogs_text(p["cogs"])

            pygame.draw.rect(SCREEN, (235,235,235), box, border_radius=6)
            pygame.draw.rect(SCREEN, (0,0,0,60), box, width=2, border_radius=6)
            if p["idx"] in self.selected_products:
                pygame.draw.rect(SCREEN, PRIMARY, box.inflate(-6, -6), border_radius=4)

            SCREEN.blit(self.F_SMALL.render(p["name"], True, DARK), name_pos)
            prep = format_prep_short(prep_seconds_for(p["name"]))
            SCREEN.blit(self.F_TINY.render(f"{price_text} | COGS {cogs_text} | {prep} serving time",
                               True, pygame.Color(80,80,80)), meta_pos)

        SCREEN.set_clip(old_clip)

        self.app.flags_today = dict(self.flags)
        self.app.open_start  = int(self.open_start)
        self.app.open_end    = int(self.open_end)

        # draw the products scrollbar
        self.prod_scrollbar.draw(SCREEN)

        # Set Out button
        self.btn_setout.draw(SCREEN)

        # Toast
        if self.toast_ms > 0:
            pygame.draw.rect(SCREEN, (0,0,0,140), self.toast_rect, border_radius=12)
            msg = self.F_SMALL.render(self.toast_text, True, WHITE)
            SCREEN.blit(msg, msg.get_rect(center=self.toast_rect.center))

        # Intro overlay
        if self.show_intro:
            overlay = pygame.Surface((W, H), pygame.SRCALPHA); overlay.fill((0,0,0,140))
            SCREEN.blit(overlay, (0,0))
            pygame.draw.rect(SCREEN, (245,245,245), self.intro_rect, border_radius=16)
            pygame.draw.rect(SCREEN, (0,0,0,60), self.intro_rect, width=2, border_radius=16)
            msg = (
                "You've just purchased your own coffee cart!\n\n"
                "You have 7 days to become the most popular cart in town\n"
                "and make lasting customer relationships.\n\n"
                "Each day, pick your location, products, and hours to maximize sales."
            )
            body = render_wrapped(msg, self.F_MAIN, DARK, self.intro_rect.w - 40)
            SCREEN.blit(body, (self.intro_rect.x + 20, self.intro_rect.y + 20))
            self.btn_intro.draw(SCREEN)

    # ---------- proceed ----------
    def set_out(self):
        if not self.btn_setout.enabled:
            self.toast("Choose a location and at least 1 product."); return
        self.app.selected_location = self.selected_location
        loc = self.selected_location or 0
        self.app.location_visits[loc] = self.app.location_visits.get(loc, 0) + 1
        self.app.selected_products = sorted(self.selected_products)
        self.app.set_screen(DayResultsScreen(self.app))

class DayResultsScreen(BaseScreen):
    def __init__(self, app):
        super().__init__(app)
        self.btn_next = ActionButton((W // 2 - 120, H - 80, 240, 56), "Next Day", on_click=self.next_day)
        self.rows = []
        self.totals = {"qty": 0, "rev": 0.0, "cogs": 0.0, "profit": 0.0}
        self.location_name = "Unknown"
        self.buyers = 0
        self.best_today = best_possible_profit_for_day(self.app, int(getattr(self.app, "open_start", 7)), int(getattr(self.app, "open_end",   13)))
        self.simulate_day()

   
    def simulate_day(self):
        if not self.app.selected_products:
            self.app.selected_products = [0]
        loc_idx = self.app.selected_location or 0
        self.location_name = CareerStartScreen(self.app).locations[loc_idx][0]

        flags = getattr(self.app, "flags_today", {}) or {}
        open_start = int(getattr(self.app, "open_start", 7))
        open_end   = int(getattr(self.app, "open_end",   13))

        # Hourly simulation (revenue/COGS per hour)
        # AFTER:
        self.hourly_rows, sums = simulate_selection_hourly(
            loc_idx, self.app.selected_products, flags, open_start, open_end, self.app
        )

        # Ops cost: $50/hour of operation
        hours_open = max(0, open_end - open_start)


        self.ops_cost = OPS_COST_PER_HOUR * hours_open
        self.ops_cost_per_hour = effective_ops_cost_per_hour(self.app)
        self.ops_cost = int(self.ops_cost_per_hour * max(0, int(hours_open)))

        # Build per-product breakdown using the same demand split over ALL open hours
        loc = LOC_STATS[loc_idx]; mix = loc["mix"]
        prods = []
        scores = []
        for idx in self.app.selected_products:
            item = menu_options[idx]["Item"]
            price = float(_avg_or_first(menu_options[idx]["Price"]))
            cogs  = float(_avg_or_first(menu_options[idx]["COGS"]))
            prods.append((idx, item, price, cogs))
            base = demand_score_for_product(item, mix)
            scores.append(apply_special_considerations(loc_idx, flags, item, base))
        tot_score = max(1e-6, sum(scores))

        # Sum quantities per product across hours
        prod_qty = [0]*len(prods)
        for hr in self.hourly_rows:
            for i, q in enumerate(hr["qtys"]):
                prod_qty[i] += q

        rows = []
        tot_rev = tot_cogs = 0.0
        for (idx, name, price, cogs), q in zip(prods, prod_qty):
            rev = q * price; cg = q * cogs; pr = rev - cg
            rows.append({"name": name, "qty": q, "rev": rev, "cogs": cg, "profit": pr})
            tot_rev += rev; tot_cogs += cg

        self.rows = rows
        self.totals = {
            "qty": sum(prod_qty),
            "rev": tot_rev,
            "cogs": tot_cogs,
            "profit": tot_rev - tot_cogs - self.ops_cost,  # <-- include ops cost
        }

        # Best possible profit for efficiency (existing function)
        self.best_today = best_possible_profit_for_day(self.app, int(getattr(self.app, "open_start", 7)), int(getattr(self.app, "open_end",   13)))
        # Customers = sum of hourly buyers from the hourly sim
        self.buyers = sum(hr["buyers"] for hr in self.hourly_rows)

        # Append a one-line summary for the week view
        eff = 0.0 if self.best_today <= 0 else (self.totals["profit"] / self.best_today)
        self.app.week_history.append({
            "day":        self.app.day,
            "loc_idx":    (self.app.selected_location or 0),
            "profit":     self.totals["profit"],
            "customers":  int(self.buyers),
            "rev":        self.totals["rev"],
            "cogs":       self.totals["cogs"],
            "best":       float(self.best_today),
            "eff":        float(eff),
            # (optional) include these later if you want the “Drinks Only / Food Only” achievements to work:
            # "drinks_qty": sum(r["qty"] for r in self.rows if r["name"] in DRINK_NAMES),
            # "food_qty":   sum(r["qty"] for r in self.rows if r["name"] in FOOD_NAMES),
        })


    def next_day(self):
        # Advance to next day or show week summary after Sunday
        if self.app.day >= 7:
            self.app.set_screen(WeekSummaryScreen(self.app))
            return
        self.app.day += 1
        self.app.selected_location = None
        self.app.selected_products = []
        self.app.set_screen(CareerStartScreen(self.app))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.set_screen(CareerStartScreen(self.app)); return
        self.btn_next.handle_event(event)

    def draw(self):
        SCREEN.fill((245, 247, 250))
        weekday = self.app.weekdays[(self.app.day-1)%7]
        title = TITLE_FONT.render(f"{weekday}'s Results", True, DARK)
        SCREEN.blit(title, (60, 40))
        SCREEN.blit(FONT.render(f"Location: {self.location_name}", True, DARK), (60, 110))

        # table
        x0 = 60; y0 = 160
        col_name, col_qty, col_rev, col_cogs, col_prof = x0, x0+260, x0+380, x0+460, x0+540
        lab = SMALL_FONT if 'SMALL_FONT' in globals() else FONT
        SCREEN.blit(lab.render("Products", True, DARK), (col_name, y0))
        SCREEN.blit(lab.render("Quantity Sold", True, DARK), (col_qty,  y0))
        SCREEN.blit(lab.render("Revenue", True, DARK), (col_rev,  y0))
        SCREEN.blit(lab.render("COGS", True, DARK), (col_cogs,  y0))
        SCREEN.blit(lab.render("Profit", True, DARK), (col_prof, y0))

        y = y0 + 36
        fm = TINY_FONT if 'TINY_FONT' in globals() else FONT
        for r in self.rows:
            SCREEN.blit(fm.render(r["name"], True, DARK), (col_name, y))
            SCREEN.blit(fm.render(f"{r['qty']:,}", True, DARK), (col_qty, y))
            SCREEN.blit(fm.render(f"${r['rev']:,.2f}", True, DARK), (col_rev, y))
            SCREEN.blit(fm.render(f"${r['cogs']:,.2f}", True, DARK), (col_cogs, y))
            SCREEN.blit(fm.render(f"${r['profit']:,.2f}", True, DARK), (col_prof, y))
            y += 26

        y += 10
        pygame.draw.line(SCREEN, (200,200,200), (col_name, y), (col_prof+160, y), 1); y += 10

        # Subtotals and cost lines
        SCREEN.blit(lab.render("Total Revenue:", True, DARK), (col_name, y))
        SCREEN.blit(lab.render(f"${self.totals['rev']}", True, DARK), (col_rev, y)); y += 28

        SCREEN.blit(lab.render("Total COGS:", True, DARK), (col_name, y))
        SCREEN.blit(lab.render(f"${round(self.totals['cogs'],1)}", True, DARK), (col_rev, y)); y += 28

        SCREEN.blit(lab.render("Operational Cost:", True, DARK), (col_name, y))
        SCREEN.blit(lab.render(f"${self.ops_cost}", True, DARK), (col_rev, y)); y += 10

        # separator before totals
        y += 18
        pygame.draw.line(SCREEN, (200,200,200), (col_name, y), (col_prof+160, y), 1); y += 10

        # Net total AFTER fixed ops cost
        y+= 5
        SCREEN.blit(lab.render("Total Profit:", True, DARK), (col_name, y))
        SCREEN.blit(lab.render(f"${round(self.totals['profit'],1)}", True, DARK), (col_rev, y))
        y += 60


        eff_day = 0.0 if self.best_today <= 0 else (self.totals['profit'] / self.best_today) * 100.0
        SCREEN.blit(FONT.render(f"Total Efficiency: {eff_day:0.1f}%", True, DARK), (850, 560))

                # ---- Revenue per hour chart ----
        chart = pygame.Rect(800, 50, 350, 200)
        pygame.draw.rect(SCREEN, WHITE, chart, border_radius=12)
        pygame.draw.rect(SCREEN, (0,0,0,60), chart, width=2, border_radius=12)

        # y-axis scale from hourly revenue
        vals = [hr["rev"] for hr in self.hourly_rows]
        vmin = 0.0
        vmax = max(vals) if vals else 1.0
        rng = max(1.0, vmax - vmin)

                # --- Y axis with tick marks & labels ---
        ticks = [vmin + j * (rng / 4.0) for j in range(5)]  # 0%, 25%, 50%, 75%, 100%
        for j, val in enumerate(ticks):
            y_tick = chart.bottom - 18 - j * ((chart.h - 36) / (len(ticks) - 1))
            # small tick line
            pygame.draw.line(SCREEN, (160,160,160), (chart.x + 8, int(y_tick)), (chart.x + 14, int(y_tick)), 2)
            # label to the left of chart
            lab_font = TINY_FONT if 'TINY_FONT' in globals() else FONT
            lbl = lab_font.render(f"${val:,.0f}", True, (60,60,60))
            SCREEN.blit(lbl, (chart.x - lbl.get_width() - 8, y_tick - 8))

        # Axis titles
        cap = SMALL_FONT if 'SMALL_FONT' in globals() else FONT
        SCREEN.blit(cap.render("Revenue Per Hour ($)", True, DARK),
                    (chart.x +90, chart.y - 30))

        # plot bars
        n = len(self.hourly_rows)
        if n:
            bar_w = (chart.w - 36) / n
            for i, hr in enumerate(self.hourly_rows):
                x = chart.x + 18 + i * bar_w
                h = ((hr["rev"] - vmin) / rng) * (chart.h - 36)
                rect = pygame.Rect(x, chart.bottom - 18 - h, max(6, bar_w*0.8), h-5)
                pygame.draw.rect(SCREEN, PRIMARY, rect, border_radius=4)
                # hour label every ~2 bars
                if i % 2 == 0:
                    lab = TINY_FONT if 'TINY_FONT' in globals() else FONT
                    SCREEN.blit(lab.render(f"{hr['hour']}:00", True, (80,80,80)), (x, chart.bottom + 5))
                    SCREEN.blit(lab.render(f"{hr['hour']}:00", True, (80,80,80)), (x, chart.bottom + 265))
        # === Utilization % by Hour chart ===
        y += 220  # push below the previous chart; tweak to fit your layout

        # Collect values (fallback to 0 if not present)
        util_vals = []
        x_labels  = []
        for hr in getattr(self, "hourly_rows", []):
            util = float(hr.get("utilization", 0.0))
            util = max(0.0, min(1.0, util))
            util_vals.append(util)
            x_labels.append(str(hr.get("label", "")))

        # Chart frame
        chart = pygame.Rect(800, 310, 350, 200)   # x, y, w, h — adjust to your layout
        pygame.draw.rect(SCREEN, WHITE, chart, border_radius=12)
        pygame.draw.rect(SCREEN, (0,0,0,60), chart, width=2, border_radius=12)

        # Title
        title_font = SMALL_FONT if 'SMALL_FONT' in globals() else FONT
        SCREEN.blit(title_font.render("Utilization % by Hour", True, DARK), (chart.x+90, chart.y - 26))

        # Y-axis ticks & labels (0, 25, 50, 75, 100%)
        inner_top = chart.y + 18
        inner_bot = chart.bottom - 18
        inner_h   = inner_bot - inner_top
        ticks_pct = [0, 25, 50, 75, 100]

        for pct in ticks_pct:
            t = pct / 100.0
            y_tick = inner_bot - int(t * inner_h)
            # grid line
            pygame.draw.line(SCREEN, (225,225,225), (chart.x + 28, y_tick), (chart.right - 12, y_tick), 1)
            # small tick
            pygame.draw.line(SCREEN, (160,160,160), (chart.x + 22, y_tick), (chart.x + 28, y_tick), 2)
            # label
            lab = (TINY_FONT if 'TINY_FONT' in globals() else FONT).render(f"{pct}%", True, (60,60,60))
            SCREEN.blit(lab, (chart.x - lab.get_width() - 6, y_tick - 8))

        # Bars
        if util_vals:
            n = len(util_vals)
            left = chart.x + 36
            right = chart.right - 16
            width = right - left
            bar_gap = 6
            bar_w = max(2, int((width - (n - 1) * bar_gap) / max(1, n)))

            for i, util in enumerate(util_vals):
                bar_h = int(util * inner_h)
                bx = left + i * (bar_w + bar_gap)
                by = inner_bot - bar_h
                pygame.draw.rect(SCREEN, PRIMARY, pygame.Rect(bx, by, bar_w, bar_h), 0, border_radius=3)

                # optional: hour labels, only if there is space
                lbl = (TINY_FONT if 'TINY_FONT' in globals() else FONT).render(x_labels[i], True, (70,70,70))
                if bar_w >= 26:  # avoid clutter
                    SCREEN.blit(lbl, (bx + (bar_w - lbl.get_width()) // 2, inner_bot + 4))

        # Optional: 80% guide line
        y80 = inner_bot - int(0.8 * inner_h)
        pygame.draw.line(SCREEN, (200,120,120), (chart.x + 10, y80), (chart.right - 12, y80), 1)
        guide = (TINY_FONT if 'TINY_FONT' in globals() else FONT).render("80%", True, (160,90,90))
        SCREEN.blit(guide, (chart.right - guide.get_width() - 8, y80 - 22))
        self.btn_next.draw(SCREEN)

class WeekSummaryScreen(BaseScreen):
    """
    Week-end summary formatted to the new template:
      - Left: "Daily Profit" chart with vertical $ ticks and label, Achievements below
      - Right: totals (profit, customers, efficiency) and big rank badge
      - Bottom-right: picture of selected cart
      - Bottom: points earned, Play Again / Home
    """
    def __init__(self, app):
        super().__init__(app)
        self.btn_play_again = ActionButton((W//2 - 260, H - 72, 220, 52), "PLAY AGAIN", on_click=self.play_again)
        self.btn_home       = ActionButton((W//2 +  40, H - 72, 220, 52), "HOME",       on_click=self.go_home)

        hist = self.app.week_history[-7:]
        self.daily_profits   = [d["profit"] for d in hist] or [0]*7
        self.daily_customers = [d["customers"] for d in hist] or [0]*7
        self.total_profit    = sum(self.daily_profits)
        self.total_customers = sum(self.daily_customers)
        self.total_rev       = sum(d.get("rev", 0)  for d in hist)
        self.total_cogs      = sum(d.get("cogs", 0) for d in hist)
        self.total_best      = sum(d.get("best", 0) for d in hist)
        self.visited_locs    = {d.get("loc_idx", 0) for d in hist}

        self.efficiency = 0.0 if self.total_best <= 0 else self.total_profit / self.total_best
        self.achievements = self.compute_achievements(hist)

        base_pts   = points_from_efficiency(self.efficiency)
        bonus_pts  = 5 * len(self.achievements)
        self.points_awarded = base_pts + bonus_pts
        if hasattr(self.app, "points"):
            self.app.points += self.points_awarded

        e = self.efficiency
        self.grade = "S" if e >= 0.95 else "A" if e >= 0.90 else "B" if e >= 0.80 else "C" if e >= 0.70 else "D"

        # Layout rects based on the template
        self.chart_rect   = pygame.Rect(60, 120, 420, 240)         # left chart
        self.ach_rect     = pygame.Rect(60, self.chart_rect.bottom + 36, 420, 120)
        self.stats_x      = 520                                     # right stats column x
        self.cart_rect    = pygame.Rect(self.stats_x, 80, 800, 300)  # bottom-right cart preview

    # ----- Achievements (no Perfect Attendance) -----
    def compute_achievements(self, hist):
        ach = []
        week_eff_pct = self.efficiency * 100
        week_profit  = self.total_profit
        week_customers = self.total_customers
        total_drinks = sum(d.get("drinks_qty",0) for d in hist)
        total_food   = sum(d.get("food_qty",0)   for d in hist)

        # Requested
        if week_eff_pct >= 95: ach.append("S Rank (95%+ efficiency)")
        if week_eff_pct >= 90: ach.append("A Rank (90%+ efficiency)")
        if week_customers >= 4000: ach.append("Popular (4,000+ customers)")
        if total_food == 0 and total_drinks > 0: ach.append("Drinks Only (no food sold)")
        if total_drinks == 0 and total_food > 0: ach.append("Food Only (no drinks sold)")
        if week_customers >= 5000: ach.append("Ultra Popular (5,000+ customers)")
        if week_profit >= 12000: ach.append("Profitable Enterprise ($12,000+ profit)")
        if week_profit >= 15000: ach.append("Mega-Corp ($15,000+ profit)")
        if len(self.visited_locs) <= 2: ach.append("Single-Minded (2 or fewer locations)")
        if len(self.visited_locs) >= 5: ach.append("Diversified (visited 5+ locations)")

        # Additional (same set as before minus Perfect Attendance)
        if all(d.get("profit",0) >= 1500 for d in hist): ach.append("Consistent Earner (no day < $1,500 profit)")
        avg_rev_per_cust = 0 if self.total_customers == 0 else self.total_rev / self.total_customers
        if avg_rev_per_cust >= 5.00: ach.append("Big Ticket (avg revenue/customer ≥ $5)")
        week_margin = 0 if self.total_rev == 0 else (self.total_profit / self.total_rev)
        if (0 if self.total_rev == 0 else self.total_cogs / self.total_rev) <= 0.30: ach.append("Lean Ops (COGS ≤30% of revenue)")
        if max((d.get("customers",0) for d in hist), default=0) >= 1500: ach.append("Crowd Favorite (1,500+ customers in a day)")
        if hist and hist[-1].get("profit",0) == max((d.get("profit",0) for d in hist), default=0): ach.append("Comeback Kid (highest profit on last day)")
        # momentum streak
        streak = best = 1
        for i in range(1, len(hist)):
            streak = streak+1 if hist[i].get("profit",0) > hist[i-1].get("profit",0) else 1
            best = max(best, streak)
        if best >= 3: ach.append("Momentum (3+ days of rising profit)")
        if total_drinks >= total_food * 2 and total_drinks > 0: ach.append("Coffee Forward (≥67% items were drinks)")
        if total_food   >= total_drinks * 2 and total_food   > 0: ach.append("Snack Attack (≥67% items were food)")
        if sum(1 for d in hist if d.get("eff",0) > 0.9) >= 4: ach.append("Top Performer (4+ days ≥90% efficiency)")
        if week_profit > 0 and week_margin >= 0.4 and week_eff_pct >= 85: ach.append("Well-Rounded (strong margin + efficiency)")
        return ach

    # ----- nav -----
    def play_again(self):
        self.app.week_history = []
        self.app.day = 1
        self.app.selected_location = None
        self.app.selected_products = []
        self.app.set_screen(CareerStartScreen(self.app))

    def go_home(self):
        self.app.week_history = []
        self.app.day = 1
        self.app.set_screen(HomeScreen(self.app))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.go_home(); return
        self.btn_play_again.handle_event(event)
        self.btn_home.handle_event(event)

    # ----- draw helpers -----
    def _nice_ticks(self, vmin, vmax, steps=4):
        """Return nice currency ticks from vmin..vmax (inclusive)."""
        if vmin == vmax:
            vmax = vmin + 1
        rng = vmax - vmin
        raw = rng / steps
        # round to nearest 100
        step = max(100, int(round(raw / 100.0)) * 100)
        # choose a base around min
        base = int(vmin // step) * step
        ticks = [base + i*step for i in range(steps+1)]
        # ensure last >= vmax
        while ticks[-1] < vmax: ticks.append(ticks[-1] + step)
        return ticks[:steps+1]

    # ----- draw -----
    def draw(self):
        SCREEN.fill((245, 247, 250))
        SCREEN.blit(TITLE_FONT.render("Game Summary", True, DARK), (60, 40))

        # --- Left: Chart "Daily Profit" ---
        pygame.draw.rect(SCREEN, WHITE, self.chart_rect, border_radius=12)
        pygame.draw.rect(SCREEN, (0,0,0,60), self.chart_rect, width=2, border_radius=12)

        vals = self.daily_profits
        vmin = min(vals) if vals else 0
        vmax = max(vals) if vals else 1
        # pad a bit so the line doesn't sit on the border
        pad = max(1, int(0.05 * max(1, vmax - vmin)))
        vmin -= pad; vmax += pad
        ticks = self._nice_ticks(vmin, vmax, steps=4)

        # plot line
        if any(vals):
            rng = max(1.0, vmax - vmin)
            pts = []
            for i, v in enumerate(vals[:7]):  # 7 days
                x = self.chart_rect.x + 18 + i * ((self.chart_rect.w - 36) / 6)
                y = self.chart_rect.bottom - 18 - ((v - vmin) / rng) * (self.chart_rect.h - 36)
                pts.append((int(x), int(y)))
            if len(pts) >= 2:
                pygame.draw.lines(SCREEN, PRIMARY, False, pts, 4)

        # y-axis tick labels
        lab_font = TINY_FONT if 'TINY_FONT' in globals() else FONT
        for j, val in enumerate(ticks):
            y = self.chart_rect.bottom - 18 - j * ((self.chart_rect.h - 36) / (len(ticks)-1))
            label = lab_font.render(f"${val:,.0f}", True, (60,60,60))
            SCREEN.blit(label, (self.chart_rect.x - label.get_width() - 10, y - 7))

        # x/y labels
        cap = SMALL_FONT if 'SMALL_FONT' in globals() else FONT
        SCREEN.blit(cap.render("Daily Profit", True, DARK),
                    (self.chart_rect.x + (self.chart_rect.w - 100)//2, self.chart_rect.bottom + 8))
        
        # --- Achievements under chart ---
        SCREEN.blit(FONT.render("Achievements:", True, DARK), (self.ach_rect.x, self.ach_rect.y+5))
        # list bullets (wrap to two columns if many)
        ax, ay = self.ach_rect.x, self.ach_rect.y + 50
        line_h = 22; col_w = self.ach_rect.w // 1  # keep single column per template
        bullet_font = TINY_FONT if 'TINY_FONT' in globals() else cap
        for i, name in enumerate(self.achievements[:8]):  # show top 8 to keep tidy
            surface = bullet_font.render(f"• {name}", True, DARK)
            SCREEN.blit(surface, (ax, ay + i*line_h))

        # --- Right: totals & rank ---
        x = self.stats_x; y = 120
        fm = SMALL_FONT if 'SMALL_FONT' in globals() else FONT
        SCREEN.blit(fm.render(f"Total Profit: ${self.total_profit:,.2f}", True, DARK), (x, y)); y += 32
        SCREEN.blit(fm.render(f"Total Customers: {self.total_customers:,}", True, DARK), (x, y)); y += 32
        SCREEN.blit(fm.render(f"Total Efficiency: {self.efficiency*100:0.1f}%", True, DARK), (x, y)); y += 40

        SCREEN.blit(FONT.render("Final Rank", True, DARK), (x+26, y))
        grade_rect = pygame.Rect(x + 45, y + 40, 72, 72)
        pygame.draw.rect(SCREEN, WHITE, grade_rect, border_radius=10)
        pygame.draw.rect(SCREEN, (0,0,0,60), grade_rect, width=2, border_radius=10)
        gsurf = TITLE_FONT.render(self.grade, True, DARK)
        SCREEN.blit(gsurf, gsurf.get_rect(center=grade_rect.center))

        # --- Bottom-right: picture of cart ---
        #pygame.draw.rect(SCREEN, WHITE, self.cart_rect, border_radius=14)
        #pygame.draw.rect(SCREEN, (0,0,0,50), self.cart_rect, width=2, border_radius=14)
        idx = max(0, min(7, getattr(self.app, "selected_cart_style", 0)))
        blit_contain(SCREEN, CART_IMAGES[idx], self.cart_rect)

        # --- Bottom: Points earned + buttons ---
        SCREEN.blit(FONT.render(f"Points Earned: {self.points_awarded}  (+{5*len(self.achievements)} bonus)",
                                True, DARK), (x, self.ach_rect.y+5))
        self.btn_play_again.draw(SCREEN)
        self.btn_home.draw(SCREEN)

class ProfileScreen(BaseScreen):
    """
    Denser profile screen:
      - Left: avatar + Customize button
      - Center: editable Name & Birthday, Lifetime/Weekly/Loyalty rows, Tagline
      - Right: Cart Preview (choose among unlocked cart styles)
    """
    MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    def __init__(self, app):
        super().__init__(app)
        self.title = "PROFILE"

        # --- Layout ---
        self.left = pygame.Rect(48, 108, 240, 320)  # avatar box (denser)
        self.btn_customize = ActionButton((self.left.x, self.left.bottom + 10, 180, 40),
                                          "CUSTOMIZE!", on_click=self.go_customize)
        # --- Cart preview — wire to game sprites ---
        # Try to use images that the main gameplay loop already loaded.
        # Expected: app.cart_skin_images: Dict[int, pygame.Surface]
        # Fallback: load from disk (assets/carts/cart_<idx>.png)
        self.cart_images = {i: img for i, img in enumerate(CART_IMAGES)}

        # Available = unlocked ∩ images (or just images if unlocked not set)
        unlocked = set(getattr(self.app, "unlocked_styles", set(self.cart_images.keys())))
        keys = [k for k in sorted(self.cart_images.keys()) if k in unlocked]
        self.available_carts = keys if keys else [0]

        # Default chosen cart
        self.cart_idx = int(getattr(self.app, "profile_cart_skin", self.available_carts[0]))
        if self.cart_idx not in self.available_carts:
            self.cart_idx = self.available_carts[0]

        # Central column geometry
        self.info_x = 320
        self.info_y = 120
        self.line_h = 36

        # Right panel (cart preview)
        self.cart_box = pygame.Rect(W - 360, 120, 300, 220)
        self.btn_cart_prev = ActionButton((self.cart_box.x, self.cart_box.bottom + 10, 80, 36),
                                          "◀", on_click=self.prev_cart)
        self.btn_cart_next = ActionButton((self.cart_box.right - 80, self.cart_box.bottom + 10, 80, 36),
                                          "▶", on_click=self.next_cart)
        self.btn_cart_save = ActionButton((self.cart_box.centerx - 60, self.cart_box.bottom + 10, 120, 36),
                                          "SAVE", on_click=self.save_cart)

        # Back (top-right)
        self.btn_back = ActionButton((W - 140, 18, 108, 40), "BACK",
                                     on_click=lambda: self.app.set_screen(HomeScreen(self.app)))

        # --- Editable fields state ---
        # Name
        self.edit_name = False
        pname = getattr(self.app, "player_name", "Player")
        self.name_input = TextInput(rect=(self.info_x + 150, self.info_y, 160, 32),
                                    text=pname, max_len=20,
                                    font=globals().get("SMALL_FONT", FONT))
        self.btn_name_toggle = ActionButton((self.name_input.rect.right + 8, self.name_input.rect.y, 72, 32),
                                            "EDIT", on_click=self.toggle_name)

        # Birthday: Month (text) + Day (int)
        month, day = getattr(self.app, "player_birthday", ("Jan", 1))
        self.edit_bday = False
        self.month_input = TextInput(rect=(self.info_x + 150, self.info_y + self.line_h, 90, 32),
                                     text=str(month), max_len=3,
                                     font=globals().get("SMALL_FONT", FONT))
        self.day_input = TextInput(rect=(self.month_input.rect.right + 10, self.month_input.rect.y, 60, 32),
                                   text=str(day), max_len=2,
                                   font=globals().get("SMALL_FONT", FONT))
        self.btn_bday_toggle = ActionButton((self.day_input.rect.right + 8, self.day_input.rect.y, 72, 32),
                                            "EDIT", on_click=self.toggle_bday)

       # Tagline (provisional position; we’ll set Y in draw)
        tag = getattr(self.app, "profile_tagline", "I love coffee!")
        self.tag_input = TextInput(rect=(self.info_x + 150, self.info_y+180, 250, 35),
                                text=tag, max_len=30,
                                font=globals().get("SMALL_FONT", FONT))

        self.btn_save_all = ActionButton((self.tag_input.rect.right + 10, self.tag_input.rect.y, 100, 34),
                                         "SAVE", on_click=self.save_all)

        # Cart preview — cycle through unlocked cart indices
        unlocked = sorted(getattr(self.app, "unlocked_styles", {0}))
        self.available_carts = unlocked if unlocked else [0]
        self.cart_idx = int(getattr(self.app, "profile_cart_skin", self.available_carts[0]))
        if self.cart_idx not in self.available_carts:
            self.cart_idx = self.available_carts[0]

    # ---------- Helpers ----------
    def go_customize(self):
        self.app.set_screen(CustomizeScreen(self.app))

    def toggle_name(self):
        self.edit_name = not self.edit_name
        self.btn_name_toggle.label = "SAVE" if self.edit_name else "EDIT"
        if not self.edit_name:
            self.app.player_name = self.name_input.text.strip() or "Player"

    def toggle_bday(self):
        self.edit_bday = not self.edit_bday
        self.btn_bday_toggle.label = "SAVE" if self.edit_bday else "EDIT"
        if not self.edit_bday:
            m = self.month_input.text.strip().title()
            d = self.day_input.text.strip()
            # Validate: month in MONTHS, day 1-31
            if m[:3] not in self.MONTHS:
                m = "Jan"
            try:
                d = max(1, min(31, int(d)))
            except:
                d = 1
            self.app.player_birthday = (m[:3], d)
            self.month_input.text = m[:3]
            self.day_input.text = str(d)

    def save_all(self):
        # Name/bday (if fields still in edit mode, commit them)
        if self.edit_name:
            self.toggle_name()
        if self.edit_bday:
            self.toggle_bday()
        # Tagline
        self.app.profile_tagline = self.tag_input.text.strip()[:30]
        # Cart (already saved via save_cart or will be saved below)
        self.save_cart()

    def prev_cart(self):
        i = self.available_carts.index(self.cart_idx)
        self.cart_idx = self.available_carts[(i - 1) % len(self.available_carts)]

    def next_cart(self):
        i = self.available_carts.index(self.cart_idx)
        self.cart_idx = self.available_carts[(i + 1) % len(self.available_carts)]

    def save_cart(self):
        self.app.profile_cart_skin = int(self.cart_idx)

    # ---------- Pygame plumbing ----------
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.set_screen(HomeScreen(self.app)); return

        self.btn_customize.handle_event(event)
        self.btn_back.handle_event(event)
        self.btn_name_toggle.handle_event(event)
        self.btn_bday_toggle.handle_event(event)
        self.btn_cart_prev.handle_event(event)
        self.btn_cart_next.handle_event(event)
        self.btn_cart_save.handle_event(event)
        self.btn_save_all.handle_event(event)

        # Inputs only consume events when in edit mode
        if self.edit_name:
            self.name_input.handle_event(event)
        if self.edit_bday:
            self.month_input.handle_event(event)
            self.day_input.handle_event(event)
        self.tag_input.handle_event(event)
    # Option A: make it an instance method
    def _scale_to_fit(self, surf, box_w, box_h):
        w, h = surf.get_width(), surf.get_height()
        if w == 0 or h == 0: return surf
        scale = min(box_w / w, box_h / h)
        return pygame.transform.smoothscale(surf, (int(w * scale), int(h * scale)))


    def update(self, dt):
        if self.edit_name: self.name_input.update(dt)
        if self.edit_bday:
            self.month_input.update(dt); self.day_input.update(dt)
        self.tag_input.update(dt)

    def draw_cart_preview(self):
        # Card background
        pygame.draw.rect(SCREEN, (255,255,255), self.cart_box, border_radius=16)
        pygame.draw.rect(SCREEN, (35,35,35), self.cart_box, 2, border_radius=16)

        # Caption
        idx = int(self.cart_idx)
        """cap = SMALL_FONT.render(f"Cart #{idx}", True, (50,50,50))
        SCREEN.blit(cap, (self.cart_box.centerx - cap.get_width()//2, self.cart_box.y + 8))"""

        # Image area (padding inside the card)
        pad = 20
        img_rect = pygame.Rect(self.cart_box.x + pad, self.cart_box.y + 32,
                            self.cart_box.w - 2*pad, self.cart_box.h - 48 - pad)

        # Pick sprite (or safe fallback)
        surf = self.cart_images.get(idx)
        if surf:
            scaled = self._scale_to_fit(surf, img_rect.w, img_rect.h)
            SCREEN.blit(scaled, (
                img_rect.centerx - scaled.get_width()//2,
                img_rect.centery - scaled.get_height()//2
            ))
        else:
            # graceful fallback: dashed placeholder
            pygame.draw.rect(SCREEN, (200,200,200), img_rect, border_radius=12)
            pygame.draw.rect(SCREEN, (120,120,120), img_rect, 2, border_radius=12)


    def draw(self):
        SCREEN.fill((245,247,250))
        # Title
        SCREEN.blit(TITLE_FONT.render(self.title, True, DARK), (48, 36))

        # Avatar box
        pygame.draw.rect(SCREEN, (255,255,255), self.left, border_radius=16)
        pygame.draw.rect(SCREEN, (35,35,35), self.left, 2, border_radius=16)
        # simple avatar silhouette
        cx, cy = self.left.center
        pygame.draw.circle(SCREEN, (230,230,230), (cx, cy-46), 58)
        pygame.draw.rect(SCREEN, (230,230,230), (cx-44, cy-6, 88, 112), border_radius=14)
        self.btn_customize.draw(SCREEN)

        # --- Central info column ---
        label_font = globals().get("SMALL_FONT", FONT)
        value_font = FONT
        y = self.info_y

        def label(text, yy):
            SCREEN.blit(label_font.render(text, True, DARK), (self.info_x, yy))

        # Name
        label("NAME", y + 2)
        if self.edit_name:
            self.name_input.draw(SCREEN)
        else:
            nm = getattr(self.app, "player_name", "Player")
            SCREEN.blit(value_font.render(nm, True, DARK), (self.info_x + 150, y))
        self.btn_name_toggle.draw(SCREEN)
        y += self.line_h

        # Birthday
        label("BIRTHDAY", y + 2)
        if self.edit_bday:
            self.month_input.draw(SCREEN)
            self.day_input.draw(SCREEN)
        else:
            m, d = getattr(self.app, "player_birthday", ("Jan", 1))
            SCREEN.blit(value_font.render(f"{m} {d}", True, DARK), (self.info_x + 150, y))
        self.btn_bday_toggle.draw(SCREEN)
        y += self.line_h

        # Lifetime / Loyalty / Weekly
        total_pts = getattr(self.app, "total_points", 0)
        loyalty = loyalty_rank_from_points(total_pts)
        weekly_rank_placeholder = "—"
        label("LIFETIME POINTS", y + 2)
        SCREEN.blit(value_font.render(f"{total_pts:,}", True, DARK), (self.info_x + 150, y)); y += self.line_h
        label("LOYALTY RANK", y + 2)
        SCREEN.blit(value_font.render(loyalty, True, DARK), (self.info_x + 150, y)); y += self.line_h
        label("WEEKLY RANK", y + 2)
        SCREEN.blit(value_font.render("123rd", True, DARK), (self.info_x + 150, y)); y += self.line_h

        # Tagline
        label("TAGLINE", y + 4)
        y+=50
        self.tag_input.draw(SCREEN)
        self.btn_save_all.draw(SCREEN)

        # Right: Cart preview & controls
        self.draw_cart_preview()
        self.btn_cart_prev.draw(SCREEN)
        self.btn_cart_next.draw(SCREEN)
        self.btn_cart_save.draw(SCREEN)

        # Back
        self.btn_back.draw(SCREEN)

class CustomizeScreen(BaseScreen):
    def __init__(self, app):
        super().__init__(app)
        self.btn_back = ActionButton((W//2 - 100, H - 80, 200, 50), "Back", on_click=lambda: self.app.set_screen(ProfileScreen(self.app)))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.set_screen(ProfileScreen(self.app)); return
        self.btn_back.handle_event(event)

    def draw(self):
        SCREEN.fill((245,247,250))
        SCREEN.blit(TITLE_FONT.render("Character Customization (WIP)", True, DARK), (60, 40))
        pygame.draw.rect(SCREEN, pygame.Color(255,255,255), pygame.Rect(60,120,360,360), border_radius=18)
        self.btn_back.draw(SCREEN)

class EventsScreen(SimpleSection): NAME = "EVENTS"


# ---------------------------
# App Container
# ---------------------------

class App:
    def __init__(self):
        self.points = POINTS_START
        self.total_points = getattr(self, "points", 0)       # persistent points
        self.screen = HomeScreen(self)
        self.unlocked_styles = set([0, 1, 2, 3])  # first 4 cart styles unlocked by default
        self.week_history = []   # list of dicts: {"day": int, "profit": float, "customers": int, "best": float}
        self.week_target_cache = best_possible_profit_for_day()  # best for a SINGLE day (used for week total)
        self.ops_cost_per_hour = 50

        # --- NEW career loop state ---
        self.day = 1
        self.seen_career_intro = False
        self.weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        self.selected_location = None
        self.selected_products = []   # list of product indexes (0..len(menu_options)-1)

        self.selected_management = "Quality First"  # default; set via UI
        self.location_visits = {}              # {loc_idx: visit_count}
        # Cart/profile visual
        self.unlocked_styles = getattr(self, "unlocked_styles", set([0,1,2,3]))
        self.profile_cart_skin = getattr(self, "profile_cart_skin", 0)

        # --- Profile state (persist across sessions as you like) ---
        self.player_name = getattr(self, "player_name", "Player")
        self.player_birthday = getattr(self, "player_birthday", ("Jan", 1))  # (MonthStr, DayInt)
        self.total_points_earned = getattr(self, "total_points_earned", 0)   # cumulative lifetime points
        self.points = getattr(self, "points", 0)                              # current balance (already used)
        self.profile_tagline = getattr(self, "profile_tagline", "I love coffee!")


    def set_screen(self, screen_obj):
        self.screen = screen_obj

    def run(self):
        SCREEN.set_clip(None)
        self.screen.draw()
        while True:
            dt = CLOCK.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                self.screen.handle_event(event)

            self.screen.update(dt)
            self.screen.draw()
            pygame.display.flip()


if __name__ == "__main__":
    App().run()