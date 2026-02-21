import scrapers
import os

def generate_html():
    print("Fetching all schemes... this may take a moment.")
    all_schemes = scrapers.get_all_schemes()
    
    html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>All Scraped Government Schemes</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;700&display=swap" rel="stylesheet">
    <style>
        body {{
            font-family: 'Outfit', sans-serif;
            background-color: #f8fafc;
            color: #1e293b;
            padding: 2rem;
            max-width: 1200px;
            margin: 0 auto;
        }}
        h1 {{
            color: #4f46e5;
            text-align: center;
            margin-bottom: 2rem;
        }}
        .stats {{
            text-align: center;
            margin-bottom: 2rem;
            font-weight: bold;
            color: #64748b;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }}
        th, td {{
            padding: 1rem;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }}
        th {{
            background-color: #4f46e5;
            color: white;
            font-weight: 700;
        }}
        tr:hover {{
            background-color: #f1f5f9;
        }}
        .category {{
            display: inline-block;
            padding: 0.25rem 0.5rem;
            background: #e0e7ff;
            color: #4338ca;
            border-radius: 6px;
            font-size: 0.8rem;
            font-weight: bold;
            text-transform: uppercase;
        }}
        .source-link {{
            color: #10b981;
            text-decoration: none;
            font-weight: bold;
        }}
        .source-link:hover {{
            text-decoration: underline;
        }}
    </style>
</head>
<body>
    <h1>Database of All Scraped Schemes</h1>
    <div class="stats">Total Schemes Found: {count}</div>
    <table>
        <thead>
            <tr>
                <th>Scheme Name</th>
                <th>Category</th>
                <th>State</th>
                <th>Description</th>
                <th>Source</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
</body>
</html>
"""

    rows = ""
    for s in sorted(all_schemes, key=lambda x: x.scheme_name):
        rows += f"""
            <tr>
                <td><strong>{s.scheme_name}</strong></td>
                <td><span class="category">{s.category}</span></td>
                <td>{s.applicable_state}</td>
                <td>{s.description[:200]}...</td>
                <td><a href="{s.official_source}" class="source-link" target="_blank">Visit</a></td>
            </tr>
        """

    final_html = html_template.format(count=len(all_schemes), rows=rows)
    
    with open("all_schemes_list.html", "w", encoding="utf-8") as f:
        f.write(final_html)
    
    print(f"Success! Created all_schemes_list.html with {len(all_schemes)} schemes.")

if __name__ == "__main__":
    generate_html()
