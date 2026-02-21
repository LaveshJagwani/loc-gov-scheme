import scrapers
import os
import json

def generate_premium_dashboard():
    print("Fetching schemes for premium dashboard...")
    all_schemes = scrapers.get_all_schemes()
    
    # Sort schemes by name
    all_schemes = sorted(all_schemes, key=lambda x: x.scheme_name)
    
    # Convert schemes to JS-friendly list of dicts
    schemes_data = []
    for s in all_schemes:
        schemes_data.append({
            "name": s.scheme_name,
            "category": s.category,
            "state": s.applicable_state,
            "description": s.description,
            "benefits": s.benefits,
            "eligibility": s.eligibility_criteria,
            "source": s.official_source
        })

    html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Government Schemes Dashboard | Blue Collar Workers</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary: #4f46e5;
            --primary-hover: #4338ca;
            --bg: #f8fafc;
            --card-bg: #ffffff;
            --text-main: #1e293b;
            --text-muted: #64748b;
            --border: #e2e8f0;
            --accent: #10b981;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Outfit', sans-serif;
            background-color: var(--bg);
            color: var(--text-main);
            line-height: 1.6;
            padding-bottom: 5rem;
        }

        header {
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            color: white;
            padding: 4rem 2rem;
            text-align: center;
            margin-bottom: -3rem;
            clip-path: polygon(0 0, 100% 0, 100% 85%, 0 100%);
        }

        header h1 {
            font-size: 3rem;
            font-weight: 700;
            margin-bottom: 1rem;
            letter-spacing: -0.02em;
        }

        header p {
            font-size: 1.25rem;
            opacity: 0.9;
            max-width: 600px;
            margin: 0 auto;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 2rem;
        }

        .search-controls {
            background: white;
            padding: 2rem;
            border-radius: 1.5rem;
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
            display: flex;
            gap: 1rem;
            flex-wrap: wrap;
            position: relative;
            z-index: 10;
            margin-bottom: 3rem;
        }

        .search-box {
            flex: 1;
            min-width: 300px;
            position: relative;
        }

        .search-box input {
            width: 100%;
            padding: 1rem 1.5rem;
            padding-left: 3rem;
            border: 2px solid var(--border);
            border-radius: 1rem;
            font-family: inherit;
            font-size: 1rem;
            transition: all 0.2s;
        }

        .search-box input:focus {
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 4px rgba(79, 70, 229, 0.1);
        }

        .search-box i {
            position: absolute;
            left: 1.2rem;
            top: 50%;
            transform: translateY(-50%);
            color: var(--text-muted);
        }

        .filter-group {
            display: flex;
            gap: 0.5rem;
            align-items: center;
        }

        select {
            padding: 1rem 1.5rem;
            border: 2px solid var(--border);
            border-radius: 1rem;
            font-family: inherit;
            background: white;
            cursor: pointer;
            min-width: 160px;
        }

        .stats-bar {
            margin-bottom: 2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-weight: 500;
            color: var(--text-muted);
        }

        .scheme-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 2rem;
        }

        .scheme-card {
            background: white;
            border-radius: 1.5rem;
            padding: 2rem;
            border: 1px solid var(--border);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            display: flex;
            flex-direction: column;
            cursor: pointer;
        }

        .scheme-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.05), 0 10px 10px -5px rgba(0, 0, 0, 0.02);
            border-color: var(--primary);
        }

        .scheme-card .badge-group {
            display: flex;
            gap: 0.5rem;
            margin-bottom: 1rem;
        }

        .badge {
            padding: 0.25rem 0.75rem;
            border-radius: 2rem;
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
        }

        .badge-category {
            background: rgba(79, 70, 229, 0.1);
            color: var(--primary);
        }

        .badge-state {
            background: rgba(16, 185, 129, 0.1);
            color: var(--accent);
        }

        .scheme-card h3 {
            font-size: 1.25rem;
            margin-bottom: 1rem;
            color: var(--text-main);
            font-weight: 700;
        }

        .scheme-card p {
            font-size: 0.95rem;
            color: var(--text-muted);
            margin-bottom: 1.5rem;
            flex-grow: 1;
            display: -webkit-box;
            -webkit-line-clamp: 3;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }

        .scheme-card .footer {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-top: auto;
        }

        .view-btn {
            background: var(--primary);
            color: white;
            text-decoration: none;
            padding: 0.75rem 1.5rem;
            border-radius: 0.75rem;
            font-weight: 600;
            font-size: 0.9rem;
            transition: all 0.2s;
        }

        .view-btn:hover {
            background: var(--primary-hover);
            transform: scale(1.05);
        }

        /* Modal Styles */
        #modal-overlay {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(15, 23, 42, 0.8);
            backdrop-filter: blur(8px);
            display: none;
            justify-content: center;
            align-items: center;
            z-index: 1000;
            padding: 2rem;
        }

        .modal {
            background: white;
            width: 100%;
            max-width: 800px;
            max-height: 90vh;
            border-radius: 2rem;
            overflow-y: auto;
            position: relative;
            padding: 3rem;
            animation: modalIn 0.3s ease-out;
        }

        @keyframes modalIn {
            from { transform: translateY(20px); opacity: 0; }
            to { transform: translateY(0); opacity: 1; }
        }

        .close-modal {
            position: absolute;
            right: 2rem;
            top: 2rem;
            font-size: 2rem;
            cursor: pointer;
            color: var(--text-muted);
        }

        .modal-header h2 {
            font-size: 2rem;
            margin-bottom: 1rem;
        }

        .modal-section {
            margin-bottom: 2rem;
        }

        .modal-section h4 {
            font-size: 1.1rem;
            margin-bottom: 0.5rem;
            color: var(--primary);
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        .modal-footer {
            border-top: 1px solid var(--border);
            padding-top: 2rem;
            display: flex;
            justify-content: center;
        }

        .source-btn {
            background: #0f172a;
            color: white;
            text-decoration: none;
            padding: 1.25rem 3rem;
            border-radius: 1rem;
            font-weight: 700;
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            transition: all 0.2s;
        }

        .source-btn:hover {
            background: #000;
            transform: translateY(-2px);
        }

        /* Loading Animation */
        .loader {
            display: none;
            text-align: center;
            padding: 5rem;
        }

        .loader-spinner {
            width: 50px;
            height: 50px;
            border: 5px solid rgba(79, 70, 229, 0.1);
            border-top-color: var(--primary);
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 1rem;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        @media (max-width: 768px) {
            header h1 { font-size: 2rem; }
            .search-controls { padding: 1.5rem; }
            .modal { padding: 1.5rem; }
            .scheme-grid { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>

    <header>
        <h1>GovSchemes Hub</h1>
        <p>A comprehensive collection of 400+ government schemes curated for blue-collar workers and their families.</p>
    </header>

    <div class="container">
        <div class="search-controls">
            <div class="search-box">
                <input type="text" id="scheme-search" placeholder="Search schemes by name, keyword, or state...">
            </div>
            <div class="filter-group">
                <select id="category-filter">
                    <option value="">All Categories</option>
                    <option value="welfare">Welfare</option>
                    <option value="agriculture">Agriculture</option>
                    <option value="education">Education</option>
                    <option value="health">Health</option>
                    <option value="employment">Employment</option>
                    <option value="housing">Housing</option>
                    <option value="food">Food</option>
                    <option value="pension">Pension</option>
                    <option value="loans">Loans</option>
                </select>
                <select id="state-filter">
                    <option value="">All States</option>
                    <option value="All">National (Central)</option>
                    <option value="Maharashtra">Maharashtra</option>
                </select>
            </div>
        </div>

        <div class="stats-bar">
            <span id="result-count">Showing 0 schemes</span>
            <span style="color: var(--accent);">● Live Database</span>
        </div>

        <div id="loader" class="loader">
            <div class="loader-spinner"></div>
            <p>Filtering database...</p>
        </div>

        <div id="scheme-grid" class="scheme-grid">
            <!-- Cards will be injected here -->
        </div>
    </div>

    <div id="modal-overlay">
        <div class="modal">
            <span class="close-modal">&times;</span>
            <div id="modal-content">
                <!-- Content will be injected here -->
            </div>
        </div>
    </div>

    <script>
        const schemes = {schemes_json};
        
        const searchInput = document.getElementById('scheme-search');
        const categoryFilter = document.getElementById('category-filter');
        const stateFilter = document.getElementById('state-filter');
        const grid = document.getElementById('scheme-grid');
        const resultCount = document.getElementById('result-count');
        const loader = document.getElementById('loader');
        const modalOverlay = document.getElementById('modal-overlay');
        const modalContent = document.getElementById('modal-content');
        const closeModal = document.querySelector('.close-modal');

        function renderSchemes(filtered) {
            grid.innerHTML = '';
            resultCount.textContent = `Showing ${{filtered.length}} schemes`;
            
            if (filtered.length === 0) {
                grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 5rem;"><h3>No schemes found matching your criteria.</h3></div>';
                return;
            }

            filtered.forEach((s, index) => {{
                const card = document.createElement('div');
                card.className = 'scheme-card';
                card.onclick = () => showDetails(s);
                
                card.innerHTML = `
                    <div class="badge-group">
                        <span class="badge badge-category">${{s.category}}</span>
                        <span class="badge badge-state">${{s.state === 'All' ? 'National' : s.state}}</span>
                    </div>
                    <h3>${{s.name}}</h3>
                    <p>${{s.description}}</p>
                    <div class="footer">
                        <span style="font-size: 0.8rem; color: #94a3b8;">#${{index + 1}}</span>
                        <span class="view-btn">View Details</span>
                    </div>
                `;
                grid.appendChild(card);
            }});
        }

        function filterSchemes() {
            loader.style.display = 'block';
            grid.style.opacity = '0.5';
            
            setTimeout(() => {{
                const query = searchInput.value.toLowerCase();
                const category = categoryFilter.value;
                const state = stateFilter.value;

                const filtered = schemes.filter(s => {{
                    const matchesQuery = s.name.toLowerCase().includes(query) || 
                                       s.description.toLowerCase().includes(query) ||
                                       s.state.toLowerCase().includes(query);
                    const matchesCategory = category === '' || s.category === category;
                    const matchesState = state === '' || s.state === state;
                    
                    return matchesQuery && matchesCategory && matchesState;
                }});

                renderSchemes(filtered);
                loader.style.display = 'none';
                grid.style.opacity = '1';
            }}, 100);
        }

        function showDetails(s) {
            modalContent.innerHTML = `
                <div class="modal-header">
                    <div class="badge-group">
                        <span class="badge badge-category">${{s.category}}</span>
                        <span class="badge badge-state">${{s.state === 'All' ? 'National Scheme' : s.state + ' State Scheme'}}</span>
                    </div>
                    <h2>${{s.name}}</h2>
                </div>
                <div class="modal-section">
                    <h4>Description</h4>
                    <p>${{s.description}}</p>
                </div>
                <div class="modal-section">
                    <h4>Eligibility</h4>
                    <p>${{s.eligibility || 'Refer to the official source for detailed eligibility criteria.'}}</p>
                </div>
                <div class="modal-section">
                    <h4>Benefits</h4>
                    <p>${{s.benefits || 'Financial/Social assistance as per government norms.'}}</p>
                </div>
                <div class="modal-footer">
                    <a href="${{s.source}}" target="_blank" class="source-btn">
                        Apply on Official Portal ↗
                    </a>
                </div>
            `;
            modalOverlay.style.display = 'flex';
            document.body.style.overflow = 'hidden';
        }

        searchInput.addEventListener('input', filterSchemes);
        categoryFilter.addEventListener('change', filterSchemes);
        stateFilter.addEventListener('change', filterSchemes);

        closeModal.onclick = () => {{
            modalOverlay.style.display = 'none';
            document.body.style.overflow = 'auto';
        }};

        window.onclick = (event) => {{
            if (event.target == modalOverlay) {{
                modalOverlay.style.display = 'none';
                document.body.style.overflow = 'auto';
            }}
        }};

        // Initial render
        renderSchemes(schemes);
    </script>
</body>
</html>
    """

    final_html = html_template.replace("{schemes_json}", json.dumps(schemes_data))
    
    with open("schemes_dashboard.html", "w", encoding="utf-8") as f:
        f.write(final_html)
    
    print(f"Success! Created premium schemes_dashboard.html with {len(all_schemes)} schemes.")

if __name__ == "__main__":
    generate_premium_dashboard()
