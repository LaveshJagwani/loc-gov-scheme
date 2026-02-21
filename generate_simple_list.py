import scrapers
import os

def generate_simple_list():
    print("Fetching schemes for simple list...")
    all_schemes = scrapers.get_all_schemes()
    all_schemes = sorted(all_schemes, key=lambda x: x.scheme_name)
    count = len(all_schemes)
    
    html_header = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Simple Schemes List</title>
    <style>
        body {{ font-family: sans-serif; padding: 20px; background: #fff; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; vertical-align: top; }}
        th {{ background: #f4f4f4; position: sticky; top: 0; }}
        .tag {{ display: inline-block; padding: 2px 6px; background: #eee; border-radius: 4px; font-size: 11px; font-weight: bold; }}
        tr:nth-child(even) {{ background: #fafafa; }}
    </style>
</head>
<body>
    <h1>All Government Schemes ({count})</h1>
    <table>
        <thead>
            <tr>
                <th style="width: 20%">Name</th>
                <th style="width: 10%">State/Cat</th>
                <th>Description & Benefits</th>
                <th style="width: 10%">Source</th>
            </tr>
        </thead>
        <tbody>
"""

    rows = []
    for s in all_schemes:
        rows.append(f"""
            <tr>
                <td><strong>{s.scheme_name}</strong></td>
                <td>
                    <div class="tag">{s.applicable_state}</div><br>
                    <div class="tag" style="background:#e3f2fd">{s.category}</div>
                </td>
                <td>
                    <p>{s.description}</p>
                    <p style="color: #666; font-size: 0.9em;"><strong>Benefits:</strong> {s.benefits}</p>
                    <p style="color: #666; font-size: 0.9em;"><strong>Eligibility:</strong> {s.eligibility_criteria}</p>
                </td>
                <td><a href="{s.official_source}" target="_blank">Link</a></td>
            </tr>
""")

    html_footer = """
        </tbody>
    </table>
</body>
</html>
"""

    final_html = html_header + "".join(rows) + html_footer

    with open("simple_schemes_list.html", "w", encoding="utf-8") as f:
        f.write(final_html)
    
    print(f"Done! Open simple_schemes_list.html")

if __name__ == "__main__":
    generate_simple_list()
