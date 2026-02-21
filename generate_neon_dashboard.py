import scrapers
import os
import json

def generate_neon_dashboard():
    print("Fetching schemes for Neon Dashboard...")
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
    <title>GovSchemes | Neon Terminal</title>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --neon: #aaff00;
            --bg: #0a0a0a;
            --card-bg: #111111;
            --text: #ffffff;
            --muted: #666666;
            --border: #333333;
        }

        * { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            font-family: 'JetBrains Mono', monospace;
            background-color: var(--bg);
            color: var(--text);
            padding: 2rem;
            line-height: 1.4;
            overflow-x: hidden;
        }

        .container { max-width: 1400px; margin: 0 auto; }

        header {
            border: 1px solid var(--neon);
            padding: 1.5rem;
            margin-bottom: 2rem;
            box-shadow: 0 0 15px rgba(170, 255, 0, 0.1);
        }

        h1 { color: var(--neon); font-size: 2rem; text-transform: uppercase; letter-spacing: 5px; margin-bottom: 0.5rem; }

        .stats-line {
            font-size: 0.8rem;
            color: var(--muted);
            border-top: 1px solid var(--border);
            padding-top: 0.5rem;
            display: flex;
            justify-content: space-between;
        }

        .controls {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-bottom: 2rem;
            padding: 1.5rem;
            background: #050505;
            border: 1px solid var(--border);
        }

        .input-box { display: flex; flex-direction: column; gap: 0.4rem; }

        label { font-size: 0.7rem; color: var(--neon); text-transform: uppercase; font-weight: bold; }

        input, select {
            background: #000;
            border: 1px solid var(--border);
            color: #fff;
            padding: 0.8rem;
            font-family: inherit;
            font-size: 0.9rem;
            outline: none;
        }

        input:focus, select:focus { border-color: var(--neon); box-shadow: 0 0 5px rgba(170, 255, 0, 0.2); }

        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 1.5rem;
            padding-bottom: 5rem;
        }

        .card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            padding: 1.5rem;
            position: relative;
            transition: all 0.2s;
            cursor: pointer;
            display: flex;
            flex-direction: column;
            min-height: 280px;
        }

        .card:hover { border-color: var(--neon); transform: translateY(-3px); box-shadow: 0 5px 20px rgba(170, 255, 0, 0.1); }

        .card h3 { color: #fff; font-size: 1rem; margin-bottom: 1rem; text-transform: uppercase; min-height: 2.4em; overflow: hidden; }

        .tag-row { display: flex; gap: 0.5rem; margin-bottom: 1rem; flex-wrap: wrap; }
        .tag { font-size: 0.65rem; color: var(--neon); border: 1px solid var(--neon); padding: 2px 8px; text-transform: uppercase; }

        .card .preview {
            font-size: 0.85rem;
            color: #bbb;
            flex-grow: 1;
            margin-bottom: 1rem;
            display: -webkit-box;
            -webkit-line-clamp: 3;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }

        .card .footer {
            border-top: 1px solid var(--border);
            padding-top: 1rem;
            color: var(--muted);
            font-size: 0.75rem;
            text-transform: uppercase;
        }

        /* Modal */
        #modal {
            position: fixed;
            top: 0; left: 0; width: 100%; height: 100%;
            background: rgba(0,0,0,0.95);
            display: none;
            z-index: 1000;
            padding: 2rem;
            overflow-y: auto;
        }

        .modal-inner {
            background: #0a0a0a;
            border: 2px solid var(--neon);
            max-width: 900px;
            margin: 0 auto;
            padding: 3rem;
            position: relative;
            box-shadow: 0 0 50px rgba(170, 255, 0, 0.1);
        }

        .close-x {
            position: absolute;
            top: 1rem; right: 1.5rem;
            color: var(--neon);
            cursor: pointer;
            font-size: 1.5rem;
            font-weight: bold;
        }

        .modal-inner h2 { color: var(--neon); margin-bottom: 2rem; text-transform: uppercase; border-bottom: 1px solid var(--neon); padding-bottom: 1rem; font-size: 1.8rem; }
        .m-section { margin-bottom: 2.5rem; }
        .m-label { color: var(--neon); font-size: 0.75rem; margin-bottom: 0.8rem; display: block; letter-spacing: 2px; text-transform: uppercase; border-left: 2px solid var(--neon); padding-left: 10px; }
        .m-text { font-size: 1rem; color: #eee; line-height: 1.6; }

        .btn-link {
            display: inline-block;
            background: var(--neon);
            color: #000;
            padding: 1.2rem 2.5rem;
            text-decoration: none;
            font-weight: bold;
            text-transform: uppercase;
            font-size: 1rem;
            margin-top: 1rem;
            transition: all 0.2s;
        }

        .btn-link:hover { transform: scale(1.02); box-shadow: 0 0 20px var(--neon); }

        #status-msg { text-align: center; padding: 2rem; color: var(--muted); }

        @media (max-width: 768px) {
            .grid { grid-template-columns: 1fr; }
            .modal-inner { padding: 1.5rem; }
            body { padding: 1rem; }
        }
    </style>
</head>
<body>

    <div class="container">
        <header>
            <h1>GOV SCHEMES TERMINAL</h1>
            <div class="stats-line">
                <span>SYSTEM_V: 2.0.4</span>
                <span id="counter">RECORDS: {count}</span>
                <span style="color: var(--neon)">ACCESS_GRANTED</span>
            </div>
        </header>

        <div class="controls">
            <div class="input-box">
                <label>Terminal Search</label>
                <input type="text" id="query" placeholder="Enter keywords..." autocomplete="off">
            </div>
            <div class="input-box">
                <label>Scope</label>
                <select id="state">
                    <option value="">ANY_REGION</option>
                    <option value="All">NATIONAL</option>
                    <option value="Maharashtra">MAHARASHTRA</option>
                </select>
            </div>
            <div class="input-box">
                <label>Industry</label>
                <select id="cat">
                    <option value="">ANY_CATEGORY</option>
                    <option value="welfare">WELFARE</option>
                    <option value="agriculture">AGRICULTURE</option>
                    <option value="education">EDUCATION</option>
                    <option value="health">HEALTH</option>
                    <option value="employment">EMPLOYMENT</option>
                    <option value="housing">HOUSING</option>
                    <option value="food">FOOD</option>
                    <option value="pension">PENSION</option>
                    <option value="loans">LOANS</option>
                </select>
            </div>
            <div class="input-box">
                <label>Gender_P</label>
                <select id="gender">
                    <option value="">ANY_GENDER</option>
                    <option value="female">WOMEN / GIRLS ONLY</option>
                    <option value="male">GENERAL / MALE</option>
                </select>
            </div>
            <div class="input-box">
                <label>Income_P</label>
                <select id="income">
                    <option value="">ANY_INCOME</option>
                    <option value="bpl">BPL / POOR</option>
                    <option value="marginal">LOW INCOME / SMALL FARMER</option>
                </select>
            </div>
            <div class="input-box">
                <label>Age_P</label>
                <select id="age">
                    <option value="">ANY_AGE</option>
                    <option value="senior">SENIOR CITIZEN</option>
                    <option value="student">STUDENT / YOUTH</option>
                </select>
            </div>
        </div>

        <div id="status-msg">INITIALIZING TERMINAL DATA...</div>
        <div id="grid" class="grid"></div>
    </div>

    <div id="modal">
        <div class="modal-inner">
            <span class="close-x" onclick="closeModal()">[X]</span>
            <div id="modal-content"></div>
        </div>
    </div>

    <script id="scheme-data" type="application/json">
        {schemes_json}
    </script>

    <script>
        // Global Data Access
        let allData = [];
        try {
            allData = JSON.parse(document.getElementById('scheme-data').textContent);
        } catch (e) {
            document.getElementById('status-msg').innerHTML = "ERROR: FAILED TO PARSE DATABASE.";
        }

        const grid = document.getElementById('grid');
        const statusMsg = document.getElementById('status-msg');
        const counter = document.getElementById('counter');

        const filterInputs = {
            q: document.getElementById('query'),
            state: document.getElementById('state'),
            cat: document.getElementById('cat'),
            gender: document.getElementById('gender'),
            income: document.getElementById('income'),
            age: document.getElementById('age')
        };

        function render(items) {
            statusMsg.style.display = items.length > 0 ? 'none' : 'block';
            statusMsg.innerHTML = items.length === 0 ? "NO MATCHING RECORDS FOUND." : "";
            
            counter.innerHTML = `RECORDS: ${items.length}`;

            grid.innerHTML = items.map((s, idx) => `
                <div class="card" onclick="openDetails(${idx})">
                    <div class="tag-row">
                        <span class="tag">${s.state}</span>
                        <span class="tag">${s.category}</span>
                    </div>
                    <h3>${s.name}</h3>
                    <div class="preview">${s.description}</div>
                    <div class="footer">
                        LOG_ID: #SCR-2024-${(1000 + idx)}
                    </div>
                </div>
            `).join('');
            
            // Critical: Store the current filtered list for modal access
            window._currentItems = items;
        }

        function filter() {
            const q = filterInputs.q.value.toLowerCase().trim();
            const state = filterInputs.state.value;
            const cat = filterInputs.cat.value;
            const gender = filterInputs.gender.value;
            const income = filterInputs.income.value;
            const age = filterInputs.age.value;

            const results = allData.filter(s => {
                const searchSpace = `${s.name} ${s.description} ${s.eligibility} ${s.benefits}`.toLowerCase();
                
                // 1. Keyword search
                if (q && !searchSpace.includes(q)) return false;
                
                // 2. Region match
                if (state && s.state !== state) return false;
                
                // 3. Category match
                if (cat && s.category !== cat) return false;
                
                // 4. Gender logic
                if (gender === 'female') {
                    if (!searchSpace.includes('women') && !searchSpace.includes('female') && !searchSpace.includes('girl')) return false;
                }
                
                // 5. Income logic
                if (income === 'bpl') {
                    if (!searchSpace.includes('bpl') && !searchSpace.includes('poverty line') && !searchSpace.includes('poor')) return false;
                } else if (income === 'marginal') {
                    if (!searchSpace.includes('marginal') && !searchSpace.includes('low income') && !searchSpace.includes('small farmer')) return false;
                }

                // 6. Age logic
                if (age === 'senior') {
                    if (!searchSpace.includes('senior') && !searchSpace.includes('old age') && !searchSpace.includes('pension')) return false;
                } else if (age === 'student') {
                    if (!searchSpace.includes('student') && !searchSpace.includes('scholarship') && !searchSpace.includes('youth') && !searchSpace.includes('education')) return false;
                }

                return true;
            });

            render(results);
        }

        function openDetails(idx) {
            const s = window._currentItems[idx];
            document.getElementById('modal-content').innerHTML = `
                <h2>${s.name}</h2>
                <div class="m-section">
                    <span class="m-label">REGIONAL_SCOPE</span>
                    <div class="m-text">${s.state} / ${s.category}</div>
                </div>
                <div class="m-section">
                    <span class="m-label">DESCRIPTION_LOG</span>
                    <div class="m-text">${s.description}</div>
                </div>
                <div class="m-section">
                    <span class="m-label">ELIGIBILITY_CRITERIA</span>
                    <div class="m-text">${s.eligibility || 'GENERAL_CLEARANCE_REQUIRED'}</div>
                </div>
                <div class="m-section">
                    <span class="m-label">BENEFITS_ARRAY</span>
                    <div class="m-text">${s.benefits || 'SOCIAL_SUPPORT_PACKAGE'}</div>
                </div>
                <a href="${s.source}" target="_blank" class="btn-link">EXECUTE_PORTAL_UP_STREAM ↗</a>
            `;
            document.getElementById('modal').style.display = 'block';
            document.body.style.overflow = 'hidden';
        }

        function closeModal() {
            document.getElementById('modal').style.display = 'none';
            document.body.style.overflow = 'auto';
        }

        // Attach listeners
        Object.values(filterInputs).forEach(input => {
            input.oninput = filter;
        });

        // FORCE STARTUP STATE
        window.addEventListener('load', () => {
            // Force reset values to ensure "Show All"
            Object.values(filterInputs).forEach(input => input.value = "");
            
            // Initial render
            if (allData.length > 0) {
                render(allData);
            } else {
                statusMsg.innerHTML = "SYSTEM ERROR: NO DATA LOADED.";
            }
        });
    </script>
</body>
</html>
"""

    final_html = html_template.replace("{schemes_json}", json.dumps(schemes_data)).replace("{count}", str(len(all_schemes)))
    
    with open("neon_schemes_dashboard.html", "w", encoding="utf-8") as f:
        f.write(final_html)
    
    print(f"Success! Rebuilt Neon Dashboard with {len(all_schemes)} schemes.")

if __name__ == "__main__":
    generate_neon_dashboard()
