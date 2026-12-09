"""Research dimension catalog.

The planner combines a universal baseline (applies to every physical product) with
a category-specific set. Categories are matched from the resolved product; unknown
categories fall back to a generic set rather than to the headphone set.

Each dimension carries the keyword vocabulary used to route a passage to a topic
during evidence extraction, and a query template set used to build channel
queries. All of this is data, not branching logic, so adding a category is a data
change.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Dimension:
    name: str
    rationale: str
    keywords: tuple[str, ...]
    query_terms: tuple[str, ...] = field(default=())
    universal: bool = False


UNIVERSAL_DIMENSIONS: tuple[Dimension, ...] = (
    Dimension(
        name="Build Quality",
        rationale="Materials, assembly and physical robustness apply to any product.",
        keywords=(
            "build quality", "build", "materials", "plastic", "metal", "hinge", "creak",
            "flex", "solid", "sturdy", "flimsy", "scratch", "finish",
        ),
        query_terms=("build quality", "durability problems"),
        universal=True,
    ),
    Dimension(
        name="Reliability & Longevity",
        rationale="How the product holds up over months of ownership, and failure modes.",
        keywords=(
            "after six months", "after a year", "long term", "long-term", "broke", "broken",
            "failure", "died", "warranty", "repair", "defect", "reliability", "months of use",
            "three months", "still works",
        ),
        query_terms=("long term review", "problems after months"),
        universal=True,
    ),
    Dimension(
        name="Value for Money",
        rationale="Price relative to alternatives and to the previous generation.",
        keywords=(
            "price", "priced", "expensive", "cheap", "value", "worth", "cost", "discount",
            "msrp", "overpriced", "justify",
        ),
        query_terms=("worth the price", "price vs alternatives"),
        universal=True,
    ),
    Dimension(
        name="Ease of Use",
        rationale="Setup, controls, software and day-to-day friction.",
        keywords=(
            "setup", "app", "controls", "control", "touch", "gesture", "button", "menu",
            "interface", "intuitive", "confusing", "firmware", "update",
        ),
        query_terms=("app and controls", "setup problems"),
        universal=True,
    ),
)


GENERIC_DIMENSIONS: tuple[Dimension, ...] = (
    Dimension(
        name="Core Performance",
        rationale="How well the product does the main job it is bought for.",
        keywords=(
            "performance", "works", "effective", "results", "quality", "accurate", "fast",
            "slow", "powerful", "capable",
        ),
        query_terms=("review", "real world performance"),
    ),
    Dimension(
        name="Everyday Practicality",
        rationale="Fit into daily routines: size, noise, maintenance, consumables.",
        keywords=(
            "daily", "everyday", "clean", "maintenance", "size", "weight", "portable",
            "storage", "noisy", "quiet",
        ),
        query_terms=("daily use", "maintenance"),
    ),
)


CATEGORY_DIMENSIONS: dict[str, tuple[Dimension, ...]] = {
    "headphones": (
        Dimension(
            name="Sound Quality",
            rationale="Tonal balance, detail and tuning are the primary purchase driver.",
            keywords=(
                "sound", "sound quality", "audio", "bass", "treble", "midrange", "mids",
                "soundstage", "tuning", "frequency response", "sibilance", "detail",
                "equaliser", "equalizer", "ldac", "codec",
            ),
            query_terms=("sound quality review", "sound signature"),
        ),
        Dimension(
            name="Noise Cancellation",
            rationale="ANC performance is the headline feature of this category.",
            keywords=(
                "noise cancel", "noise cancelling", "noise canceling", "anc", "attenuation",
                "isolation", "rumble", "engine noise", "transparency", "ambient mode",
            ),
            query_terms=("noise cancellation performance", "ANC on a plane"),
        ),
        Dimension(
            name="Comfort & Fit",
            rationale="Comfort determines whether long listening sessions are tolerable.",
            keywords=(
                "comfort", "comfortable", "clamp", "clamping", "earpad", "ear pads", "pads",
                "pressure", "hot spot", "glasses", "fit", "heavy", "lightweight", "grams",
            ),
            query_terms=("comfort long sessions", "clamping force"),
        ),
        Dimension(
            name="Battery Life",
            rationale="Real measured endurance versus the manufacturer claim.",
            keywords=(
                "battery", "battery life", "hours", "charge", "charging", "quick charge",
                "playback", "endurance", "drain",
            ),
            query_terms=("battery life test", "real battery hours"),
        ),
        Dimension(
            name="Microphone & Call Quality",
            rationale="Call performance varies sharply by environment and is often contested.",
            keywords=(
                "microphone", "mic", "call", "calls", "voice", "wind", "windy", "meetings",
                "voice pickup", "intelligible", "muffled", "callers",
            ),
            query_terms=("microphone call quality", "mic in wind"),
        ),
        Dimension(
            name="Connectivity",
            rationale="Pairing stability, multipoint and codec support.",
            keywords=(
                "bluetooth", "pairing", "paired", "multipoint", "connection", "dropout",
                "latency", "range", "aac", "sbc", "lc3",
            ),
            query_terms=("bluetooth multipoint", "connection dropouts"),
        ),
    ),
    "laptop": (
        Dimension(
            name="Performance",
            rationale="CPU/GPU throughput and sustained performance under load.",
            keywords=(
                "cpu", "gpu", "benchmark", "performance", "render", "compile", "throttle",
                "sustained", "single core", "multi core", "ram", "memory",
            ),
            query_terms=("benchmark performance", "sustained load"),
        ),
        Dimension(
            name="Display",
            rationale="Panel quality dominates day-to-day satisfaction on a laptop.",
            keywords=(
                "display", "screen", "panel", "oled", "brightness", "nits", "colour", "color",
                "refresh rate", "glare", "reflective", "resolution",
            ),
            query_terms=("display quality", "screen brightness"),
        ),
        Dimension(
            name="Battery Life",
            rationale="Unplugged endurance versus the manufacturer claim.",
            keywords=("battery", "battery life", "hours", "charge", "unplugged", "drain", "watt"),
            query_terms=("real battery life", "battery test"),
        ),
        Dimension(
            name="Thermals & Noise",
            rationale="Fan noise and surface temperature are common regret drivers.",
            keywords=("fan", "fans", "thermal", "thermals", "hot", "heat", "noise", "loud", "throttling"),
            query_terms=("fan noise", "thermal throttling"),
        ),
        Dimension(
            name="Keyboard & Trackpad",
            rationale="Primary input quality on a device used for hours daily.",
            keywords=("keyboard", "keys", "key travel", "trackpad", "touchpad", "typing", "backlight"),
            query_terms=("keyboard feel", "trackpad quality"),
        ),
        Dimension(
            name="Ports & Connectivity",
            rationale="Port selection and dock/peripheral behaviour.",
            keywords=("port", "ports", "usb", "thunderbolt", "hdmi", "sd card", "dock", "wifi", "wi-fi"),
            query_terms=("port selection", "docking problems"),
        ),
    ),
    "smartphone": (
        Dimension(
            name="Camera Quality",
            rationale="Cameras are the dominant differentiator in this category.",
            keywords=(
                "camera", "photo", "photos", "video", "low light", "night mode", "zoom",
                "telephoto", "ultrawide", "processing", "hdr", "shutter",
            ),
            query_terms=("camera comparison", "low light camera"),
        ),
        Dimension(
            name="Battery Life",
            rationale="Screen-on time versus the manufacturer claim.",
            keywords=("battery", "screen on time", "sot", "charge", "charging", "hours", "drain"),
            query_terms=("battery screen on time", "battery test"),
        ),
        Dimension(
            name="Display",
            rationale="Panel brightness, refresh behaviour and outdoor legibility.",
            keywords=("display", "screen", "oled", "brightness", "nits", "refresh", "ppi", "outdoor"),
            query_terms=("display brightness", "screen quality"),
        ),
        Dimension(
            name="Performance",
            rationale="Chipset throughput, sustained performance and app responsiveness.",
            keywords=("chipset", "soc", "performance", "lag", "stutter", "benchmark", "throttle", "gaming"),
            query_terms=("performance and throttling", "gaming performance"),
        ),
        Dimension(
            name="Software & Updates",
            rationale="Update commitment and bloat materially affect ownership.",
            keywords=("software", "update", "updates", "android", "ios", "bloatware", "ui", "security patch"),
            query_terms=("software update policy", "software experience"),
        ),
        Dimension(
            name="Durability",
            rationale="Drop, scratch and water resistance in real ownership.",
            keywords=("durability", "drop", "cracked", "scratch", "ip68", "water", "gorilla glass", "shattered"),
            query_terms=("durability drop test", "screen scratches"),
        ),
    ),
    "kitchen_appliance": (
        Dimension(
            name="Output Quality",
            rationale="Quality of what the appliance actually produces.",
            keywords=("taste", "flavour", "flavor", "extraction", "crema", "texture", "evenly", "result", "consistency"),
            query_terms=("results quality", "taste test"),
        ),
        Dimension(
            name="Cleaning & Maintenance",
            rationale="Cleaning burden is the most common long-term complaint in this category.",
            keywords=("clean", "cleaning", "descale", "descaling", "dishwasher", "maintenance", "filter", "residue"),
            query_terms=("cleaning and descaling", "maintenance burden"),
        ),
        Dimension(
            name="Speed & Capacity",
            rationale="Throughput and batch size for household use.",
            keywords=("fast", "slow", "minutes", "capacity", "litre", "liter", "cups", "batch", "preheat"),
            query_terms=("how long does it take", "capacity"),
        ),
        Dimension(
            name="Noise",
            rationale="Operating noise in a shared living space.",
            keywords=("noise", "loud", "quiet", "decibel", "grinder", "buzzing", "rattle"),
            query_terms=("how loud is it", "noise level"),
        ),
    ),
    "tablet": (
        Dimension(
            name="Display",
            rationale="Screen sharpness, brightness, colour accuracy and refresh rate.",
            keywords=("display", "screen", "oled", "lcd", "nits", "brightness", "refresh", "120hz", "glare"),
            query_terms=("display quality", "screen brightness"),
        ),
        Dimension(
            name="Performance",
            rationale="Chipset speed, multitasking and creative app responsiveness.",
            keywords=("chip", "processor", "performance", "ram", "multitasking", "lag", "benchmark", "gaming"),
            query_terms=("performance review", "benchmark"),
        ),
        Dimension(
            name="Battery Life",
            rationale="Real-world screen-on endurance and charging speed.",
            keywords=("battery", "battery life", "hours", "charge", "charging", "drain", "standby"),
            query_terms=("battery life test", "charging speed"),
        ),
        Dimension(
            name="Stylus & Accessories",
            rationale="Pen latency, keyboard folio quality and peripheral support.",
            keywords=("stylus", "pencil", "pen", "keyboard", "folio", "trackpad", "latency", "palm rejection"),
            query_terms=("stylus latency", "keyboard accessory"),
        ),
        Dimension(
            name="Software & Ecosystem",
            rationale="OS capabilities, file management, app ecosystem and update longevity.",
            keywords=("software", "ipados", "android", "windows", "app", "apps", "updates", "stage manager"),
            query_terms=("software experience", "multitasking"),
        ),
    ),
    "smartwatch": (
        Dimension(
            name="Health & Fitness Tracking",
            rationale="Heart rate, GPS, sleep and workout tracking accuracy.",
            keywords=("heart rate", "gps", "sleep", "tracking", "accurate", "accuracy", "workout", "steps", "hrv", "spo2"),
            query_terms=("heart rate gps accuracy", "fitness tracking"),
        ),
        Dimension(
            name="Battery Life",
            rationale="Multi-day endurance with always-on display and GPS active.",
            keywords=("battery", "battery life", "days", "hours", "charge", "charging", "always on", "drain"),
            query_terms=("real battery life", "battery test"),
        ),
        Dimension(
            name="Display & Visibility",
            rationale="Outdoor readability, brightness and scratch resistance.",
            keywords=("display", "screen", "oled", "amoled", "mip", "brightness", "nits", "sunlight", "sapphire"),
            query_terms=("outdoor visibility", "screen brightness"),
        ),
        Dimension(
            name="Smart Features & App",
            rationale="Notifications, companion app quality, payments and third-party apps.",
            keywords=("notifications", "app", "ecosystem", "pay", "nfc", "calls", "lte", "watchface", "sync"),
            query_terms=("companion app", "smartwatch features"),
        ),
        Dimension(
            name="Comfort & Durability",
            rationale="Wrist comfort during sleep/exercise and water resistance.",
            keywords=("comfort", "weight", "strap", "band", "sleep", "waterproof", "atm", "swim", "durable"),
            query_terms=("comfort sleeping", "durability"),
        ),
    ),
    "camera": (
        Dimension(
            name="Image & Video Quality",
            rationale="Sensor dynamic range, colour science, sharpness and video codecs.",
            keywords=("image quality", "photo", "video", "4k", "8k", "dynamic range", "raw", "sharpness", "color", "colour"),
            query_terms=("image quality review", "video quality"),
        ),
        Dimension(
            name="Autofocus & Stabilization",
            rationale="Subject tracking reliability and IBIS/EIS smoothness.",
            keywords=("autofocus", "af", "tracking", "eye af", "stabilization", "ibis", "gimbal", "blur", "focus"),
            query_terms=("autofocus test", "stabilization"),
        ),
        Dimension(
            name="Low-Light Performance",
            rationale="High-ISO noise control and night shooting capability.",
            keywords=("low light", "iso", "noise", "grain", "night", "dark", "aperture", "sensor"),
            query_terms=("low light performance", "high iso test"),
        ),
        Dimension(
            name="Battery & Thermals",
            rationale="Recording duration, overheating limits and battery endurance.",
            keywords=("battery", "overheat", "overheating", "thermal", "heat", "recording time", "shut down"),
            query_terms=("overheating test", "battery life"),
        ),
        Dimension(
            name="Ergonomics & Controls",
            rationale="Grip, dials, viewfinder, menu system and weather sealing.",
            keywords=("grip", "ergonomics", "menu", "evf", "viewfinder", "screen", "weather sealed", "buttons", "dial"),
            query_terms=("ergonomics and menu", "handling"),
        ),
    ),
    "tv_monitor": (
        Dimension(
            name="Picture Quality & HDR",
            rationale="Contrast, black levels, colour accuracy and HDR highlight impact.",
            keywords=("picture", "contrast", "black", "oled", "qled", "miniled", "hdr", "dolby vision", "color", "colour", "uniformity"),
            query_terms=("picture quality", "hdr review"),
        ),
        Dimension(
            name="Brightness & Reflections",
            rationale="Peak brightness and anti-glare handling in bright rooms.",
            keywords=("brightness", "nits", "glare", "reflection", "reflective", "bright room", "matte", "glossy"),
            query_terms=("brightness nits", "glare reflection"),
        ),
        Dimension(
            name="Motion & Gaming",
            rationale="Refresh rate, response time, input lag, VRR and HDMI 2.1.",
            keywords=("refresh", "120hz", "144hz", "240hz", "input lag", "response time", "vrr", "gsync", "freesync", "hdmi 2.1", "burn-in"),
            query_terms=("gaming input lag", "motion handling"),
        ),
        Dimension(
            name="Smart OS & Connectivity",
            rationale="OS responsiveness, ads, ports and eARC reliability.",
            keywords=("smart", "os", "webos", "tizen", "google tv", "laggy", "ads", "hdmi", "earc", "usb-c", "kvm"),
            query_terms=("smart tv os", "ports connectivity"),
        ),
    ),
    "speaker": (
        Dimension(
            name="Sound Quality & Bass",
            rationale="Clarity, bass extension, distortion at high volume and soundstage.",
            keywords=("sound", "audio", "bass", "treble", "clarity", "distortion", "soundstage", "dolby atmos", "eq"),
            query_terms=("sound quality review", "bass test"),
        ),
        Dimension(
            name="Volume & Room Fill",
            rationale="Maximum loudness and dispersion across small or large spaces.",
            keywords=("loud", "volume", "room", "outdoor", "fill", "decibel", "watts"),
            query_terms=("loudness test", "outdoor volume"),
        ),
        Dimension(
            name="Connectivity & Smart Features",
            rationale="Bluetooth/Wi-Fi stability, AirPlay, multi-room and voice assistants.",
            keywords=("bluetooth", "wifi", "wi-fi", "airplay", "alexa", "multiroom", "app", "latency", "aux"),
            query_terms=("connectivity app", "multiroom"),
        ),
        Dimension(
            name="Battery & Portability",
            rationale="Unplugged playtime, weight and IP water/dust rating.",
            keywords=("battery", "hours", "portable", "weight", "ip67", "waterproof", "dustproof", "charge"),
            query_terms=("battery life test", "durability"),
        ),
    ),
    "gaming": (
        Dimension(
            name="Performance & Frame Rate",
            rationale="Frame rates, resolution scaling, load times and sustained power.",
            keywords=("fps", "frame rate", "performance", "4k", "120fps", "ray tracing", "ssd", "load", "stutter", "fsr", "dlss"),
            query_terms=("performance fps", "game benchmarks"),
        ),
        Dimension(
            name="Display & Visuals",
            rationale="Screen quality for handhelds/VR or output capabilities for consoles.",
            keywords=("screen", "display", "oled", "hdr", "vrr", "resolution", "lenses", "fov", "refresh"),
            query_terms=("display quality", "visuals"),
        ),
        Dimension(
            name="Controls & Ergonomics",
            rationale="Controller comfort, stick drift, haptics and weight distribution.",
            keywords=("controller", "ergonomics", "comfort", "stick drift", "triggers", "haptics", "dpad", "buttons", "heavy"),
            query_terms=("ergonomics comfort", "controller issues"),
        ),
        Dimension(
            name="Thermals, Fan Noise & Battery",
            rationale="Operating noise, heat dissipation and handheld battery endurance.",
            keywords=("fan", "noise", "loud", "heat", "hot", "thermal", "battery", "hours", "watt"),
            query_terms=("fan noise thermals", "battery life"),
        ),
    ),
    "vacuum": (
        Dimension(
            name="Cleaning & Suction Performance",
            rationale="Pickup on carpet vs hard floors, hair tangling and mopping quality.",
            keywords=("suction", "carpet", "hardwood", "hair", "tangle", "mop", "mopping", "clean", "pickup", "edges"),
            query_terms=("suction cleaning test", "carpet hair"),
        ),
        Dimension(
            name="Navigation & Obstacle Avoidance",
            rationale="LiDAR/camera mapping accuracy and avoidance of cords/pet waste.",
            keywords=("navigation", "lidar", "mapping", "obstacle", "cables", "stuck", "bumper", "app", "zones"),
            query_terms=("navigation obstacle avoidance", "mapping app"),
        ),
        Dimension(
            name="Maintenance & Emptying",
            rationale="Dock self-emptying, bin cleaning, filter washing and consumables.",
            keywords=("dock", "self-empty", "empty", "bin", "filter", "clean", "maintenance", "bag", "tank"),
            query_terms=("dock maintenance", "cleaning filter"),
        ),
        Dimension(
            name="Battery & Noise",
            rationale="Runtime per charge and operating decibels.",
            keywords=("battery", "runtime", "minutes", "charge", "noise", "loud", "quiet", "decibel"),
            query_terms=("battery runtime", "noise level"),
        ),
    ),
    "peripheral": (
        Dimension(
            name="Feel & Responsiveness",
            rationale="Switch/sensor precision, polling rate, latency and typing/tracking feel.",
            keywords=("switches", "typing", "sensor", "dpi", "latency", "polling", "click", "scroll", "keycaps", "gasket"),
            query_terms=("typing feel", "latency sensor"),
        ),
        Dimension(
            name="Wireless & Connectivity",
            rationale="2.4GHz dongle stability, Bluetooth multi-device switching and wired mode.",
            keywords=("wireless", "bluetooth", "2.4ghz", "dongle", "multipoint", "dropout", "wake", "usb-c"),
            query_terms=("wireless connectivity", "bluetooth switching"),
        ),
        Dimension(
            name="Software & Customization",
            rationale="Remapping, macros, QMK/VIA support and driver bloat.",
            keywords=("software", "qmk", "via", "mac", "windows", "macro", "bloat", "profile", "firmware"),
            query_terms=("software customization", "qmk via"),
        ),
        Dimension(
            name="Battery & Ergonomics",
            rationale="Weight, hand/wrist comfort and battery endurance.",
            keywords=("battery", "hours", "days", "weight", "grams", "ergonomic", "comfort", "wrist"),
            query_terms=("ergonomics comfort", "battery life"),
        ),
    ),
    "ereader": (
        Dimension(
            name="Screen & Frontlight",
            rationale="E-Ink sharpness, contrast, warm light evenness and page turn speed.",
            keywords=("screen", "e-ink", "carta", "kaleido", "frontlight", "warm light", "glare", "ghosting", "refresh"),
            query_terms=("screen frontlight", "page turn speed"),
        ),
        Dimension(
            name="Battery Life",
            rationale="Weeks of reading endurance per charge.",
            keywords=("battery", "weeks", "charge", "usb-c", "drain", "standby"),
            query_terms=("battery life", "drain"),
        ),
        Dimension(
            name="Ecosystem & Formats",
            rationale="Store lock-in, sideloading, EPUB/PDF support and library integration.",
            keywords=("epub", "pdf", "sideload", "calibre", "libby", "overdrive", "ads", "store", "stylus", "notes"),
            query_terms=("formats sideloading", "libby support"),
        ),
    ),
    "air_purifier": (
        Dimension(
            name="Filtration & Air Quality",
            rationale="HEPA particulate capture, VOC/odour reduction and sensor accuracy.",
            keywords=("hepa", "filter", "pm2.5", "dust", "allergies", "smoke", "odour", "odor", "voc", "sensor"),
            query_terms=("filtration test", "smoke dust"),
        ),
        Dimension(
            name="Room Coverage & Airflow",
            rationale="CADR rating, air changes per hour and real room sizing.",
            keywords=("cadr", "room", "sq ft", "airflow", "fan", "ach", "coverage"),
            query_terms=("cadr room size", "airflow"),
        ),
        Dimension(
            name="Noise & Filter Cost",
            rationale="Sleep-mode decibels and annual replacement filter expense.",
            keywords=("noise", "quiet", "sleep", "decibel", "hum", "filter cost", "replacement", "expensive"),
            query_terms=("noise level sleep", "replacement filter cost"),
        ),
    ),
}


CATEGORY_ALIASES: dict[str, tuple[str, ...]] = {
    "headphones": (
        "headphone", "headphones", "headset", "earbuds", "earphone", "earphones", "iem",
        "over-ear", "on-ear", "anc headphones", "wireless headphones",
    ),
    "laptop": ("laptop", "notebook", "ultrabook", "macbook", "chromebook", "gaming laptop", "thinkpad"),
    "smartphone": ("smartphone", "phone", "iphone", "android phone", "mobile phone", "handset", "galaxy s", "pixel"),
    "kitchen_appliance": (
        "coffee machine", "espresso machine", "coffee maker", "blender", "air fryer",
        "toaster", "kettle", "food processor", "kitchen appliance", "grinder", "stand mixer",
        "mixer", "rice cooker", "pressure cooker", "instant pot", "pizza oven",
    ),
    "tablet": ("tablet", "ipad", "galaxy tab", "e-note", "slate"),
    "smartwatch": (
        "smartwatch", "smart watch", "fitness tracker", "fitness watch", "running watch",
        "apple watch", "smart ring", "activity tracker", "wearable",
    ),
    "camera": (
        "camera", "mirrorless", "dslr", "action camera", "action cam", "camcorder",
        "pocket camera", "gimbal camera", "dashcam",
    ),
    "tv_monitor": (
        "tv", "television", "oled tv", "qled tv", "smart tv", "monitor", "gaming monitor",
        "4k monitor", "ultrawide monitor",
    ),
    "speaker": (
        "speaker", "speakers", "bluetooth speaker", "smart speaker", "soundbar",
        "portable speaker", "studio monitor",
    ),
    "gaming": (
        "gaming console", "console", "handheld", "gaming handheld", "vr headset",
        "mixed reality", "steam deck", "playstation", "xbox", "nintendo switch",
    ),
    "vacuum": (
        "vacuum", "robot vacuum", "cordless vacuum", "stick vacuum", "robot mop",
        "carpet cleaner", "wet dry vacuum",
    ),
    "peripheral": (
        "keyboard", "mechanical keyboard", "mouse", "gaming mouse", "trackball",
        "webcam", "microphone", "usb mic", "audio interface", "controller",
    ),
    "ereader": ("e-reader", "ereader", "kindle", "kobo", "e-ink tablet"),
    "air_purifier": ("air purifier", "purifier", "humidifier", "dehumidifier", "air cleaner"),
}

KNOWN_BRANDS: set[str] = {
    "sony", "bose", "apple", "airpods", "ipad", "watch", "macbook", "iphone",
    "samsung", "galaxy", "sennheiser", "jbl", "anker", "soundcore",
    "dell", "lenovo", "thinkpad", "hp", "asus", "rog", "zenbook", "acer", "razer",
    "microsoft", "surface", "xbox", "google", "pixel", "nest",
    "xiaomi", "redmi", "oneplus", "nothing", "cmf", "beyerdynamic", "audio-technica",
    "shure", "rode", "elgato", "focusrite", "sonos", "bowers", "denon", "polk",
    "delonghi", "breville", "sage", "philips", "dyson", "nespresso", "gaggia",
    "ninja", "instant", "kitchenaid", "vitamix", "keurig", "cuisinart", "smeg",
    "thermomix", "weber", "traeger", "ooni", "sodastream", "cosori",
    "logitech", "steelseries", "framework", "keychron", "akko", "nuphy", "wooting",
    "motorola", "moto", "motorloa", "oppo", "vivo", "realme", "nokia", "huawei",
    "honor", "poco", "iqoo", "infinix", "tecno", "zte", "tcl", "hisense", "lg",
    "garmin", "fitbit", "amazfit", "suunto", "polar", "coros", "oura", "whoop",
    "withings", "casio", "g-shock", "seiko", "peloton", "wahoo", "theragun", "hyperice",
    "canon", "nikon", "fujifilm", "panasonic", "olympus", "leica", "gopro", "dji", "insta360",
    "beats", "skullcandy", "kindle", "kobo", "boox", "remarkable",
    "nintendo", "switch", "playstation", "ps5", "valve", "steam", "steamdeck",
    "meta", "oculus", "quest", "msi", "gigabyte", "corsair", "hyperx", "alienware",
    "benq", "aoc", "viewsonic", "roku", "epson", "brother", "ubiquiti", "unifi",
    "netgear", "tp-link", "eero", "synology", "sandisk", "crucial", "seagate", "ugreen",
    "belkin", "caldigit", "boat", "noise", "fire-boltt", "pebble",
    "roborock", "dreame", "eufy", "ecovacs", "irobot", "roomba", "shark", "bissell",
    "tineco", "miele", "bosch", "makita", "dewalt", "milwaukee", "ryobi",
    "levoit", "coway", "blueair", "winix", "yamaha", "fiio", "topping", "moondrop",
    "akg", "harman", "kardon", "focal", "kef", "klipsch", "edifier", "marshall", "jabra",
    "herman", "miller", "secretlab", "steelcase", "bambu", "prusa", "creality",
    "yeti", "patagonia", "trek", "specialized", "tesla", "toyota", "honda",
}

BRAND_ALIASES: dict[str, str] = {
    "motorloa": "Motorola",
    "motorola": "Motorola",
    "moto": "Motorola",
    "steam": "Valve",
    "steamdeck": "Valve",
    "deck": "Valve",
    "quest": "Meta",
    "oculus": "Meta",
    "dji": "DJI",
    "gopro": "GoPro",
    "insta360": "Insta360",
    "herman": "Herman Miller",
    "airpods": "Apple",
    "macbook": "Apple",
    "iphone": "Apple",
    "ipad": "Apple",
    "watch": "Apple",
    "galaxy": "Samsung",
    "pixel": "Google",
    "nest": "Google",
    "soundcore": "Anker",
    "thinkpad": "Lenovo",
    "surface": "Microsoft",
    "xbox": "Microsoft",
    "playstation": "Sony",
    "ps5": "Sony",
    "switch": "Nintendo",
    "kindle": "Amazon",
    "roomba": "iRobot",
    "irobot": "iRobot",
    "lg": "LG",
    "hp": "HP",
    "msi": "MSI",
    "aoc": "AOC",
    "jbl": "JBL",
    "kef": "KEF",
    "akg": "AKG",
    "cmf": "Nothing",
    "rog": "ASUS",
    "zenbook": "ASUS",
    "bambu": "Bambu Lab",
}


def resolve_category_key(*hints: str | None) -> tuple[str, bool]:
    """Map free-text category hints onto a catalog key.

    Returns ``(key, matched)``. ``matched`` is False when we fall back to the
    generic dimension set, which the planner records in the plan and the report
    discloses.
    """

    haystack = " ".join(hint.lower() for hint in hints if hint)
    best_key: str | None = None
    best_len = 0
    for key, aliases in CATEGORY_ALIASES.items():
        for alias in aliases:
            if alias in haystack and len(alias) > best_len:
                best_key, best_len = key, len(alias)
    if best_key:
        return best_key, True
    return "generic", False


def dimensions_for(category_key: str) -> tuple[Dimension, ...]:
    specific = CATEGORY_DIMENSIONS.get(category_key, GENERIC_DIMENSIONS)
    return specific + UNIVERSAL_DIMENSIONS
