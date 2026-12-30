"""Idempotent seed script for default agency settings and starter demos (including live URLs & real previews).

Run from /backend:
    python seed.py
"""
from app.database import Base, SessionLocal, engine
from app.models import Demo, SiteSettings

STARTER_DEMOS = [
    {
        "title": "Fruit Box — Mr. Perfect Foods",
        "category": "Websites",
        "summary": "Fresh, vibrant D2C storefront for curated fruit boxes, seasonal favourites, and daily fruit bowls.",
        "problem_solved": (
            "Local fresh-food brands rely on clunky chat orders that slow down daily deliveries and repeat subscriptions. "
            "Fruit Box delivers a crisp, appetizing online storefront where customers browse seasonal boxes and order in seconds."
        ),
        "platform": "Mobile-Friendly E-Commerce",
        "tags": ["D2C Store", "Fresh Foods", "Seasonal", "Mobile-First"],
        "features": [
            "Appetizing storefront tailored for colourful fruit boxes & bowls",
            "Seasonal favourites and curated combo box merchandising",
            "Frictionless mobile shopping built for quick daily orders",
            "Strong brand storytelling that builds instant customer trust",
            "SEO-ready product pages for local delivery discovery",
        ],
        "live_url": "https://mrperfectfoods.com/",
        "mockup_style": "marketplace",
        "image_url": "/previews/fruitbox.mp4",
        "is_published": True,
        "is_featured_hero": True,
        "sort_order": 1,
    },
    {
        "title": "Bakery Management System",
        "category": "Custom Software",
        "summary": "Track daily oven batches, custom cake orders, expiry dates, and counter sales in one live app.",
        "problem_solved": (
            "Local bakeries were juggling paper order slips, missed cake pickup times, and untracked ingredient waste. "
            "This system unifies pre-orders, batch production, counter billing, and morning stock sheets so the owner knows exact profit every evening.\n\n"
            "Try the Live Demo — Email: terra@gmail.com | Password: terralensinnovations@123"
        ),
        "platform": "Web App & Tablet",
        "tags": ["Production", "Pre-Orders", "Inventory", "Live Login"],
        "features": [
            "Custom cake order calendar with advance deposit tracking",
            "Live oven batch & raw-ingredient consumption logs",
            "Fast touchscreen counter billing with thermal receipt printing",
            "Expiry alerts for perishable shelves and ready-made items",
            "Demo login email: terra@gmail.com",
            "Demo login password: terralensinnovations@123",
        ],
        "live_url": "https://bms-eug.pages.dev/",
        "mockup_style": "bakery",
        "image_url": "/previews/bms.mp4",
        "is_published": True,
        "is_featured_hero": True,
        "sort_order": 2,
    },
    {
        "title": "TerraLens Pvt Ltd — GIS & IT Solutions",
        "category": "Websites",
        "summary": "Modern corporate agency website showcasing GIS, geospatial mapping, and custom IT solutions.",
        "problem_solved": (
            "Technical service companies often struggle to explain complex GIS and software capabilities clearly to decision-makers. "
            "TerraLens presents geospatial mapping, IT services, and enterprise credibility in a fast, authoritative digital presence."
        ),
        "platform": "Web App & Corporate Site",
        "tags": ["GIS & Mapping", "Corporate Site", "IT Solutions", "SEO Ready"],
        "features": [
            "Clear positioning for GIS, geospatial, and IT services",
            "Fast-loading responsive layout across desktop and mobile",
            "Structured capability overview built for B2B client pitches",
            "Clean editorial visual hierarchy and contact conversion flow",
            "Edge-deployed for instant global page loads",
        ],
        "live_url": "https://terralens-localhost.pages.dev/",
        "mockup_style": "website",
        "image_url": "/previews/terralens.mp4",
        "is_published": True,
        "is_featured_hero": True,
        "sort_order": 3,
    },
    {
        "title": "OorSpecial — Regional & Wholesale Marketplace",
        "category": "Websites",
        "summary": "Live multi-product marketplace for authentic GI-tagged specialties, traditional foods, and wholesale orders.",
        "problem_solved": (
            "Regional specialty makers struggled to reach retail and wholesale buyers outside their hometowns. "
            "OorSpecial brings GI-tagged Tamil Nadu foods, handicrafts, and bulk wholesale inquiries together in one fast, mobile-first storefront."
        ),
        "platform": "Mobile-Friendly Web App",
        "tags": ["GI-Tagged", "Marketplace", "Wholesale", "E-Commerce"],
        "features": [
            "Curated catalog of authentic GI-tagged regional products",
            "Dedicated retail shopping and B2B wholesale ordering flow",
            "Clean category discovery built for mobile shoppers",
            "Fast page performance optimized for organic search",
            "Easy product & stock management from the backend",
        ],
        "live_url": "https://oorspecial.com/",
        "mockup_style": "marketplace",
        "image_url": "/previews/oorspecial.mp4",
        "is_published": True,
        "is_featured_hero": False,
        "sort_order": 4,
    },
    {
        "title": "TLX — Verified Land & Real Estate Marketplace",
        "category": "Websites",
        "summary": "High-trust verified land and property marketplace designed to turn browsers into serious site-visit leads.",
        "problem_solved": (
            "Property buyers waste time chasing unverified plots and scattered PDF brochures on WhatsApp. "
            "TLX organizes verified land and real estate listings into a crisp, trustworthy digital showcase with instant inquiry flows."
        ),
        "platform": "Mobile-Friendly Website",
        "tags": ["Real Estate", "Verified Plots", "Listings", "Lead Capture"],
        "features": [
            "Verified land & property listing cards with clear specifications",
            "Fast mobile browsing for buyers and brokers on the move",
            "Structured location and property discovery experience",
            "Direct inquiry flow built to generate qualified site visits",
            "Clean modern aesthetic engineered for high buyer trust",
        ],
        "live_url": "https://tlx-opr.pages.dev/",
        "mockup_style": "realestate",
        "image_url": "/previews/tlx.mp4",
        "is_published": True,
        "is_featured_hero": False,
        "sort_order": 5,
    },
    {
        "title": "Smart Retail Billing & GST POS",
        "category": "Billing Softwares",
        "summary": "Lightning-fast barcode billing, GST-ready invoices, low-stock alerts, and daily cash reconciliation.",
        "problem_solved": (
            "Busy retail shops suffered slow checkout queues and messy month-end GST filings done manually from registers. "
            "Our POS cuts billing time per customer in half and exports clean accountant-ready tax summaries instantly."
        ),
        "platform": "Windows Desktop & Web",
        "tags": ["GST Ready", "Barcode POS", "Stock Alerts", "Thermal Print"],
        "features": [
            "Sub-second barcode scanning with keyboard-first shortcuts",
            "Automatic CGST / SGST / IGST invoice generation (A4 & 80mm thermal)",
            "Customer credit ledger (Udhaar) with payment reminders",
            "Real-time stock deduction and reorder threshold notifications",
            "Multi-counter support with role-based staff permissions",
        ],
        "live_url": None,
        "mockup_style": "billing",
        "image_url": None,
        "is_published": True,
        "is_featured_hero": False,
        "sort_order": 6,
    },
    {
        "title": "Auto Weighing Management System",
        "category": "Custom Software",
        "summary": "Direct weighbridge serial integration for instant gross/tare capture, vehicle slips, and tamper-proof logs.",
        "problem_solved": (
            "Manual weight entry at weighbridges created billing disputes, typos, and slow truck turnarounds. "
            "Connecting the indicator directly to the PC automates weight capture, prints slips instantly, and keeps an auditable ledger."
        ),
        "platform": "Windows Desktop",
        "tags": ["RS-232 Serial", "Weighbridge", "Slip Print", "Audit Logs"],
        "features": [
            "Automatic weight read directly from digital weighbridge indicator",
            "Two-pass gross/tare capture linked by vehicle number",
            "Tamper-proof timestamped slips with optional camera snapshot",
            "Party-wise billing, rate cards, and monthly tonnage exports",
            "Works 100% offline with automatic cloud backup when online",
        ],
        "live_url": None,
        "mockup_style": "weighing",
        "image_url": None,
        "is_published": True,
        "is_featured_hero": False,
        "sort_order": 7,
    },
    {
        "title": "Wholesale & Distributor Billing Suite",
        "category": "Billing Softwares",
        "summary": "B2B ordering portal and bulk GST invoicing tailored for regional distributors, agencies, and trade suppliers.",
        "problem_solved": (
            "Distributors spent hours every evening re-typing phone orders and chasing overdue retailer balances across spreadsheets. "
            "This suite lets retailers browse live prices, generates batch invoices, and tracks every rupee receivable cleanly."
        ),
        "platform": "Web App & Desktop",
        "tags": ["B2B Billing", "Ledger", "Rate Slabs", "Bulk Invoice"],
        "features": [
            "Tiered wholesale pricing slabs and scheme discounts per party",
            "One-click conversion from order sheet to GST tax invoice",
            "Aging receivables report with party-wise outstanding balances",
            "Dispatch challan generation and route-wise delivery summaries",
            "Export Excel/PDF ledgers formatted for Tally and CA review",
        ],
        "live_url": None,
        "mockup_style": "website",
        "image_url": None,
        "is_published": True,
        "is_featured_hero": False,
        "sort_order": 8,
    },
]


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        settings_row = db.query(SiteSettings).filter(SiteSettings.id == 1).first()
        if settings_row is None:
            settings_row = SiteSettings(
                id=1,
                agency_name="Crafted Digital Studio",
                badge_text="Available for New Business Projects",
                whatsapp_number="919876543210",
                phone="+91 98765 43210",
                email="hello@crafteddigital.studio",
                stat_websites="15+",
                stat_billing="5+",
                stat_custom="5+",
                stat_support="100%",
            )
            db.add(settings_row)
            print("Seeded default site_settings.")
        else:
            print("site_settings already exists; skipping.")

        inserted = 0
        for item in STARTER_DEMOS:
            exists = db.query(Demo).filter(Demo.title == item["title"]).first()
            if exists is None:
                db.add(Demo(**item))
                inserted += 1

        db.commit()
        print(f"Seed complete. Inserted {inserted} new demo(s).")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
