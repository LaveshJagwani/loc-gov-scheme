import scrapers
import os
import json

def generate_minimal_dashboard():
    print("Fetching schemes for Minimal Dashboard...")
    all_schemes = scrapers.get_all_schemes()
    all_schemes = sorted(all_schemes, key=lambda x: x.scheme_name)
    
    # Prepare JSON data for JS filtering
    schemes_data = []
    for s in all_schemes:
        schemes_data.append({
            "name": (s.scheme_name or "Untitled").strip(),
            "category": (s.category or "general").strip(),
            "state": (s.applicable_state or "All").strip(),
            "description": (s.description or "").strip(),
            "benefits": (s.benefits or "").strip(),
            "eligibility": (s.eligibility_criteria or "").strip(),
            "source": (s.official_source or "#").strip()
        })

    html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Government Schemes Finder</title>
    <!-- Google Fonts: Inter for high readability -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary: #1e40af; /* Professional Blue */
            --primary-hover: #1e3a8a;
            --bg: #f3f4f6; /* Soft Grey Background */
            --card-bg: #ffffff;
            --text-main: #111827;
            --text-secondary: #4b5563;
            --border: #d1d5db;
            --accent: #059669; /* Success Green */
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
        }

        body {
            background-color: var(--bg);
            color: var(--text-main);
            line-height: 1.5;
            padding: 2rem 1rem;
        }

        .container {
            max-width: 1100px;
            margin: 0 auto;
        }

        header {
            text-align: center;
            margin-bottom: 3rem;
        }

        h1 {
            font-size: 2.25rem;
            font-weight: 800;
            color: var(--primary);
            margin-bottom: 0.5rem;
        }

        p.subtitle {
            color: var(--text-secondary);
            font-size: 1.1rem;
        }

        /* Search and Filter Section */
        .search-section {
            background: white;
            padding: 1.5rem;
            border-radius: 0.75rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            margin-bottom: 2rem;
            border: 1px solid var(--border);
        }

        .search-box {
            margin-bottom: 1.5rem;
        }

        .search-box input {
            width: 100%;
            padding: 0.875rem 1.25rem;
            border: 2px solid var(--border);
            border-radius: 0.5rem;
            font-size: 1rem;
            outline: none;
            transition: border-color 0.2s;
        }

        .search-box input:focus {
            border-color: var(--primary);
        }

        .filters {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 1rem;
        }

        .filter-group {
            display: flex;
            flex-direction: column;
            gap: 0.4rem;
        }

        label {
            font-size: 0.8rem;
            font-weight: 600;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.025em;
        }

        select {
            padding: 0.75rem;
            border: 1px solid var(--border);
            border-radius: 0.5rem;
            background-color: white;
            font-size: 0.95rem;
            color: var(--text-main);
            outline: none;
            cursor: pointer;
        }

        select:focus {
            border-color: var(--primary);
        }

        /* Results Grid */
        .stats-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
            padding: 0 0.5rem;
        }

        .results-count {
            font-weight: 600;
            color: var(--text-secondary);
        }

        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
            gap: 1.5rem;
        }

        .card {
            background: var(--card-bg);
            border-radius: 0.75rem;
            padding: 1.5rem;
            border: 1px solid var(--border);
            display: flex;
            flex-direction: column;
            transition: transform 0.2s, box-shadow 0.2s;
            cursor: pointer;
        }

        .card:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1);
            border-color: var(--primary);
        }

        .badge-row {
            display: flex;
            gap: 0.5rem;
            margin-bottom: 1rem;
        }

        .badge {
            font-size: 0.75rem;
            font-weight: 600;
            padding: 0.125rem 0.625rem;
            border-radius: 9999px;
            text-transform: capitalize;
        }

        .badge-blue { background: #dbeafe; color: #1e40af; }
        .badge-green { background: #dcfce7; color: #15803d; }

        .card h3 {
            font-size: 1.125rem;
            font-weight: 700;
            margin-bottom: 0.75rem;
            line-height: 1.3;
            color: var(--text-main);
        }

        .card p.description {
            font-size: 0.95rem;
            color: var(--text-secondary);
            margin-bottom: 1.5rem;
            display: -webkit-box;
            -webkit-line-clamp: 3;
            -webkit-box-orient: vertical;
            overflow: hidden;
            flex-grow: 1;
        }

        .view-btn {
            display: inline-block;
            text-align: center;
            background: var(--primary);
            color: white;
            padding: 0.75rem;
            border-radius: 0.5rem;
            font-weight: 600;
            text-decoration: none;
            transition: background 0.2s;
        }

        .view-btn:hover {
            background: var(--primary-hover);
        }

        /* Modal Styles */
        #modal-overlay {
            position: fixed;
            top: 0; left: 0; width: 100%; height: 100%;
            background: rgba(0,0,0,0.5);
            display: none;
            justify-content: center;
            align-items: flex-start;
            z-index: 1000;
            padding: 2rem 1rem;
            overflow-y: auto;
        }

        .modal {
            background: white;
            width: 100%;
            max-width: 800px;
            border-radius: 1rem;
            padding: 2.5rem;
            position: relative;
            margin-bottom: 2rem;
            box-shadow: 0 25px 50px -12px rgba(0,0,0,0.25);
        }

        .close-btn {
            position: absolute;
            top: 1rem; right: 1rem;
            font-size: 1.5rem;
            cursor: pointer;
            color: var(--text-secondary);
            padding: 0.5rem;
        }

        .modal h2 {
            font-size: 1.75rem;
            color: var(--primary);
            margin-bottom: 1.5rem;
            border-bottom: 2px solid var(--bg);
            padding-bottom: 1rem;
        }

        .modal-section {
            margin-bottom: 2rem;
        }

        .modal-section-title {
            font-size: 0.9rem;
            font-weight: 700;
            color: var(--primary);
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.75rem;
        }

        .modal-text {
            color: var(--text-main);
            font-size: 1.05rem;
            line-height: 1.6;
        }

        .apply-btn {
            display: block;
            text-align: center;
            background: var(--primary);
            color: white;
            padding: 1.25rem;
            border-radius: 0.75rem;
            font-weight: 700;
            text-decoration: none;
            font-size: 1.1rem;
            margin-top: 1rem;
        }

        #empty-state {
            text-align: center;
            padding: 4rem 1rem;
            color: var(--text-secondary);
            display: none;
        }

        @media (max-width: 640px) {
            h1 { font-size: 1.75rem; }
            .grid { grid-template-columns: 1fr; }
            .modal { padding: 1.5rem; }
        }
    </style>
</head>
<body>

    <div class="container">
        <header>
            <h1>Government Schemes for Workers</h1>
            <p class="subtitle">Search and find government schemes you are eligible for.</p>
        </header>

        <section class="search-section">
            <div class="search-box">
                <input type="text" id="search-query" placeholder="Search by scheme name or keywords (e.g. food, health, kisan)...">
            </div>
            
            <div class="filters">
                <div class="filter-group">
                    <label>State / Region</label>
                    <select id="state-filter">
                        <option value="">All Regions</option>
                        <option value="All">National (India)</option>
                        <option value="Maharashtra">Maharashtra</option>
                    </select>
                </div>
                
                <div class="filter-group">
                    <label>Category</label>
                    <select id="cat-filter">
                        <option value="">All Categories</option>
                        <option value="welfare">General Welfare</option>
                        <option value="agriculture">Agriculture / Farming</option>
                        <option value="education">Education / Students</option>
                        <option value="health">Health / Medical</option>
                        <option value="employment">Jobs / Employment</option>
                        <option value="housing">Housing</option>
                        <option value="food">Ration / Food</option>
                        <option value="pension">Pension</option>
                        <option value="loans">Financial Help / Loans</option>
                    </select>
                </div>

                <div class="filter-group">
                    <label>For Whom</label>
                    <select id="gender-filter">
                        <option value="">Anyone</option>
                        <option value="female">Specially for Women</option>
                        <option value="student">Specially for Students</option>
                        <option value="senior">Specially for Seniors</option>
                    </select>
                </div>

                <div class="filter-group">
                    <label>Income Level</label>
                    <select id="income-filter">
                        <option value="">Any Income</option>
                        <option value="bpl">BPL / Poor Families</option>
                        <option value="low">Low Income Workers</option>
                    </select>
                </div>
            </div>
        </section>

        <div class="stats-bar">
            <div class="results-count" id="count-display">Showing all schemes</div>
        </div>

        <div id="empty-state">
            <h3>No schemes found matching your search.</h3>
            <p>Try clearing your filters or using different keywords.</p>
        </div>

        <div class="grid" id="schemes-grid">
            <!-- Cards will be injected by JavaScript -->
        </div>
    </div>

    <div id="modal-overlay" onclick="if(event.target === this) closeModal()">
        <div class="modal">
            <span class="close-btn" onclick="closeModal()">&times;</span>
            <div id="modal-body">
                <!-- Content will be injected -->
            </div>
        </div>
    </div>

    <script id="raw-data" type="application/json">
        {schemes_json}
    </script>

    <script>
        // Load data safely
        let schemes = [];
        try {
            schemes = JSON.parse(document.getElementById('raw-data').textContent);
        } catch (err) {
            console.error("Failed to load schemes database", err);
        }

        const grid = document.getElementById('schemes-grid');
        const countDisplay = document.getElementById('count-display');
        const emptyState = document.getElementById('empty-state');
        
        // Element references
        const qInput = document.getElementById('search-query');
        const sFilter = document.getElementById('state-filter');
        const cFilter = document.getElementById('cat-filter');
        const gFilter = document.getElementById('gender-filter');
        const iFilter = document.getElementById('income-filter');

        function render(data) {
            grid.innerHTML = '';
            countDisplay.innerText = `Showing ${data.length} schemes`;
            
            if (data.length === 0) {
                emptyState.style.display = 'block';
                return;
            }
            
            emptyState.style.display = 'none';

            data.forEach((s, index) => {
                const card = document.createElement('div');
                card.className = 'card';
                card.onclick = () => showModal(s);
                
                const regionLabel = s.state === 'All' ? 'National' : s.state;
                
                card.innerHTML = `
                    <div class="badge-row">
                        <span class="badge badge-blue">${regionLabel}</span>
                        <span class="badge badge-green">${s.category}</span>
                    </div>
                    <h3>${s.name}</h3>
                    <p class="description">${s.description || 'No description available.'}</p>
                    <button class="view-btn">Full Details</button>
                `;
                
                grid.appendChild(card);
            });
        }

        function filter() {
            const q = qInput.value.toLowerCase().trim();
            const state = sFilter.value;
            const cat = cFilter.value;
            const gender = gFilter.value;
            const income = iFilter.value;

            const filtered = schemes.filter(s => {
                const text = `${s.name} ${s.description} ${s.eligibility} ${s.benefits}`.toLowerCase();
                
                if (q && !text.includes(q)) return false;
                if (state && s.state !== state) return false;
                if (cat && s.category !== cat) return false;
                
                if (gender === 'female') {
                    if (!text.includes('women') && !text.includes('female') && !text.includes('girl')) return false;
                } else if (gender === 'student') {
                    if (!text.includes('student') && !text.includes('scholarship') && !text.includes('study')) return false;
                } else if (gender === 'senior') {
                    if (!text.includes('senior') && !text.includes('old age') && !text.includes('pension')) return false;
                }
                
                if (income === 'bpl') {
                    if (!text.includes('bpl') && !text.includes('poverty line') && !text.includes('poor')) return false;
                } else if (income === 'low') {
                    if (!text.includes('marginal') && !text.includes('low income') && !text.includes('small farmer')) return false;
                }

                return true;
            });

            render(filtered);
        }

        function showModal(s) {
            const modalBody = document.getElementById('modal-body');
            modalBody.innerHTML = `
                <h2>${s.name}</h2>
                
                <div class="modal-section">
                    <div class="modal-section-title">Eligibility (Who can apply?)</div>
                    <div class="modal-text">${s.eligibility || 'Check official source for eligibility.'}</div>
                </div>
                
                <div class="modal-section">
                    <div class="modal-section-title">Benefits (What you get)</div>
                    <div class="modal-text">${s.benefits || 'No benefit details specified.'}</div>
                </div>
                
                <div class="modal-section">
                    <div class="modal-section-title">About the Scheme</div>
                    <div class="modal-text">${s.description || 'No additional description.'}</div>
                </div>
                
                <div class="modal-section">
                    <div class="modal-section-title">Government Source</div>
                    <div class="modal-text">${s.state === 'All' ? 'Central Government of India' : s.state + ' State Government'}</div>
                </div>
                
                <a href="${s.source}" target="_blank" class="apply-btn">Visit Official Website to Apply</a>
            `;
            
            document.getElementById('modal-overlay').style.display = 'flex';
            document.body.style.overflow = 'hidden';
        }

        function closeModal() {
            document.getElementById('modal-overlay').style.display = 'none';
            document.body.style.overflow = 'auto';
        }

        // Add event listeners
        [qInput, sFilter, cFilter, gFilter, iFilter].forEach(el => {
            el.addEventListener('input', filter);
            el.addEventListener('change', filter);
        });

        // Initialize
        window.addEventListener('load', () => {
            // Clean browser state
            qInput.value = "";
            sFilter.value = "";
            cFilter.value = "";
            gFilter.value = "";
            iFilter.value = "";
            
            render(schemes);
        });
    </script>
</body>
</html>
"""

    final_html = html_template.replace("{schemes_json}", json.dumps(schemes_data)).replace("{count}", str(len(all_schemes)))
    
    with open("schemes_simple.html", "w", encoding="utf-8") as f:
        f.write(final_html)
    
    print(f"Success! Created Simple Dashboard with {len(all_schemes)} schemes.")

if __name__ == "__main__":
    generate_minimal_dashboard()
