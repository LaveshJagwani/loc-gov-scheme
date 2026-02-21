import scrapers
import os
import json

def generate_final_dashboard():
    print("Fetching schemes for Final Neon Dashboard...")
    all_schemes = scrapers.get_all_schemes()
    all_schemes = sorted(all_schemes, key=lambda x: x.scheme_name)
    
    # Prepare JSON data for JS filtering
    schemes_data = []
    for s in all_schemes:
        schemes_data.append({
            "name": (s.scheme_name or "Untitled").strip(),
            "category": (s.category or "general").strip(),
            "state": (s.applicable_state or "All").strip(),
            "description": (s.description or "No description provided.").strip(),
            "benefits": (s.benefits or "Details available on official site.").strip(),
            "eligibility": (s.eligibility_criteria or "Check official portal for eligibility.").strip(),
            "source": (s.official_source or "#").strip()
        })

    html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gov Schemes Hub | Work-Centric Search</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --neon: #aaff00;
            --bg: #000000;
            --card-bg: #0c0c0c;
            --text-main: #ffffff;
            --text-dim: #999999;
            --border: #222222;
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
            line-height: 1.4;
            padding: 1.5rem;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
        }

        header {
            border-bottom: 2px solid var(--neon);
            padding-bottom: 1rem;
            margin-bottom: 2rem;
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
        }

        header h1 {
            font-size: 2rem;
            font-weight: 800;
            color: var(--neon);
            text-transform: uppercase;
        }

        header .db-status {
            font-size: 0.8rem;
            color: var(--text-dim);
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        /* Filter Controls */
        .controls {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 1rem;
            background: #080808;
            padding: 1.5rem;
            border: 1px solid var(--border);
            margin-bottom: 2rem;
        }

        .search-full {
            grid-column: 1 / -1;
        }

        .input-group {
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }

        label {
            font-size: 0.7rem;
            font-weight: 700;
            color: var(--neon);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        input, select {
            background: #000;
            border: 1px solid var(--border);
            color: #fff;
            padding: 0.75rem;
            font-size: 0.95rem;
            outline: none;
            width: 100%;
        }

        input:focus, select:focus {
            border-color: var(--neon);
            box-shadow: 0 0 10px rgba(170, 255, 0, 0.1);
        }

        /* Grid */
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
            gap: 1rem;
        }

        .card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            padding: 1.5rem;
            display: flex;
            flex-direction: column;
            transition: all 0.2s;
            cursor: pointer;
            position: relative;
        }

        .card:hover {
            border-color: var(--neon);
            transform: translateY(-2px);
            background: #111;
        }

        .card h3 {
            font-size: 1.1rem;
            font-weight: 700;
            color: #fff;
            margin-bottom: 0.75rem;
            line-height: 1.2;
        }

        .tag-row {
            display: flex;
            gap: 0.5rem;
            margin-bottom: 1rem;
            flex-wrap: wrap;
        }

        .tag {
            font-size: 0.65rem;
            color: var(--neon);
            border: 1px solid var(--neon);
            padding: 1px 6px;
            text-transform: uppercase;
            font-weight: 700;
        }

        .card .desc {
            font-size: 0.85rem;
            color: var(--text-dim);
            margin-bottom: 1.5rem;
            overflow: hidden;
            display: -webkit-box;
            -webkit-line-clamp: 3;
            -webkit-box-orient: vertical;
            flex-grow: 1;
        }

        .card-footer {
            border-top: 1px solid #1a1a1a;
            padding-top: 0.75rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .card-footer span {
            font-size: 0.65rem;
            color: #444;
            font-weight: 600;
        }

        .view-link {
            font-size: 0.75rem;
            color: var(--neon);
            text-decoration: underline;
            font-weight: 700;
        }

        /* Modal */
        #modal-overlay {
            position: fixed;
            top: 0; left: 0; width: 100%; height: 100%;
            background: rgba(0,0,0,0.95);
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
            max-width: 900px;
            padding: 3rem;
            position: relative;
            box-shadow: 0 0 50px rgba(170, 255, 0, 0.15);
        }

        .close-x {
            position: absolute;
            top: 1rem; right: 1.5rem;
            color: var(--neon);
            cursor: pointer;
            font-size: 1.1rem;
            font-weight: bold;
        }

        .modal h2 {
            color: var(--neon);
            font-size: 1.8rem;
            margin-bottom: 2rem;
            text-transform: uppercase;
            border-bottom: 1px solid var(--neon);
            padding-bottom: 1rem;
        }

        .m-section {
            margin-bottom: 2rem;
        }

        .m-label {
            font-size: 0.75rem;
            color: var(--neon);
            text-transform: uppercase;
            font-weight: 800;
            margin-bottom: 0.5rem;
            display: block;
            letter-spacing: 1px;
        }

        .m-content {
            font-size: 1.05rem;
            color: #eee;
            line-height: 1.6;
        }

        .apply-btn {
            display: block;
            text-align: center;
            background: var(--neon);
            color: #000;
            padding: 1.25rem;
            text-decoration: none;
            font-weight: 800;
            font-size: 1.1rem;
            margin-top: 1rem;
        }

        #empty-results {
            grid-column: 1 / -1;
            padding: 5rem;
            text-align: center;
            color: var(--text-dim);
            border: 1px dashed var(--border);
            display: none;
        }

        @media (max-width: 768px) {
            .grid { grid-template-columns: 1fr; }
            .modal { padding: 1.5rem; }
            header { flex-direction: column; align-items: flex-start; gap: 0.5rem; }
        }
    </style>
</head>
<body>

    <div class="container">
        <header>
            <h1>Government Schemes Portal</h1>
            <div class="db-status">Active Records: <span id="total-count">{count}</span> | System: Healthy</div>
        </header>

        <section class="controls">
            <div class="input-group search-full">
                <label>Main Search</label>
                <input type="text" id="q" placeholder="Search by scheme name, benefits, or keywords (e.g. money, house, farmer)..." autocomplete="off">
            </div>
            
            <div class="input-group">
                <label>Region</label>
                <select id="state">
                    <option value="">All Regions</option>
                    <option value="All">National (India)</option>
                    <option value="Maharashtra">Maharashtra</option>
                </select>
            </div>
            
            <div class="input-group">
                <label>Category</label>
                <select id="cat">
                    <option value="">All Categories</option>
                    <option value="welfare">General Welfare</option>
                    <option value="agriculture">Agriculture</option>
                    <option value="education">Education</option>
                    <option value="health">Health</option>
                    <option value="employment">Employment</option>
                    <option value="housing">Housing</option>
                    <option value="food">Ration / Food</option>
                    <option value="pension">Pension</option>
                </select>
            </div>
            
            <div class="input-group">
                <label>Gender Focus</label>
                <select id="gender">
                    <option value="">Anyone</option>
                    <option value="female">Specially for Women</option>
                </select>
            </div>
            
            <div class="input-group">
                <label>Income Level</label>
                <select id="income">
                    <option value="">Any Income</option>
                    <option value="bpl">BPL / Low Income</option>
                </select>
            </div>
            
            <div class="input-group">
                <label>Specific For</label>
                <select id="age">
                    <option value="">Any Age</option>
                    <option value="senior">Senior Citizens</option>
                    <option value="student">Students / Youth</option>
                </select>
            </div>
        </section>

        <div class="grid" id="grid">
            <div id="empty-results">No records found matching your search.</div>
        </div>
    </div>

    <div id="modal-overlay" onclick="if(event.target === this) closeModal()">
        <div class="modal">
            <span class="close-x" onclick="closeModal()">[ CLOSE ]</span>
            <div id="modal-content"></div>
        </div>
    </div>

    <script id="main-db" type="application/json">
        {schemes_json}
    </script>

    <script>
        const db = JSON.parse(document.getElementById('main-db').textContent);
        const grid = document.getElementById('grid');
        const empty = document.getElementById('empty-results');
        const totalDisp = document.getElementById('total-count');

        const inputs = {
            q: document.getElementById('q'),
            state: document.getElementById('state'),
            cat: document.getElementById('cat'),
            gender: document.getElementById('gender'),
            income: document.getElementById('income'),
            age: document.getElementById('age')
        };

        function draw(list) {
            grid.innerHTML = '';
            totalDisp.innerText = list.length;
            
            if (list.length === 0) {
                grid.appendChild(empty);
                empty.style.display = 'block';
                return;
            }
            empty.style.display = 'none';

            list.forEach((s, idx) => {
                const card = document.createElement('div');
                card.className = 'card';
                card.onclick = () => showDetails(s);
                
                card.innerHTML = `
                    <div class="tag-row">
                        <span class="tag">${s.state === 'All' ? 'National' : s.state}</span>
                        <span class="tag">${s.category}</span>
                    </div>
                    <h3>${s.name}</h3>
                    <div class="desc">${s.description}</div>
                    <div class="card-footer">
                        <span>#${(1000 + idx)}</span>
                        <span class="view-link">View Full Details</span>
                    </div>
                `;
                grid.appendChild(card);
            });
        }

        function filter() {
            const q = inputs.q.value.toLowerCase().trim();
            const state = inputs.state.value;
            const cat = inputs.cat.value;
            const gender = inputs.gender.value;
            const income = inputs.income.value;
            const age = inputs.age.value;

            const results = db.filter(s => {
                const fullText = `${s.name} ${s.description} ${s.eligibility} ${s.benefits}`.toLowerCase();
                
                if (q && !fullText.includes(q)) return false;
                if (state && s.state !== state) return false;
                if (cat && s.category !== cat) return false;
                
                if (gender === 'female') {
                    if (!fullText.includes('women') && !fullText.includes('female')) return false;
                }
                
                if (income === 'bpl') {
                    if (!fullText.includes('bpl') && !fullText.includes('poor')) return false;
                }

                if (age === 'senior') {
                    if (!fullText.includes('senior') && !fullText.includes('old age')) return false;
                } else if (age === 'student') {
                    if (!fullText.includes('student') && !fullText.includes('scholarship')) return false;
                }

                return true;
            });
            draw(results);
        }

        function showDetails(s) {
            document.getElementById('modal-content').innerHTML = `
                <h2>${s.name}</h2>
                <div class="m-section">
                    <span class="m-label">Eligibility / Who can apply?</span>
                    <div class="m-content">${s.eligibility}</div>
                </div>
                <div class="m-section">
                    <span class="m-label">Benefits / What you get?</span>
                    <div class="m-content">${s.benefits}</div>
                </div>
                <div class="m-section">
                    <span class="m-label">About the Scheme</span>
                    <div class="m-content">${s.description}</div>
                </div>
                <div class="m-section">
                    <span class="m-label">Authority</span>
                    <div class="m-content">${s.state === 'All' ? 'Central Government of India' : s.state + ' State Government'}</div>
                </div>
                <a href="${s.source}" target="_blank" class="apply-btn">Visit Official Government Website</a>
            `;
            document.getElementById('modal-overlay').style.display = 'flex';
            document.body.style.overflow = 'hidden';
        }

        function closeModal() {
            document.getElementById('modal-overlay').style.display = 'none';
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
    
    with open("gov_schemes_neon_pro.html", "w", encoding="utf-8") as f:
        f.write(final_html)
    
    print(f"Success! Created Final Neon Dashboard with {len(all_schemes)} schemes.")

if __name__ == "__main__":
    generate_final_dashboard()
