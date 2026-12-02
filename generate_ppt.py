"""
Generates the ShareShelf classroom PowerPoint presentation (.pptx)
with clean modern styling, high contrast, cards, and structured content.
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    # 16:9 Widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    blank_layout = prs.slide_layouts[6]

    # Color Palette
    C_PRIMARY = RGBColor(5, 150, 105)       # Emerald Green
    C_DARK = RGBColor(15, 23, 42)           # Deep Navy/Slate 900
    C_LIGHT_BG = RGBColor(248, 250, 252)    # Slate 50
    C_CARD_BG = RGBColor(255, 255, 255)     # White
    C_TEXT = RGBColor(30, 41, 59)           # Slate 800
    C_MUTED = RGBColor(100, 116, 139)       # Slate 500
    C_ACCENT_BLUE = RGBColor(37, 99, 235)   # Blue
    C_ACCENT_PURPLE = RGBColor(147, 51, 234)# Purple
    C_ACCENT_AMBER = RGBColor(217, 119, 6)  # Amber

    def set_slide_background(slide, color):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = color
        bg.line.fill.background()
        return bg

    def add_header(slide, tag_text, title_text, dark_mode=False):
        # Tag
        tb_tag = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(0.4))
        p_tag = tb_tag.text_frame.paragraphs[0]
        p_tag.text = tag_text.upper()
        p_tag.font.size = Pt(11)
        p_tag.font.bold = True
        p_tag.font.color.rgb = C_PRIMARY if dark_mode else C_PRIMARY

        # Title
        tb_title = slide.shapes.add_textbox(Inches(0.8), Inches(0.85), Inches(11.7), Inches(0.8))
        p_title = tb_title.text_frame.paragraphs[0]
        p_title.text = title_text
        p_title.font.size = Pt(26)
        p_title.font.bold = True
        p_title.font.color.rgb = RGBColor(255, 255, 255) if dark_mode else C_DARK

    # =========================================================================
    # SLIDE 1: TITLE SLIDE (Dark Navy Hero)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1, C_DARK)

    # Main Badge
    tb = s1.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(11.3), Inches(0.5))
    p = tb.text_frame.paragraphs[0]
    p.text = "COLLEGE PROJECT PRESENTATION  •  PYTHON & FLASK WITH DSA"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = C_PRIMARY

    # Title
    tb = s1.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(11.3), Inches(1.8))
    p = tb.text_frame.paragraphs[0]
    p.text = "ShareShelf"
    p.font.size = Pt(56)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)

    p2 = tb.text_frame.add_paragraph()
    p2.text = "Smart Redistribution System for Unused Resources"
    p2.font.size = Pt(28)
    p2.font.bold = True
    p2.font.color.rgb = RGBColor(52, 211, 153) # Light Emerald

    # Subtitle / Description
    tb = s1.shapes.add_textbox(Inches(1.0), Inches(4.2), Inches(11.3), Inches(1.2))
    p = tb.text_frame.paragraphs[0]
    p.text = "Connecting unused books, food, electronics, and clothes with students and community shelters."
    p.font.size = Pt(18)
    p.font.color.rgb = RGBColor(203, 213, 225)

    p3 = tb.text_frame.add_paragraph()
    p3.text = "Powered by Real DSA: Max-Heap Priority Queue, Prefix Trie, and Haversine Spatial Matching"
    p3.font.size = Pt(14)
    p3.font.color.rgb = RGBColor(148, 163, 184)

    # Footer note
    tb = s1.shapes.add_textbox(Inches(1.0), Inches(6.2), Inches(11.3), Inches(0.5))
    p = tb.text_frame.paragraphs[0]
    p.text = "Presented by: Student / Development Team  |  Tech Stack: Python 3, Flask, SQLite, Tailwind CSS"
    p.font.size = Pt(12)
    p.font.color.rgb = RGBColor(100, 116, 139)

    # =========================================================================
    # SLIDE 2: THE REAL-WORLD PROBLEM
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2, C_LIGHT_BG)
    add_header(s2, "The Real-World Motivation", "Why Did We Build ShareShelf?")

    cards_data = [
        ("📚 College Textbooks", "Students complete semester exams and expensive engineering books sit idle on shelves, while new juniors cannot afford them.", C_ACCENT_AMBER),
        ("🍲 Restaurant Surplus Food", "Bakeries and eateries prepare fresh, safe food daily that goes to waste at closing, while nearby shelters need food.", C_PRIMARY),
        ("💻 Laptops & Electronics", "Companies and individuals upgrade devices, retiring working laptops that underfunded schools desperately need.", C_ACCENT_BLUE),
        ("👕 Clothing & Warmth", "Winter coats and warm blankets remain locked in wardrobes during freezing seasons while homeless neighbors need warmth.", C_ACCENT_PURPLE)
    ]

    for i, (ctitle, cdesc, ccolor) in enumerate(cards_data):
        x = Inches(0.8 + i * 2.95)
        card = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.0), Inches(2.8), Inches(4.4))
        card.fill.solid()
        card.fill.fore_color.rgb = C_CARD_BG
        card.line.color.rgb = RGBColor(226, 232, 240)

        # Content
        tb = s2.shapes.add_textbox(x + Inches(0.2), Inches(2.2), Inches(2.4), Inches(4.0))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = ctitle
        p.font.size = Pt(17)
        p.font.bold = True
        p.font.color.rgb = ccolor

        p2 = tf.add_paragraph()
        p2.text = "\n" + cdesc
        p2.font.size = Pt(13)
        p2.font.color.rgb = C_TEXT

    # Bottom takeaway
    tb = s2.shapes.add_textbox(Inches(0.8), Inches(6.6), Inches(11.7), Inches(0.4))
    p = tb.text_frame.paragraphs[0]
    p.text = "Key Problem: Useful items are discarded simply because there is no smart platform connecting donors and receivers."
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = C_DARK

    # =========================================================================
    # SLIDE 3: WHAT IS SHARESHELF?
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3, C_LIGHT_BG)
    add_header(s3, "The Solution", "ShareShelf: Smart Redistribution System")

    # Left Box: Core Philosophy
    left_box = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.8))
    left_box.fill.solid()
    left_box.fill.fore_color.rgb = C_CARD_BG
    left_box.line.color.rgb = RGBColor(226, 232, 240)

    tb = s3.shapes.add_textbox(Inches(1.1), Inches(2.1), Inches(5.0), Inches(4.4))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Core Objectives"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = C_PRIMARY

    bullets = [
        "1. Reduce Waste: Divert usable items away from landfills.",
        "2. Promote Circular Sharing: Reuse resources multiple times.",
        "3. Equal Opportunity: Free course materials for needy students.",
        "4. Community Relief: Direct food and warmth to shelters quickly.",
        "5. Algorithmic Intelligence: Match people smartly, not randomly."
    ]
    for b in bullets:
        p = tf.add_paragraph()
        p.text = b
        p.font.size = Pt(14)
        p.font.color.rgb = C_TEXT

    # Right Box: Technical Pillars
    right_box = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.8))
    right_box.fill.solid()
    right_box.fill.fore_color.rgb = C_DARK
    right_box.line.fill.background()

    tb = s3.shapes.add_textbox(Inches(7.1), Inches(2.1), Inches(5.1), Inches(4.4))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "How It Solves The Challenge"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = RGBColor(52, 211, 153)

    tech_bullets = [
        "• Web App: Built using lightweight Python & Flask.",
        "• Smart Matching: Scores pairings by Category, Urgency, Distance, and Quantity.",
        "• Priority Queue (Max-Heap): Urgent needs are attended first.",
        "• Fast Search (Trie): Autocomplete on thousands of items in O(L) time.",
        "• Proximity (Haversine): Calculates distance in km to avoid shipping hassles."
    ]
    for tb_item in tech_bullets:
        p = tf.add_paragraph()
        p.text = tb_item
        p.font.size = Pt(14)
        p.font.color.rgb = RGBColor(241, 245, 249)

    # =========================================================================
    # SLIDE 4: THE THREE PARTICIPANTS
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4, C_LIGHT_BG)
    add_header(s4, "System Architecture", "The Three Core Participants")

    parts = [
        ("1. The Donor", "A person, student, restaurant, or business who has unused but functional resources.", "• Lists item title, category, quantity, condition\n• Sets urgency or expiry notes (for food)\n• Reviews receiver requests\n• Approves or rejects handover", C_PRIMARY),
        ("2. ShareShelf System", "The algorithmic brain that connects supply with demand fairly and efficiently.", "• Stores & indexes items via Prefix Trie\n• Organizes requests via Max-Heap\n• Calculates Haversine distance in km\n• Computes multi-factor match score (0-100%)", C_ACCENT_PURPLE),
        ("3. The Receiver", "An individual, college student, or NGO that requests needed resources.", "• Searches catalogue with live autocomplete\n• Posts custom requests with urgency level\n• Gets personalized match recommendations\n• Tracks handover: Requested -> Delivered", C_ACCENT_BLUE)
    ]

    for i, (title, role, bullets, col) in enumerate(parts):
        x = Inches(0.8 + i * 3.95)
        card = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.0), Inches(3.8), Inches(4.8))
        card.fill.solid()
        card.fill.fore_color.rgb = C_CARD_BG
        card.line.color.rgb = RGBColor(226, 232, 240)

        tb = s4.shapes.add_textbox(x + Inches(0.2), Inches(2.2), Inches(3.4), Inches(4.4))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = col

        p2 = tf.add_paragraph()
        p2.text = role + "\n"
        p2.font.size = Pt(13)
        p2.font.bold = True
        p2.font.color.rgb = C_TEXT

        p3 = tf.add_paragraph()
        p3.text = bullets
        p3.font.size = Pt(12)
        p3.font.color.rgb = C_MUTED

    # =========================================================================
    # SLIDE 5: 7-STEP COMPLETE WORKING PROCESS
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5, C_LIGHT_BG)
    add_header(s5, "Workflow Lifecycle", "The 7-Step Redistribution Process")

    steps = [
        ("Step 1", "Donor Registers", "Creates an account as a community donor."),
        ("Step 2", "Adds Resource", "Inputs name, category, quantity, condition, location."),
        ("Step 3", "System Stores", "Indexes into Trie and calculates GPS coordinates."),
        ("Step 4", "Receiver Requests", "Searches items or posts an urgent community need."),
        ("Step 5", "Smart Matching", "Algorithm scores compatibility & proximity."),
        ("Step 6", "Donor Accepts", "Donor approves request & reserves the item."),
        ("Step 7", "Exchanged & Logged", "Item is delivered and impact is recorded in ledger.")
    ]

    for i, (snum, stitle, sdesc) in enumerate(steps):
        x = Inches(0.8 + (i % 4) * 2.95) if i < 4 else Inches(1.8 + (i - 4) * 3.4)
        y = Inches(2.0) if i < 4 else Inches(4.5)
        w = Inches(2.8) if i < 4 else Inches(3.2)

        card = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, Inches(2.1))
        card.fill.solid()
        card.fill.fore_color.rgb = C_PRIMARY if i == 4 else C_CARD_BG
        card.line.color.rgb = RGBColor(226, 232, 240)

        tb = s5.shapes.add_textbox(x + Inches(0.15), y + Inches(0.15), w - Inches(0.3), Inches(1.8))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = snum
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255) if i == 4 else C_PRIMARY

        p2 = tf.add_paragraph()
        p2.text = stitle
        p2.font.size = Pt(15)
        p2.font.bold = True
        p2.font.color.rgb = RGBColor(255, 255, 255) if i == 4 else C_DARK

        p3 = tf.add_paragraph()
        p3.text = sdesc
        p3.font.size = Pt(11)
        p3.font.color.rgb = RGBColor(241, 245, 249) if i == 4 else C_MUTED

    # =========================================================================
    # SLIDE 6: WHY DSA? (THE MOST IMPORTANT PART)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6, C_DARK)
    add_header(s6, "Core Computer Science Concepts", "Why Normal Websites Fail & Why We Need DSA", dark_mode=True)

    # Comparison Grid
    tb = s6.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "Ordinary CRUD Websites"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = RGBColor(248, 113, 113) # Red

    cons = [
        "❌ First-Come First-Served (FIFO): An emergency shelter requesting food is queued behind someone asking for a novel.",
        "❌ Naive SQL LIKE '%term%': Full table scans slow down drastically as thousands of listings accumulate.",
        "❌ No Distance Awareness: Shows donations 500 km away that are impossible to transport.",
        "❌ Starvation Problem: Low priority requests are permanently buried and never fulfilled."
    ]
    for c in cons:
        p = tf.add_paragraph()
        p.text = "\n" + c
        p.font.size = Pt(13)
        p.font.color.rgb = RGBColor(226, 232, 240)

    # Right side: ShareShelf with DSA
    tb2 = s6.shapes.add_textbox(Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0))
    tf2 = tb2.text_frame
    tf2.word_wrap = True

    p = tf2.paragraphs[0]
    p.text = "ShareShelf with DSA"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = RGBColor(52, 211, 153) # Green

    pros = [
        "✅ Max-Heap Priority Queue: Critical food/shelter needs jump to root in O(log N) time.",
        "✅ Anti-Starvation Aging: Older requests accumulate priority points so they are never forgotten.",
        "✅ Prefix Trie: Autocompletes queries in O(L) time where L is word length, not database size.",
        "✅ Haversine Great-Circle Formula: Computes exact km distance and prioritizes neighborly pickups."
    ]
    for pr in pros:
        p = tf2.add_paragraph()
        p.text = "\n" + pr
        p.font.size = Pt(13)
        p.font.color.rgb = RGBColor(226, 232, 240)

    # =========================================================================
    # SLIDE 7: DSA PILLAR 1: MAX-HEAP PRIORITY QUEUE
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7, C_LIGHT_BG)
    add_header(s7, "Data Structure 1", "Max-Heap Priority Queue & Anti-Starvation Aging")

    # Formula Box
    f_box = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.9), Inches(11.7), Inches(1.4))
    f_box.fill.solid()
    f_box.fill.fore_color.rgb = C_DARK
    f_box.line.fill.background()

    tb = s7.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(11.3), Inches(1.2))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "Mathematical Priority Formula:"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = RGBColor(148, 163, 184)

    p2 = tf.add_paragraph()
    p2.text = "PriorityScore = UrgencyBaseWeight + (DaysWaiting × 5.0 AgingBonus)"
    p2.font.size = Pt(20)
    p2.font.bold = True
    p2.font.color.rgb = RGBColor(52, 211, 153)

    # 3 Explanation cards
    heap_cards = [
        ("Base Urgency Weights", "• Critical (Emergency Food/Shelter) = 100 pts\n• High (Needed in 2-3 Days) = 75 pts\n• Medium (General Request) = 45 pts\n• Low (Flexible/Anytime) = 20 pts", C_ACCENT_AMBER),
        ("Anti-Starvation Aging", "Why Aging Matters:\nIf high priority requests keep coming in, a low-priority request might never be fulfilled (Starvation).\n\nWith +5 pts per day, a Medium request waiting 10 days gains +50 pts (45 + 50 = 95), graduating to Critical level!", C_PRIMARY),
        ("Binary Heap Properties", "• Stored as an Array: Parent = (i-1)//2, Left = 2i+1, Right = 2i+2\n• Time to Insert (Sift-Up): O(log N)\n• Time to Pop Highest: O(log N)\n• Time to Peek Root: O(1)", C_ACCENT_PURPLE)
    ]

    for i, (htitle, htext, hcol) in enumerate(heap_cards):
        x = Inches(0.8 + i * 3.95)
        card = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(3.6), Inches(3.8), Inches(3.2))
        card.fill.solid()
        card.fill.fore_color.rgb = C_CARD_BG
        card.line.color.rgb = RGBColor(226, 232, 240)

        tb = s7.shapes.add_textbox(x + Inches(0.2), Inches(3.7), Inches(3.4), Inches(3.0))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = htitle
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = hcol

        p2 = tf.add_paragraph()
        p2.text = "\n" + htext
        p2.font.size = Pt(12)
        p2.font.color.rgb = C_TEXT

    # =========================================================================
    # SLIDE 8: DSA PILLAR 2: PREFIX TRIE
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8, C_LIGHT_BG)
    add_header(s8, "Data Structure 2", "Prefix Trie (Tree) for Instant Search Autocomplete")

    tb = s8.shapes.add_textbox(Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "How the Trie Works"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = C_PRIMARY

    bullets = [
        "• A Trie (Prefix Tree) is an ordered tree data structure used to store dynamic strings.",
        "• Instead of scanning every row in a database, each character branches into child nodes.",
        "• Example:\n   Root ── 'b' ── 'o' ── 'o' ── 'k' [Resource #1, #2]\n        └── 'l' ── 'a' ── 'p' ── 't' [Resource #5]",
        "• Multi-Token Indexing: ShareShelf indexes titles ('Algorithms'), categories ('Books'), and locations ('Brooklyn')."
    ]
    for b in bullets:
        p = tf.add_paragraph()
        p.text = "\n" + b
        p.font.size = Pt(13)
        p.font.color.rgb = C_TEXT

    # Right Card: Complexity Comparison
    r_card = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.8))
    r_card.fill.solid()
    r_card.fill.fore_color.rgb = C_CARD_BG
    r_card.line.color.rgb = RGBColor(226, 232, 240)

    tb2 = s8.shapes.add_textbox(Inches(7.1), Inches(2.1), Inches(5.1), Inches(4.4))
    tf2 = tb2.text_frame
    tf2.word_wrap = True

    p = tf2.paragraphs[0]
    p.text = "Complexity & Real-World Benefit"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = C_DARK

    trie_benefits = [
        "⚡ Search Time Complexity: O(L)\nWhere L is length of the query string (e.g., 'lap' takes only 3 node hops!).",
        "🐢 Naive Search Complexity: O(N)\nWhere N is total database records. At 100,000 items, normal SQL scan takes 100,000 checks, but Trie takes only 3!",
        "🔍 Instant Keystroke Feedback:\nAs the user types, suggestions appear with zero lag, displaying item quantity, condition, and distance."
    ]
    for tb_item in trie_benefits:
        p = tf2.add_paragraph()
        p.text = "\n" + tb_item
        p.font.size = Pt(13)
        p.font.color.rgb = C_TEXT

    # =========================================================================
    # SLIDE 9: DSA PILLAR 3: HAVERSINE FORMULA
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9, C_LIGHT_BG)
    add_header(s9, "Data Structure 3", "Haversine Geospatial Model: Location-Based Proximity")

    tb = s9.shapes.add_textbox(Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "Why Flat Distance (Euclidean) Fails"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = C_ACCENT_AMBER

    p2 = tf.add_paragraph()
    p2.text = "\nThe Earth is a sphere, not a flat plane. Normal distance (x2-x1) is inaccurate across cities and territories."
    p2.font.size = Pt(13)
    p2.font.color.rgb = C_TEXT

    p3 = tf.add_paragraph()
    p3.text = "\nHaversine Formula calculates the Great-Circle distance between two coordinates (lat1, lon1) & (lat2, lon2):\n"
    p3.font.size = Pt(13)
    p3.font.color.rgb = C_TEXT

    p4 = tf.add_paragraph()
    p4.text = "a = sin²(Δφ/2) + cos(φ1)·cos(φ2)·sin²(Δλ/2)\nc = 2 · atan2(√a, √(1-a))\nDistance = R · c   (where Earth R = 6,371 km)"
    p4.font.size = Pt(14)
    p4.font.bold = True
    p4.font.color.rgb = C_PRIMARY

    # Right Card: Exponential Decay
    r_card = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.8))
    r_card.fill.solid()
    r_card.fill.fore_color.rgb = C_DARK
    r_card.line.fill.background()

    tb2 = s9.shapes.add_textbox(Inches(7.1), Inches(2.1), Inches(5.1), Inches(4.4))
    tf2 = tb2.text_frame
    tf2.word_wrap = True

    p = tf2.paragraphs[0]
    p.text = "Exponential Proximity Scoring"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = RGBColor(52, 211, 153)

    p2 = tf2.add_paragraph()
    p2.text = "\nFormula used in ShareShelf:\nScore = 100 × exp(-Distance / 14.0 km)\n"
    p2.font.size = Pt(14)
    p2.font.bold = True
    p2.font.color.rgb = RGBColor(255, 255, 255)

    examples = [
        "• Local Walk (< 1 km): 94.4% Proximity Score",
        "• Nearby Neighborhood (~4 km): 75.1% Proximity Score",
        "• Across City (~10 km): 49.0% Proximity Score",
        "• Far Distance (> 50 km): Decays toward 5.0%",
        "Result: High-mileage travel is avoided, keeping redistributions local and sustainable!"
    ]
    for e in examples:
        p = tf2.add_paragraph()
        p.text = e
        p.font.size = Pt(13)
        p.font.color.rgb = RGBColor(203, 213, 225)

    # =========================================================================
    # SLIDE 10: SMART MATCHING ENGINE FORMULA
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10, C_LIGHT_BG)
    add_header(s10, "Algorithm Integration", "The Multi-Criteria Smart Redistribution Formula")

    f_box = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.9), Inches(11.7), Inches(1.2))
    f_box.fill.solid()
    f_box.fill.fore_color.rgb = C_PRIMARY
    f_box.line.fill.background()

    tb = s10.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(11.3), Inches(1.0))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "Composite Match Score (0.0% to 100.0%):"
    p.font.size = Pt(12)
    p.font.color.rgb = RGBColor(209, 250, 229)

    p2 = tf.add_paragraph()
    p2.text = "FinalScore = (0.35 × Category) + (0.25 × Location) + (0.20 × Urgency) + (0.20 × Quantity)"
    p2.font.size = Pt(18)
    p2.font.bold = True
    p2.font.color.rgb = RGBColor(255, 255, 255)

    # 4 Components Cards
    comp_cards = [
        ("Category Match (35%)", "Exact category (Books to Books) = 100%\nCompatible/General = 60%\nMismatch = 10%", C_PRIMARY),
        ("Location Score (25%)", "Derived from Haversine exponential curve.\nCloser donor = higher score to reduce transit.", C_ACCENT_BLUE),
        ("Urgency Level (20%)", "Critical = 100%\nHigh = 85%\nMedium = 60%\nLow = 35%", C_ACCENT_AMBER),
        ("Quantity Match (20%)", "ResQty >= ReqQty = 100%\nPartial fulfillment = (ResQty / ReqQty) × 100%", C_ACCENT_PURPLE)
    ]

    for i, (ctitle, cdesc, ccolor) in enumerate(comp_cards):
        x = Inches(0.8 + i * 2.95)
        card = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(3.4), Inches(2.8), Inches(3.4))
        card.fill.solid()
        card.fill.fore_color.rgb = C_CARD_BG
        card.line.color.rgb = RGBColor(226, 232, 240)

        tb = s10.shapes.add_textbox(x + Inches(0.15), Inches(3.5), Inches(2.5), Inches(3.2))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = ctitle
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = ccolor

        p2 = tf.add_paragraph()
        p2.text = "\n" + cdesc
        p2.font.size = Pt(12)
        p2.font.color.rgb = C_TEXT

    # =========================================================================
    # SLIDE 11: IMPACT & SUSTAINABILITY DASHBOARD
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11, C_LIGHT_BG)
    add_header(s11, "Measurable Impact", "Sustainability Ledger & Environmental Analytics")

    metrics = [
        ("Total Items Shared", "60+ Resources", "Textbooks, meals, laptops, warm coats", C_PRIMARY),
        ("Landfill Waste Diverted", "168+ kg", "Mass redirected into circular sharing", C_ACCENT_BLUE),
        ("CO₂ Emissions Avoided", "276+ kg", "Carbon footprint saved vs buying new", C_ACCENT_PURPLE),
        ("Economic Value Saved", "$1,080+", "Direct money saved for students & shelters", C_ACCENT_AMBER)
    ]

    for i, (mtitle, mval, msub, mcolor) in enumerate(metrics):
        x = Inches(0.8 + i * 2.95)
        card = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.0), Inches(2.8), Inches(2.2))
        card.fill.solid()
        card.fill.fore_color.rgb = C_CARD_BG
        card.line.color.rgb = RGBColor(226, 232, 240)

        tb = s11.shapes.add_textbox(x + Inches(0.15), Inches(2.1), Inches(2.5), Inches(2.0))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = mtitle
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = C_MUTED

        p2 = tf.add_paragraph()
        p2.text = mval
        p2.font.size = Pt(26)
        p2.font.bold = True
        p2.font.color.rgb = mcolor

        p3 = tf.add_paragraph()
        p3.text = msub
        p3.font.size = Pt(11)
        p3.font.color.rgb = C_TEXT

    # Bottom audit box
    b_card = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(4.5), Inches(11.7), Inches(2.3))
    b_card.fill.solid()
    b_card.fill.fore_color.rgb = C_CARD_BG
    b_card.line.color.rgb = RGBColor(226, 232, 240)

    tb = s11.shapes.add_textbox(Inches(1.1), Inches(4.7), Inches(11.1), Inches(1.9))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "Real-Time Redistribution Audit Trail"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = C_DARK

    audit_points = [
        "• Immutable Logging: Every listing, request, acceptance, transit, and delivery is logged with timestamps.",
        "• Transparent Metrics: Provides administrators, universities, and CSR partners with verifiable environmental data.",
        "• Interactive Visualizations: Live Chart.js doughnut charts by category and monthly waste diversion trends."
    ]
    for ap in audit_points:
        p = tf.add_paragraph()
        p.text = ap
        p.font.size = Pt(13)
        p.font.color.rgb = C_TEXT

    # =========================================================================
    # SLIDE 12: USER ROLES & DEMO SCENARIOS
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_background(s12, C_LIGHT_BG)
    add_header(s12, "Interactive Demonstration", "Pre-Configured Evaluation Accounts")

    tb = s12.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(0.5))
    p = tb.text_frame.paragraphs[0]
    p.text = "ShareShelf features a 1-click 'Switch Role' bar for instant evaluation during presentations:"
    p.font.size = Pt(14)
    p.font.color.rgb = C_TEXT

    demo_accounts = [
        ("Alex Rivera (Student)", "Donor Role", "Donating 4th Edition Data Structures & Algorithms Textbook.\nDemonstrates academic circular sharing.", C_PRIMARY),
        ("Green Garden Bistro", "Donor Role", "Bakery donating surplus artisan sourdough loaves & fresh meal boxes.\nDemonstrates food expiration management.", C_ACCENT_AMBER),
        ("Hope Community Shelter", "Receiver Role", "Shelter requesting urgent breakfast meals and 10 winter coats.\nDemonstrates Critical Urgency in Max-Heap.", C_ACCENT_BLUE),
        ("System Administrator", "Admin Role", "Full platform console oversight.\nMonitors all users, listings, and distribution logs.", C_ACCENT_PURPLE)
    ]

    for i, (atitle, arole, adesc, acol) in enumerate(demo_accounts):
        x = Inches(0.8 + i * 2.95)
        card = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.5), Inches(2.8), Inches(4.3))
        card.fill.solid()
        card.fill.fore_color.rgb = C_CARD_BG
        card.line.color.rgb = RGBColor(226, 232, 240)

        tb = s12.shapes.add_textbox(x + Inches(0.15), Inches(2.7), Inches(2.5), Inches(4.0))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = atitle
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = C_DARK

        p2 = tf.add_paragraph()
        p2.text = arole
        p2.font.size = Pt(12)
        p2.font.bold = True
        p2.font.color.rgb = acol

        p3 = tf.add_paragraph()
        p3.text = "\n" + adesc
        p3.font.size = Pt(12)
        p3.font.color.rgb = C_MUTED

    # =========================================================================
    # SLIDE 13: FUTURE SCOPE & ENHANCEMENTS
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    set_slide_background(s13, C_LIGHT_BG)
    add_header(s13, "Looking Ahead", "Future Scope & Platform Enhancements")

    future_pillars = [
        ("🚚 Delivery Logistics Integration", "Partnering with local courier APIs (e.g. Uber Direct, Dunzo) to automate pickup and delivery directly from donor doorstep to receiver shelter.", C_PRIMARY),
        ("📱 Native Mobile App", "Developing Flutter / React Native mobile apps with push notifications when an urgent item matches nearby.", C_ACCENT_BLUE),
        ("📶 IoT Smart Donation Bins", "Deploying IoT weight-sensor donation dropboxes across university campuses and restaurants that automatically list items on ShareShelf when placed inside.", C_ACCENT_PURPLE),
        ("🏆 Gamification & Karma Points", "Awarding verifiable community volunteer credits, university community-service hours, and corporate CSR badges for verified donations.", C_ACCENT_AMBER)
    ]

    for i, (ftitle, fdesc, fcol) in enumerate(future_pillars):
        x = Inches(0.8 + (i % 2) * 5.95)
        y = Inches(2.1 + (i // 2) * 2.5)

        card = s13.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.7), Inches(2.2))
        card.fill.solid()
        card.fill.fore_color.rgb = C_CARD_BG
        card.line.color.rgb = RGBColor(226, 232, 240)

        tb = s13.shapes.add_textbox(x + Inches(0.2), y + Inches(0.2), Inches(5.3), Inches(1.8))
        tf = tb.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = ftitle
        p.font.size = Pt(17)
        p.font.bold = True
        p.font.color.rgb = fcol

        p2 = tf.add_paragraph()
        p2.text = "\n" + fdesc
        p2.font.size = Pt(13)
        p2.font.color.rgb = C_TEXT

    # =========================================================================
    # SLIDE 14: CONCLUSION & Q&A
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    set_slide_background(s14, C_DARK)

    tb = s14.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.3), Inches(1.0))
    p = tb.text_frame.paragraphs[0]
    p.text = "ShareShelf"
    p.font.size = Pt(48)
    p.font.bold = True
    p.font.color.rgb = RGBColor(52, 211, 153)

    p2 = tb.text_frame.add_paragraph()
    p2.text = "Smart Redistribution of Unused Resources"
    p2.font.size = Pt(24)
    p2.font.color.rgb = RGBColor(255, 255, 255)

    tb2 = s14.shapes.add_textbox(Inches(1.0), Inches(3.6), Inches(11.3), Inches(1.8))
    tf2 = tb2.text_frame
    p = tf2.paragraphs[0]
    p.text = "Key Takeaway for Today:"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = RGBColor(203, 213, 225)

    p2 = tf2.add_paragraph()
    p2.text = "\"By combining Python, Flask, and core Data Structures (Max-Heap, Trie, Haversine), we transformed idle items into life-changing resources, diverted landfill waste, and proved that computer science can solve everyday social challenges.\""
    p2.font.size = Pt(16)
    p2.font.italic = True
    p2.font.color.rgb = RGBColor(148, 163, 184)

    tb3 = s14.shapes.add_textbox(Inches(1.0), Inches(5.8), Inches(11.3), Inches(0.8))
    p = tb3.text_frame.paragraphs[0]
    p.text = "Thank You!  •  Questions & Feedback Welcome"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)

    output_path = "ShareShelf_Class_Presentation.pptx"
    prs.save(output_path)
    print(f"Presentation saved successfully as '{output_path}'!")

if __name__ == '__main__':
    create_deck()
