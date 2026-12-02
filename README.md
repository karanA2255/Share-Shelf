# ShareShelf — Smart Redistribution of Unused Resources

A web-based platform built with **Python & Flask** that connects people who have unused but usable resources (books, clothes, surplus food, electronics, and furniture) with individuals, students, shelters, and NGOs who need them.

Designed with **Data Structures & Algorithms (DSA)** to solve real-world logistical, prioritization, and discovery challenges.

---

## 🌟 The Basic Problem & Solution

Imagine these everyday situations:
- **A student** has extra textbooks after completing a semester.
- **A restaurant or bakery** has safe, surplus fresh food at the end of the day.
- **An enterprise or school** has unused laptops, monitors, or office chairs.
- **A person** has warm winter clothes and coats in good condition.
- **Shelters, low-income students, or NGOs** urgently need these exact resources.

**ShareShelf** solves this problem by creating an intelligent, circular redistribution platform that eliminates waste and ensures useful items reach the people who need them.

---

## 🚀 Key Features

| Feature | Description | Technical Implementation |
|---|---|---|
| **User Registration** | Separate Donor and Receiver roles (plus Admin) | Role-based sessions & hashed credentials |
| **Resource Listing** | Add unused items (name, category, qty, condition, location) | SQLite relational model with photos & status |
| **Search System** | Instant prefix search by item title, category, or tag | **Trie (Prefix Tree)** with $O(L)$ lookups |
| **Smart Matching** | Automatically pairs active supplies with community needs | Multi-Factor scoring algorithm |
| **Location Matching**| Prefers nearby resources to minimize transport friction | **Haversine Great-Circle Formula** & exponential proximity decay |
| **Priority System** | Prioritizes urgent and older requests | **Binary Max-Heap Priority Queue** with **Anti-Starvation Aging** |
| **Request Management**| Accept, decline, or mark items in transit | State-machine workflow with audit log |
| **Resource Tracking**| Track available, reserved, and distributed items | Interactive handover progress steppers |
| **Admin Dashboard** | Manage users, view resources, and oversee platform logs | Central administrative console |
| **Impact Dashboard** | Real-time carbon savings, waste diverted, and charts | Dynamic metrics & **Chart.js** visualizations |

---

## 🧠 Data Structures & Algorithms (DSA) Implementations

### 1. Max-Heap Priority Queue with Anti-Starvation Aging (`dsa/priority_queue.py`)
- **Structure:** Array-based complete binary tree where the root node always holds the highest priority request.
- **Time Complexity:** $O(\log N)$ for insertion/extraction, $O(1)$ for peek.
- **Anti-Starvation Aging Mechanism:**
  $$\text{Priority Score} = \text{Urgency Base Weight} + (\text{Days Waiting} \times 5.0)$$
  - *Weights:* Critical = 100, High = 75, Medium = 45, Low = 20.
  - Prevents older low-priority requests from starving by increasing their score over time until they reach the top of the heap.

### 2. Prefix Trie Search Index (`dsa/trie.py`)
- **Structure:** Tree structure where each node represents a character. Multi-token inverted indices point to resource IDs.
- **Time Complexity:** $O(L)$ where $L$ is the length of the search query, completely eliminating expensive full-table SQL scans during keystroke autocompletion.

### 3. Haversine Great-Circle Geospatial Model (`dsa/location_utils.py`)
- **Formula:**
  $$d = 2R \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta\phi}{2}\right) + \cos\phi_1\cos\phi_2\sin^2\left(\frac{\Delta\lambda}{2}\right)}\right)$$
  *(where $R = 6371.0\text{ km}$)*
- **Proximity Curve:** Proximity score $= 100 \times \exp\left(-\frac{d}{14.0}\right)$, ensuring nearby community handovers are strongly favored.

### 4. Multi-Criteria Smart Matching Engine (`dsa/matching_engine.py`)
- Computes a composite compatibility score from 0% to 100%:
  $$\text{Score} = (0.35 \times S_{\text{cat}}) + (0.25 \times S_{\text{loc}}) + (0.20 \times S_{\text{urg}}) + (0.20 \times S_{\text{qty}})$$
- Provides complete explainability for each pairing with qualitative tiers (*Excellent Match*, *Strong Match*, *Moderate Match*).

---

## 👥 Pre-Seeded Demo Accounts (1-Click Switcher)

You can easily switch between accounts using the **"Switch Role"** button in the top navigation bar or manual credentials:

| Role | Username | Password | Persona & Purpose |
|---|---|---|---|
| **Donor (Student)** | `alex_student` | `password123` | Alex Rivera — Donating CS textbooks & study manuals |
| **Donor (Food)** | `bistro_chef` | `password123` | Chef Marcus — Donating fresh surplus bakery loaves & meal boxes |
| **Donor (Tech)** | `nexus_tech` | `password123` | Nexus Labs — Donating refurbished Dell laptops & monitors |
| **Donor (Clothes)**| `elena_wardrobe`| `password123` | Elena Rostova — Donating warm winter coats & fleece blankets |
| **Receiver (NGO)** | `hope_shelter` | `password123` | Hope Shelter — Requesting urgent food and winter clothes |
| **Receiver (Student)**| `david_freshman`| `password123` | David Kim — Requesting CS textbooks and study aids |
| **Admin** | `admin` | `admin123` | System Administrator — Full platform oversight |

---

## 🛠️ How to Run the Project

### Prerequisites
- Python 3.10+ installed
- Pip package manager

### Option A: Quickstart on Windows
Double-click `run.bat` or execute in PowerShell:
```powershell
.\run.bat
```

### Option B: Manual Startup
1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Seed sample data (optional, auto-runs if DB is missing):**
   ```bash
   python seed_data.py
   ```

3. **Run the Flask application:**
   ```bash
   python app.py
   ```

4. **Open in browser:**
   ```
   http://127.0.0.1:5000
   ```

5. **Run test suite:**
   ```bash
   python test_app.py
   ```

---

## 📁 Project Directory Structure

```
IAA/
├── app.py                      # Flask routes, sessions, context processors & REST APIs
├── database.py                 # SQLite schema, query helpers & impact metrics
├── seed_data.py                # Pre-populates realistic sample donors, items & requests
├── test_app.py                 # Automated unit and integration test suite
├── requirements.txt            # Python dependencies
├── run.bat                     # Windows launch script
├── dsa/                        # Core Data Structures & Algorithms
│   ├── __init__.py
│   ├── priority_queue.py      # Max-Heap with Anti-Starvation Aging
│   ├── trie.py                # Prefix Trie for O(L) search autocomplete
│   ├── location_utils.py      # Haversine distance & proximity scoring
│   └── matching_engine.py     # Multi-criteria smart redistribution matcher
├── static/
│   ├── css/
│   │   └── style.css           # Styling, glassmorphism, badges & animations
│   └── js/
│       └── main.js             # Autocomplete, DSA sandbox runner & modals
└── templates/
    ├── base.html               # Navigation bar, demo switcher, alerts & footer
    ├── index.html              # Landing page (Scenarios, 3 participants, 7-step process)
    ├── explore.html            # Searchable resource catalog with Trie autocomplete
    ├── resource_detail.html    # Resource details, donor info & request form
    ├── login.html              # Sign in with quick-switch evaluation cards
    ├── register.html           # Donor / Receiver registration
    ├── donor_dashboard.html    # Donor portal & request review
    ├── receiver_dashboard.html # Receiver portal with handover stepper
    ├── add_resource.html       # Item donation & edit form
    ├── request_new.html        # Receiver need posting form
    ├── smart_matches.html      # Redistribution board & Heap priority list
    ├── impact.html             # Environmental sustainability dashboard (Chart.js)
    ├── dsa_showcase.html       # Interactive DSA visualizer & sandbox calculator
    └── admin_dashboard.html    # Platform administrator console
```
