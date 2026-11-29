import sqlite3
import os

DB_PATH = os.getenv(
    "DB_PATH", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "resources", "store.db"))
)


def create_database():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            price REAL,
            description TEXT,
            is_organic INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            user_id INTEGER,
            rating REAL,
            reviewer_name TEXT,
            review_text TEXT,
            FOREIGN KEY (product_id) REFERENCES products(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            price REAL NOT NULL,
            user_id INTEGER,
            ordered_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (product_id) REFERENCES products(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Preserve pre-existing prototype databases while adding account ownership.
    for table in ("reviews", "orders"):
        cursor.execute(f"PRAGMA table_info({table})")
        columns = {row[1] for row in cursor.fetchall()}
        if "user_id" not in columns:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN user_id INTEGER REFERENCES users(id)")

    products = [
        # --- Honey (8) ---
        (1,  "Organic Forest Honey",           "honey",        399, "Pure organic forest honey, raw and unpasteurized",                 1),
        (2,  "Sundarbans Wild Honey",        "honey",        449, "Natural wildflower honey harvested from Sundarbans mangroves",       0),
        (3,  "Organic Sidr Honey",           "honey",        899, "Premium organic Sidr honey, thick and aromatic",                   1),
        (4,  "Jamun Honey",                  "honey",        349, "Indian blackberry blossom honey, mildly tangy and rich",             0),
        (5,  "Organic Tulsi Honey",          "honey",        425, "Organic honey infused with holy basil nectar, immunity-friendly",     1),
        (6,  "Mustard Blossom Honey",        "honey",        249, "Light golden honey from mustard fields, smooth finish",              0),
        (7,  "Organic Acacia Honey",         "honey",        549, "Light and mild organic acacia honey, low glycemic index",            1),
        (8,  "Multiflora Raw Honey",         "honey",        320, "Unfiltered multiflora honey from regional Indian apiaries",          0),
        # --- Oils & Ghee (5) ---
        (9,  "Organic A2 Gir Cow Ghee",      "oil",          799, "Bilona-churned organic A2 cow ghee, rich aroma and granular texture", 1),
        (10, "Kachi Ghani Mustard Oil",      "oil",          210, "Cold-pressed kachi ghani mustard oil, pungent for cooking",          0),
        (11, "Organic Cold-Pressed Sesame Oil","oil",        340, "Unrefined organic sesame til oil for cooking and traditional use",   1),
        (12, "Cold-Pressed Groundnut Oil",   "oil",          260, "Traditional peanut oil, nutty flavor and high smoke point",          0),
        (13, "Organic Virgin Coconut Oil",   "oil",          395, "Cold-pressed virgin coconut oil, unrefined and aromatic",           1),
        # --- Nuts & Seeds (5) ---
        (14, "Organic Mamra Almonds",        "nuts",         699, "Raw organic Mamra almonds, nutrient-dense and crunchy",             1),
        (15, "Roasted Salted Cashews",       "nuts",         499, "Whole roasted cashews with light salt seasoning",                  0),
        (16, "Organic Flax & Chia Blend",    "seeds",        275, "Organic roasted flax and chia seed mix, high in omega-3 and fiber", 1),
        (17, "Roasted Fox Nuts (Makhana)",   "seeds",        240, "Lightly roasted popped lotus seeds, crunchy low-calorie snack",      0),
        (18, "Organic Pumpkin Seeds",        "seeds",        299, "Raw organic green pumpkin seeds, rich in zinc and magnesium",        1),
        # --- Grains, Lentils & Millets (8) ---
        (19, "Organic Foxtail Millet",       "grains",       149, "Hulled organic foxtail millet, gluten-free and high in fiber",      1),
        (20, "Aged Basmati Rice",            "grains",       225, "Extra-long grain aged basmati rice, aromatic and fluffy",            0),
        (21, "Organic Toor Dal",             "grains",       195, "Unpolished organic split pigeon peas, staple for dal",             1),
        (22, "Organic Moong Dal",            "grains",       175, "Split yellow mung beans, easy to digest and protein-rich",           0),
        (23, "Organic Ragi Flour",           "grains",       110, "Stone-ground organic finger millet flour, rich in calcium",          1),
        (24, "Thick Poha (Flattened Rice)",  "grains",        75, "Traditional flattened rice flakes for quick breakfast recipes",       0),
        (25, "Organic Khapli Wheat Atta",    "grains",       185, "Whole-grain organic emmer wheat flour, stone-milled",              1),
        (26, "Chana Dal",                    "grains",       130, "Split Bengal gram lentils with sweet nutty flavor",                  0),
        # --- Tea & Coffee (5) ---
        (27, "Organic Darjeeling First Flush","tea",         549, "Single-estate organic Darjeeling tea, floral and brisk",            1),
        (28, "Assam CTC Masala Chai Blend",  "tea",          240, "Strong Assam tea leaves blended with cardamom, ginger and clove",   0),
        (29, "Organic Nilgiri Green Tea",    "tea",          320, "High-grown organic Nilgiri green tea leaves, refreshing brew",      1),
        (30, "Coorg Arabica Filter Coffee",  "coffee",       449, "Medium-dark roast Coorg Arabica coffee, rich body and aroma",       1),
        (31, "Chicory Blend Filter Coffee",  "coffee",       260, "South Indian style ground coffee with roasted chicory",              0),
        # --- Snacks (4) ---
        (32, "Organic Jaggery Chikki",       "snacks",       149, "Peanut and organic jaggery brittle snack, crunchy and sweet",       1),
        (33, "Banana Chips",                 "snacks",       120, "Thinly sliced salted Kerala banana chips, crisp texture",            0),
        (34, "Organic Roasted Makhana Mix",  "snacks",       199, "Organic fox nuts tossed with herbs, black pepper and rock salt",     1),
        (35, "Masala Murmura (Puffed Rice)", "snacks",        85, "Spiced puffed rice snack with peanuts and roasted gram",             0),
        # --- Dairy Alternatives (3) ---
        (36, "Organic Unsweetened Soy Milk", "dairy-alt",    135, "Plant-based organic soy milk, high protein and creamy",            1),
        (37, "Barista Oat Milk",             "dairy-alt",    199, "Creamy oat milk formulated for coffee and tea",                    0),
        (38, "Organic Coconut Milk",         "dairy-alt",    125, "Thick organic coconut milk for curries, gravies and desserts",     1),
    ]
    cursor.executemany(
        "INSERT INTO products VALUES (?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(id) DO UPDATE SET name=excluded.name, category=excluded.category, "
        "price=excluded.price, description=excluded.description, is_organic=excluded.is_organic",
        products,
    )

    # Avg ratings (for reference):
    # Honey:      1→4.625✓  2→3.833  3→4.833($$)  4→3.5  5→4.625✓  6→4.167  7→4.75✓  8→4.0
    # Oils:       9→4.67   10→3.67  11→4.5        12→4.33
    # Nuts/Seeds: 13→4.75  14→4.0   15→4.5        16→3.75
    # Grains:     17→4.67  18→4.33  19→4.5        20→3.83
    # Tea/Coffee: 21→4.67  22→4.17  23→4.75       24→4.0
    # Snacks:     25→4.5   26→3.83  27→4.67       28→3.67
    # Dairy-alt:  29→4.5   30→4.33  31→4.5        32→3.67
    reviews = [
        # Honey
        (1,  5.0, "Aarav",    "Amazing forest honey! Best I've ever tried."),
        (1,  4.0, "Priya",    "Good quality, very pure, will buy again."),
        (1,  5.0, "Rohan",    "Excellent raw flavor, tastes completely natural."),
        (1,  4.5, "Ananya",   "Very good, love that it's unpasteurized."),
        (2,  4.0, "Vikram",   "Authentic Sundarbans taste, decent for the price."),
        (2,  3.5, "Sneha",    "Good texture, slightly strong aroma."),
        (2,  4.0, "Karthik",  "Good everyday honey for warm water."),
        (3,  5.0, "Meera",    "Worth every rupee, incredible thick quality."),
        (3,  4.5, "Arjun",    "Rich aroma and great immunity booster."),
        (3,  5.0, "Divya",    "Best Sidr honey I have ever tasted."),
        (4,  3.5, "Rahul",    "Nice mildly tangy taste, good for mornings."),
        (4,  3.5, "Pooja",    "Good Jamun flavor, works well in herbal tea."),
        (4,  3.5, "Siddharth","Decent quality, not overly sweet."),
        (5,  5.0, "Neha",     "Lovely tulsi infusion, great for throat and tea."),
        (5,  4.0, "Aditya",   "Good herbal honey, unique soothing taste."),
        (5,  5.0, "Kavita",   "Love the holy basil notes and purity."),
        (5,  4.5, "Manish",   "Great organic option for daily wellness."),
        (6,  4.0, "Shruti",   "Nice light golden color and smooth finish."),
        (6,  4.5, "Nikhil",   "Mild and pleasant mustard blossom flavor."),
        (6,  4.0, "Swati",    "Good for drizzling on rotis and toast."),
        (7,  5.0, "Gaurav",   "Perfect mild flavor, doesn't crystallize easily!"),
        (7,  4.5, "Ritu",     "Excellent light honey for daily use."),
        (7,  4.5, "Varun",    "Great product, very clean and pure taste."),
        (7,  5.0, "Deepika",  "Wonderful quality, highly recommend."),
        (8,  4.0, "Abhishek", "Good raw multiflora honey at a fair price."),
        (8,  4.0, "Nandini",  "Tastes fresh and natural."),
        (8,  4.0, "Suresh",   "Solid everyday household honey."),
        # Oils & Ghee
        (9,  5.0, "Lakshmi",  "Authentic bilona aroma and rich granular texture."),
        (9,  4.5, "Rajesh",   "Pure A2 ghee, elevates dal and rotis instantly."),
        (9,  5.0, "Sunita",   "Best organic ghee I've bought online."),
        (10, 4.0, "Amit",     "Strong pungent kachi ghani flavor, great for sabzi."),
        (10, 3.5, "Rekha",    "Good traditional mustard oil, does the job well."),
        (10, 4.0, "Harish",   "Authentic sharpness for pickles and curries."),
        (11, 5.0, "Padma",    "Great cold-pressed til oil, very fresh aroma."),
        (11, 4.0, "Venkatesh","Good for South Indian cooking and tempering."),
        (11, 4.5, "Anjali",   "Pure unrefined quality, love it."),
        (12, 4.5, "Prakash",  "Lovely nutty flavor and great for deep frying."),
        (12, 4.0, "Madhavi",  "Good all-purpose cooking oil."),
        (12, 4.5, "Kiran",    "Clean cold-pressed groundnut taste."),
        (13, 5.0, "Gayatri",  "Smells like fresh coconuts, super pure."),
        (13, 4.5, "Sandeep",  "Great for both cooking and hair care."),
        (13, 4.5, "Tara",     "Excellent virgin coconut oil quality."),
        # Nuts & Seeds
        (14, 5.0, "Vikas",    "Rich oil content and crunchy, authentic Mamra."),
        (14, 4.5, "Isha",     "Love soaking these overnight, very fresh."),
        (14, 4.5, "Ramesh",   "Worth the price for genuine organic Mamra."),
        (14, 5.0, "Komal",    "Best almonds I've ordered online."),
        (15, 4.0, "Pankaj",   "Big whole cashews with just the right salt."),
        (15, 4.0, "Shilpa",   "Tasty and crunchy evening snack."),
        (15, 4.0, "Mohan",    "Good quality Goan-style cashews."),
        (16, 4.5, "Pallavi",  "Easy to sprinkle on curd and smoothies."),
        (16, 4.5, "Tarun",    "Great omega-3 and fiber boost, very fresh."),
        (16, 4.5, "Bhavna",   "Nicely roasted flax and chia mix."),
        (17, 4.5, "Rakesh",   "Super crisp makhana, zero soggy pieces."),
        (17, 4.0, "Seema",    "Healthy guilt-free snack with evening chai."),
        (17, 4.5, "Ashok",    "Lightly roasted and very fresh."),
        (18, 4.5, "Geeta",    "Plump green pumpkin seeds, very crunchy."),
        (18, 4.5, "Yash",     "Great zinc source, clean and fresh."),
        (18, 4.0, "Jaya",     "Good quality seeds for salads and snacking."),
        # Grains, Lentils & Millets
        (19, 5.0, "Savita",   "Cooks fluffy like rice, great healthy swap."),
        (19, 4.5, "Dinesh",   "Clean organic foxtail millet, cooks evenly."),
        (19, 4.5, "Usha",     "Best kangni millet I've tried for upma."),
        (20, 4.5, "Farhan",   "Long grains and wonderful aroma for biryani."),
        (20, 4.0, "Zoya",     "Fluffy and non-sticky aged basmati."),
        (20, 4.5, "Imran",    "Great grain length and fragrance."),
        (21, 4.5, "Chitra",   "Cooks soft quickly and tastes very wholesome."),
        (21, 4.5, "Balaji",   "Love that it is unpolished organic toor dal."),
        (21, 4.5, "Lata",     "Great flavor for daily sambar and dal tadka."),
        (22, 4.0, "Sameer",   "Clean yellow moong dal, makes great khichdi."),
        (22, 4.0, "preeti",   "Easy to digest and cooks fast."),
        (22, 4.0, "Naveen",   "Good everyday quality dal."),
        (23, 4.5, "Radha",    "Fine stone-ground ragi flour, great for dosas."),
        (23, 4.5, "Shankar",  "Freshly milled, makes soft ragi rotis."),
        (23, 4.0, "Vaishali", "Good calcium-rich flour for porridge."),
        (24, 4.0, "Milind",   "Doesn't turn mushy when washed, great for kanda poha."),
        (24, 3.5, "Kalyani",  "Good thick poha flakes, decent value."),
        (24, 4.0, "Chetan",   "Makes fluffy breakfast poha easily."),
        (25, 5.0, "Shobha",   "Rotis stay soft for hours, great rustic taste."),
        (25, 4.5, "Girish",   "Authentic low-GI khapli wheat atta."),
        (25, 4.5, "Asha",     "Much easier on the stomach than regular atta."),
        (26, 4.0, "Mahesh",   "Clean chana dal, great for besan and tadka."),
        (26, 4.0, "Sarita",   "Good nutty flavor and cooks well."),
        (26, 4.0, "Vijay",    "Reliable pantry staple."),
        # Tea & Coffee
        (27, 5.0, "Ranjit",   "Delicate muscatel aroma, truly first flush."),
        (27, 4.5, "Anuradha", "Best Darjeeling leaf tea I've brewed at home."),
        (27, 4.5, "Subhash",  "Refreshing floral notes without bitterness."),
        (28, 4.5, "Hemant",   "Strong kadak chai with great cardamom-ginger kick."),
        (28, 4.0, "Archana",  "Perfect morning masala chai blend."),
        (28, 4.5, "Pramod",   "Rich color and bold Assam flavor."),
        (29, 4.5, "Shweta",   "Smooth Nilgiri green tea, not bitter at all."),
        (29, 4.0, "Kunal",    "Very refreshing post-meal tea."),
        (29, 4.5, "Tanvi",    "Clean whole leaves, great organic brew."),
        (30, 5.0, "Vinay",    "Rich Coorg aroma, makes an amazing decoction."),
        (30, 4.5, "Sonia",    "Smooth single-origin Arabica flavor."),
        (30, 5.0, "Raghav",   "Best filter coffee powder I've ordered online."),
        (31, 4.5, "Revathi",  "Classic South Indian filter kaapi taste."),
        (31, 4.0, "Murali",   "Good chicory balance, strong and frothy."),
        (31, 4.0, "Divakar",  "Solid everyday filter coffee blend."),
        # Snacks
        (32, 4.5, "Rupali",   "Crunchy peanuts and pure jaggery, not sticky."),
        (32, 4.5, "Nitin",    "Tastes just like traditional Lonavala chikki."),
        (32, 4.5, "Vandana",  "Great sweet craving fix without refined sugar."),
        (33, 4.5, "Ajay",     "Crispy thin Kerala banana chips, very fresh."),
        (33, 4.0, "Smita",    "Good coconut oil flavor and right salt."),
        (33, 4.0, "Prashant", "Addictive tea-time crunch."),
        (34, 4.5, "Ritika",   "Flavorful black pepper and herb seasoning."),
        (34, 4.5, "Alok",     "Crunchy organic makhana, great office snack."),
        (34, 4.0, "Minal",    "Light, tasty and well-spiced."),
        (35, 4.0, "Tejas",    "Crisp masala murmura with good peanut ratio."),
        (35, 3.5, "Poonam",   "Nice light snack, could use a bit more spice."),
        (35, 4.0, "Satish",   "Great base for quick evening bhel."),
        # Dairy Alternatives
        (36, 4.5, "Leena",    "Smooth unsweetened soy milk, high in protein."),
        (36, 4.0, "Dev",      "Works well in cold coffee and oats."),
        (36, 4.5, "Nisha",    "Clean organic taste without beany aftertaste."),
        (37, 4.5, "Kabir",    "Froths really well for home lattes and coffee."),
        (37, 4.0, "Rhea",     "Creamy texture and naturally mild sweetness."),
        (37, 4.5, "Aryan",    "Best oat milk available locally."),
        (38, 4.5, "Meenakshi","Thick and creamy, perfect for Kerala stew and curries."),
        (38, 4.5, "Joseph",   "Rich organic coconut milk, no artificial gums."),
        (38, 4.5, "Simran",   "Great consistency for gravies and desserts."),    ]
    # Seed sample reviews once. Re-running the Streamlit script must preserve
    # customer reviews submitted during a previous interaction.
    cursor.execute("SELECT COUNT(*) FROM reviews")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO reviews (product_id, rating, reviewer_name, review_text) VALUES (?, ?, ?, ?)",
            reviews,
        )

    conn.commit()
    conn.close()
    print(f"Database created at: {DB_PATH}")


if __name__ == "__main__":
    create_database()
