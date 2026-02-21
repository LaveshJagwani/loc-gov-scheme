import scrapers
import os
import json

def generate_neon_minimal_dashboard():
    print("Fetching schemes for Neon Minimalist Dashboard...")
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
    <title>Gov Schemes Finder | Neon Minimal</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --neon: #aaff00;
            --bg: #000000;
            --card-bg: #0a0a0a;
            --text-main: #ffffff;
            --text-muted: #888888;
            --border: #1a1a1a;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Inter', sans-serif;
        }

        body {
            background-color: var(--bg);
            color: var(--text-main);
            line-height: 1.5;
            padding: 3rem 1rem;
        }

        .container {
            max-width: 1000px;
            margin: 0 auto;
        }

        header {
            margin-bottom: 4rem;
        }

        h1 {
            font-size: 2.5rem;
            font-weight: 800;
            color: var(--neon);
            margin-bottom: 1rem;
            text-transform: uppercase;
            letter-spacing: -0.02em;
        }

        .subtitle {
            color: var(--text-muted);
            font-size: 1rem;
            max-width: 600px;
        }

        /* Essential Filters */
        .search-area {
            margin-bottom: 3rem;
        }

        .search-box {
            margin-bottom: 1.5rem;
        }

        input[type="text"] {
            width: 100%;
            background: #000;
            border: 1px solid var(--border);
            color: #fff;
            padding: 1.25rem;
            font-size: 1.1rem;
            outline: none;
            transition: border-color 0.2s;
        }

        input[type="text"]:focus {
            border-color: var(--neon);
        }

        .filter-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
        }

        .filter-item {
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }

        label {
            font-size: 0.7rem;
            font-weight: 600;
            color: var(--neon);
            text-transform: uppercase;
            letter-spacing: 0.1em;
        }

        select {
            background: #000;
            border: 1px solid var(--border);
            color: #fff;
            padding: 0.75rem;
            font-size: 0.9rem;
            outline: none;
            cursor: pointer;
        }

        select:focus {
            border-color: var(--neon);
        }

        /* Results */
        .stats {
            margin-bottom: 1rem;
            color: var(--text-muted);
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(450px, 1fr));
            gap: 1.5rem;
        }

        @media (max-width: 600px) {
            .grid { grid-template-columns: 1fr; }
        }

        .card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            padding: 2rem;
            cursor: pointer;
            transition: border-color 0.2s;
            display: flex;
            flex-direction: column;
        }

        .card:hover {
            border-color: var(--neon);
        }

        .card h3 {
            font-size: 1.25rem;
            font-weight: 700;
            margin-bottom: 1rem;
            color: var(--text-main);
        }

        .card-tags {
            display: flex;
            gap: 0.75rem;
            margin-bottom: 1.5rem;
        }

        .tag {
            font-size: 0.65rem;
            font-weight: 700;
            color: var(--neon);
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        .card p {
            color: var(--text-muted);
            font-size: 0.9rem;
            margin-bottom: 1.5rem;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
            flex-grow: 1;
        }

        /* Details Modal */
        #details-overlay {
            position: fixed;
            top: 0; left: 0; width: 100%; height: 100%;
            background: rgba(0,0,0,0.9);
            display: none;
            justify-content: center;
            align-items: flex-start;
            z-index: 1000;
            padding: 2rem 1rem;
            overflow-y: auto;
        }

        .modal {
            background: #000;
            border: 1px solid var(--neon);
            width: 100%;
            max-width: 800px;
            padding: 3rem;
            margin-bottom: 3rem;
        }

        .close-btn {
            float: right;
            cursor: pointer;
            color: var(--neon);
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            font-weight: 700;
        }

        .modal h2 {
            font-size: 2rem;
            color: var(--neon);
            margin-bottom: 2rem;
            text-transform: uppercase;
        }

        .section {
            margin-bottom: 2.5rem;
        }

        .s-title {
            font-size: 0.7rem;
            font-weight: 700;
            color: var(--neon);
            text-transform: uppercase;
            margin-bottom: 1rem;
            border-left: 2px solid var(--neon);
            padding-left: 1rem;
        }

        .s-content {
            font-size: 1.1rem;
            color: #ddd;
            line-height: 1.7;
        }

        .action-btn {
            display: block;
            text-align: center;
            background: var(--neon);
            color: #000;
            padding: 1.25rem;
            text-decoration: none;
            font-weight: 800;
            font-size: 1rem;
            text-transform: uppercase;
            margin-top: 1rem;
        }

        #no-results {
            text-align: center;
            padding: 5rem 0;
            color: var(--text-muted);
            grid-column: 1 / -1;
            display: none;
        }
    </style>
</head>
<body>

    <div class="container">
        <header>
            <h1>Government Schemes</h1>
            <p class="subtitle">Quickly find the schemes you are eligible for. Minimalist workspace.</p>
        </header>

        <section class="search-area">
            <div class="search-box">
                <input type="text" id="q" placeholder="Type name or keywords (e.g. money, food)..." autocomplete="off">
            </div>
            
            <div class="filter-grid">
                <div class="filter-item">
                    <label>Region</label>
                    <select id="state">
                        <option value="">Any</option>
                        <option value="All">National</option>
                        <option value="Maharashtra">Maharashtra</option>
                    </select>
                </div>
                <div class="filter-item">
                    <label>Type</label>
                    <select id="cat">
                        <option value="">Any</option>
                        <option value="welfare">Welfare</option>
                        <option value="agriculture">Kisan / Farm</option>
                        <option value="education">School / Students</option>
                        <option value="health">Doctor / Health</option>
                        <option value="employment">Work / Jobs</option>
                        <option value="housing">Home / Housing</option>
                        <option value="food">Ration / Food</option>
                    </select>
                </div>
                <div class="filter-item">
                    <label>Requirement</label>
                    <select id="income">
                        <option value="">Any</option>
                        <option value="bpl">BPL Card</option>
                        <option value="low">Low Income</option>
                    </select>
                </div>
            </div>
        </section>

        <div class="stats" id="stats">All records active</div>

        <div class="grid" id="grid">
            <!-- Dynamically loaded -->
            <div id="no-results">SYSTEM: Zero records matched query.</div>
        </div>
    </div>

    <div id="details-overlay" onclick="if(event.target === this) closeDetails()">
        <div class="modal">
            <span class="close-btn" onclick="closeDetails()">[ Close ]</span>
            <div id="modal-content"></div>
        </div>
    </div>

    <script id="database" type="application/json">
        {schemes_json}
    </script>

    <script>
        const db = JSON.parse(document.getElementById('database').textContent);
        const grid = document.getElementById('grid');
        const stats = document.getElementById('stats');
        const empty = document.getElementById('no-results');

        const inputs = {
            q: document.getElementById('q'),
            state: document.getElementById('state'),
            cat: document.getElementById('cat'),
            income: document.getElementById('income')
        };

        function draw(items) {
            grid.innerHTML = '';
            stats.innerText = `${items.length} records found`;
            
            if (items.length === 0) {
                grid.appendChild(empty);
                empty.style.display = 'block';
                return;
            }
            empty.style.display = 'none';

            items.forEach((s, idx) => {
                const card = document.createElement('div');
                card.className = 'card';
                card.onclick = () => openDetails(s);
                
                card.innerHTML = `
                    <div class="card-tags">
                        <span class="tag">${s.state === 'All' ? 'National' : s.state}</span>
                        <span class="tag">${s.category}</span>
                    </div>
                    <h3>${s.name}</h3>
                    <p>${s.description || ''}</p>
                `;
                grid.appendChild(card);
            });
        }

        function filter() {
            const q = inputs.q.value.toLowerCase().trim();
            const sVal = inputs.state.value;
            const cVal = inputs.cat.value;
            const iVal = inputs.income.value;

            const filtered = db.filter(s => {
                const search = `${s.name} ${s.description} ${s.eligibility} ${s.benefits}`.toLowerCase();
                
                if (q && !search.includes(q)) return false;
                if (sVal && s.state !== sVal) return false;
                if (cVal && s.category !== cVal) return false;
                
                if (iVal === 'bpl') {
                    if (!search.includes('bpl') && !search.includes('poor')) return false;
                } else if (iVal === 'low') {
                    if (!search.includes('marginal') && !search.includes('low income')) return false;
                }

                return true;
            });
            draw(filtered);
        }

        function openDetails(s) {
            document.getElementById('modal-content').innerHTML = `
                <h2>${s.name}</h2>
                <div class="section">
                    <div class="s-title">Qualifications</div>
                    <div class="s-content">${s.eligibility || 'Standard clearances.'}</div>
                </div>
                <div class="section">
                    <div class="s-title">Provided Benefits</div>
                    <div class="s-content">${s.benefits || 'Government support.'}</div>
                </div>
                <div class="section">
                    <div class="s-title">Origin</div>
                    <div class="s-content">${s.state === 'All' ? 'Central Government' : s.state + ' Government'}</div>
                </div>
                <a href="${s.source}" target="_blank" class="action-btn">Open Official Portal</a>
            `;
            document.getElementById('details-overlay').style.display = 'flex';
            document.body.style.overflow = 'hidden';
        }

        function closeDetails() {
            document.getElementById('details-overlay').style.display = 'none';
            document.body.style.overflow = 'auto';
        }

        Object.values(inputs).forEach(i => {
            i.oninput = filter;
            i.onchange = filter;
        });

        window.onload = () => {
             Object.values(inputs).forEach(i => i.value = "");
             draw(db);
        };
    </script>
</body>
</html>
"""

    final_html = html_template.replace("{schemes_json}", json.dumps(schemes_data)).replace("{count}", str(len(all_schemes)))
    
    with open("schemes_neon_minimal.html", "w", encoding="utf-8") as f:
        f.write(final_html)
    
    print(f"Success! Created Neon Minimalist Dashboard with {len(all_schemes)} schemes.")

if __name__ == "__main__":
    generate_neon_minimal_dashboard()
