"""
Seeds database with realistic, high-quality sample data matching all user prompt scenarios:
- Semester textbooks from students
- Surplus food from bakeries/restaurants
- Refurbished computers/monitors from tech offices
- Clean clothes/winter coats
- NGOs, community shelters, and student receivers
"""
from werkzeug.security import generate_password_hash
import database

def seed():
    database.init_db()
    conn = database.get_db()
    cursor = conn.cursor()

    # Clear existing data for clean reseed
    cursor.execute("DELETE FROM redistribution_logs")
    cursor.execute("DELETE FROM requests")
    cursor.execute("DELETE FROM resources")
    cursor.execute("DELETE FROM users")
    conn.commit()

    pwd_hash = generate_password_hash("password123")
    admin_pwd_hash = generate_password_hash("admin123")

    # 1. Insert Users
    users_data = [
        # Donors
        ("alex_student", "alex@university.edu", pwd_hash, "donor", "Alex Rivera", "City University Student", "+1 (555) 234-5678", "New York", "720 5th Avenue, NY", 40.7628, -73.9744, "Graduated computer science senior redistributing textbooks and prep materials."),
        ("bistro_chef", "manager@greengarden.com", pwd_hash, "donor", "Chef Marcus Vance", "Green Garden Bistro & Bakery", "+1 (555) 345-6789", "Brooklyn", "145 Atlantic Ave, Brooklyn", 40.6908, -73.9965, "Local farm-to-table bakery sharing daily surplus unexpired breads, pastries, and meal boxes."),
        ("nexus_tech", "it_dept@nexuslabs.io", pwd_hash, "donor", "Nexus Labs IT Team", "Nexus Labs Technologies", "+1 (555) 456-7890", "Manhattan", "350 Hudson St, NY", 40.7282, -74.0080, "Tech enterprise cycling out working Dell laptops, IPS monitors, and peripherals for schools/NGOs."),
        ("elena_wardrobe", "elena.r@gmail.com", pwd_hash, "donor", "Elena Rostova", "Community Volunteer", "+1 (555) 567-8901", "Queens", "31-10 Broadway, Queens", 40.7605, -73.9234, "Redistributing gently used warm coats, winter boots, and professional attire."),
        
        # Receivers
        ("hope_shelter", "director@hopeshelter.org", pwd_hash, "receiver", "Hope Community Shelter", "Hope Youth & Family Center", "+1 (555) 678-9012", "Brooklyn", "420 Flatbush Ave, Brooklyn", 40.6622, -73.9626, "Shelter providing housing, warmth, and nutritious daily meals to youth and transitional families."),
        ("david_freshman", "david.k@college.org", pwd_hash, "receiver", "David Kim", "Undergraduate Scholar", "+1 (555) 789-0123", "New York", "110 Morningside Dr, NY", 40.8055, -73.9590, "First-generation STEM undergraduate student looking for course books and electronics."),
        ("city_literacy", "support@cityliteracy.org", pwd_hash, "receiver", "City Literacy Foundation", "Children Reading Initiative", "+1 (555) 890-1234", "Queens", "89-02 Sutphin Blvd, Queens", 40.7042, -73.8080, "Non-profit organizing free educational libraries and reading clubs for underprivileged kids."),
        
        # Admin
        ("admin", "admin@shareshelf.org", admin_pwd_hash, "admin", "System Administrator", "ShareShelf Central Operations", "+1 (800) 555-0199", "New York", "100 Broadway, NY", 40.7077, -74.0118, "Platform administrator overseeing donations, verification, and logistics.")
    ]

    for u in users_data:
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, role, name, organization, phone, city, address, latitude, longitude, bio)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, u)

    conn.commit()

    # Retrieve user ids
    user_map = {}
    for row in cursor.execute("SELECT id, username FROM users").fetchall():
        user_map[row['username']] = row['id']

    # 2. Insert Donated Resources
    resources_data = [
        # Books
        (user_map['alex_student'], "Data Structures & Algorithms in Python (4th Ed.)", "Books", 
         "Standard college textbook by Goodrich, Tamassia & Goldwasser. In like-new condition, no markings, includes algorithm exercise solutions.", 
         3, "books", "Like New", "New York", "720 5th Avenue, NY", 40.7628, -73.9744, "Available", "Available for immediate pickup", "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?auto=format&fit=crop&w=600&q=80"),
        
        (user_map['alex_student'], "Calculus: Early Transcendentals & Physics Fundamentals", "Books", 
         "Two complete hardcover volumes for first/second year STEM majors. Complete with reference charts.", 
         2, "sets", "Good", "New York", "720 5th Avenue, NY", 40.7628, -73.9744, "Available", "Ready for semester start", "https://images.unsplash.com/photo-1532012164546-f432f2e3777a?auto=format&fit=crop&w=600&q=80"),

        # Food
        (user_map['bistro_chef'], "Artisan Sourdough Loaves & Breakfast Pastries (Surplus)", "Food", 
         "Freshly baked early this morning at Green Garden Bistro. Neatly packaged in food-grade bakery bags. Kept in temperature-controlled display.", 
         25, "servings", "Brand New", "Brooklyn", "145 Atlantic Ave, Brooklyn", 40.6908, -73.9965, "Available", "Best consumed within 36 hours", "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=600&q=80"),

        (user_map['bistro_chef'], "Pre-Packaged Healthy Gourmet Lunch Bento Boxes", "Food", 
         "Prepared with grilled vegetable quinoa and roasted chicken breast. Chilled and hygienically sealed.", 
         15, "boxes", "Brand New", "Brooklyn", "145 Atlantic Ave, Brooklyn", 40.6908, -73.9965, "Available", "Expires in 2 days (Keep refrigerated)", "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=600&q=80"),

        # Electronics
        (user_map['nexus_tech'], "Refurbished Dell Latitude 7490 Laptops (Core i7, 16GB)", "Electronics", 
         "Clean office decommissioned laptops. Fresh install of Linux/ChromeOS/Windows, high capacity batteries, original OEM AC adapters included. Perfect for students and digital skills training.", 
         5, "laptops", "Like New", "Manhattan", "350 Hudson St, NY", 40.7282, -74.0080, "Available", "Cleaned & fully diagnostic certified", "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?auto=format&fit=crop&w=600&q=80"),

        (user_map['nexus_tech'], "24-inch Dell Ultrasharp IPS Full HD Monitors", "Electronics", 
         "Includes HDMI and power cables. Excellent display condition, height adjustable stands.", 
         4, "monitors", "Good", "Manhattan", "350 Hudson St, NY", 40.7282, -74.0080, "Available", "Ready for deployment", "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?auto=format&fit=crop&w=600&q=80"),

        # Clothes
        (user_map['elena_wardrobe'], "Winter Down Puffer Jackets & Wool Overcoats (Assorted)", "Clothes", 
         "Sizes M to XL. Heavy-duty winter warmth jackets, freshly dry-cleaned and water repellent. No tears or stains.", 
         12, "jackets", "Like New", "Queens", "31-10 Broadway, Queens", 40.7605, -73.9234, "Available", "Urgent seasonal winter support", "https://images.unsplash.com/photo-1544923246-77307dd654cb?auto=format&fit=crop&w=600&q=80"),

        (user_map['elena_wardrobe'], "Thick Fleece Thermal Blankets (Twin/Queen)", "Clothes", 
         "10 super soft, warm fleece blankets suitable for community shelters or cold-weather relief.", 
         10, "blankets", "Brand New", "Queens", "31-10 Broadway, Queens", 40.7605, -73.9234, "Available", "Unopened in protective packaging", "https://images.unsplash.com/photo-1584100936595-c0654b55a2e2?auto=format&fit=crop&w=600&q=80"),

        # Furniture
        (user_map['nexus_tech'], "Ergonomic Mesh Office Task Chairs (Steelcase / Herman Miller)", "Furniture", 
         "Fully adjustable lumbar support, 3D armrests, clean casters. Ideal for community study spaces or classroom desks.", 
         6, "chairs", "Good", "Manhattan", "350 Hudson St, NY", 40.7282, -74.0080, "Available", "Pick up via truck recommended", "https://images.unsplash.com/photo-1580481077195-c266068e82ef?auto=format&fit=crop&w=600&q=80"),

        # Distributed resource for historical impact log
        (user_map['alex_student'], "Medical Physiology & First Aid Training Manuals", "Medical", 
         "Set of 5 medical emergency responder pocket references and CPR practice equipment.", 
         5, "kits", "Gently Used", "New York", "720 5th Avenue, NY", 40.7628, -73.9744, "Distributed", "Completed", "https://images.unsplash.com/photo-1516549655169-df83a0774514?auto=format&fit=crop&w=600&q=80")
    ]

    for r in resources_data:
        cursor.execute("""
            INSERT INTO resources (donor_id, title, category, description, quantity, unit, condition, city, address, latitude, longitude, status, urgency_or_expiry, image_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, r)

    conn.commit()

    # Map resources
    res_rows = cursor.execute("SELECT id, title FROM resources").fetchall()
    res_map = {row['title']: row['id'] for row in res_rows}

    # 3. Insert Receiver Requests
    requests_data = [
        # Critical food request
        (user_map['hope_shelter'], res_map.get("Artisan Sourdough Loaves & Breakfast Pastries (Surplus)"), "Food", 
         "Urgent: Breakfast Food Supplies Needed for 40 Residents", 
         "Our shelter houses 40 youths and families. Fresh breakfast breads or prepared meals needed for morning service.", 
         20, "Critical", "Brooklyn", "420 Flatbush Ave, Brooklyn", 40.6622, -73.9626, "Pending", None, None, "We have a volunteer ready with a van to pick up anytime this afternoon!"),

        # High urgency laptop request
        (user_map['hope_shelter'], res_map.get("Refurbished Dell Latitude 7490 Laptops (Core i7, 16GB)"), "Electronics", 
         "Laptops for High School After-School Learning Lab", 
         "Establishing an evening study hub for youth completing homework, GED prep, and job applications.", 
         4, "High", "Brooklyn", "420 Flatbush Ave, Brooklyn", 40.6622, -73.9626, "Pending", None, None, "Will be maintained in our locked computer lab for 30+ students."),

        # Student book request
        (user_map['david_freshman'], res_map.get("Data Structures & Algorithms in Python (4th Ed.)"), "Books", 
         "Seeking Computer Science Algorithms & Programming Textbook", 
         "Enrolled in CS102 DSA this term and unable to afford new textbook retail prices. Will return or pass on next semester!", 
         1, "High", "New York", "110 Morningside Dr, NY", 40.8055, -73.9590, "Pending", None, None, "Can meet anywhere around Manhattan or Subway line 1."),

        # Children reading initiative request
        (user_map['city_literacy'], None, "Books", 
         "Children & Young Adult Storybooks for Neighborhood Free Little Library", 
         "Setting up 3 public sidewalk mini-libraries in low-income community parks. Seeking general children and young adult books.", 
         15, "Medium", "Queens", "89-02 Sutphin Blvd, Queens", 40.7042, -73.8080, "Pending", None, None, "Any condition acceptable as long as readable!"),

        # Winter clothes request
        (user_map['hope_shelter'], res_map.get("Winter Down Puffer Jackets & Wool Overcoats (Assorted)"), "Clothes", 
         "Winter Warmth Clothing Drive for Shelter Guests", 
         "With freezing temperatures forecast this week, coats and blankets are urgently needed for arriving unhoused neighbors.", 
         10, "Critical", "Brooklyn", "420 Flatbush Ave, Brooklyn", 40.6622, -73.9626, "Pending", None, None, "Immediate distribution upon delivery.")
    ]

    for req in requests_data:
        cursor.execute("""
            INSERT INTO requests (receiver_id, resource_id, needed_category, title, description, quantity_requested, urgency_level, city, address, latitude, longitude, status, matched_resource_id, donor_note, receiver_note)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, req)

    conn.commit()

    # 4. Insert Sample Redistribution Activity Logs
    logs_data = [
        (res_map.get("Medical Physiology & First Aid Training Manuals"), 1, user_map['alex_student'], user_map['city_literacy'], 5, "Completed", "Successfully transferred 5 first aid manuals to youth training center."),
        (res_map.get("Artisan Sourdough Loaves & Breakfast Pastries (Surplus)"), 1, user_map['bistro_chef'], user_map['hope_shelter'], 20, "Matched", "Smart Matching Engine paired high-urgency breakfast request with nearby bakery (3.8 km away)."),
        (res_map.get("Winter Down Puffer Jackets & Wool Overcoats (Assorted)"), 5, user_map['elena_wardrobe'], user_map['hope_shelter'], 10, "Requested", "Receiver requested 10 coats under Critical winter emergency protocol.")
    ]

    for log in logs_data:
        cursor.execute("""
            INSERT INTO redistribution_logs (resource_id, request_id, donor_id, receiver_id, quantity, action, details)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, log)

    conn.commit()
    conn.close()
    print("Database successfully seeded with realistic ShareShelf test data!")

if __name__ == '__main__':
    seed()
