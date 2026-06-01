from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import io
import os
import time
from scraper import scrape_google_maps

app = Flask(__name__)

@app.after_request
def add_cors_headers(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Global state for progress tracking (simplified for local use)
scraping_state = {
    "is_searching": False,
    "msg": "Idle",
    "pct": 0,
    "count": 0,
    "leads": []
}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/progress")
def progress():
    return jsonify({
        "msg": scraping_state["msg"],
        "pct": scraping_state["pct"],
        "count": scraping_state["count"],
        "active": scraping_state["is_searching"]
    })

@app.route("/search", methods=["POST"])
def search():
    global scraping_state
    
    if scraping_state["is_searching"]:
        return jsonify({"error": "A search is already in progress. Please wait."}), 400
        
    data = request.json
    query = data.get("query")
    qty = int(data.get("qty", 10))
    
    # Reset state
    scraping_state["is_searching"] = True
    scraping_state["msg"] = "Starting..."
    scraping_state["pct"] = 0
    scraping_state["count"] = 0
    scraping_state["leads"] = []
    
    def on_progress(msg, pct, count):
        scraping_state["msg"] = msg
        if pct is not None: scraping_state["pct"] = pct
        if count is not None: scraping_state["count"] = count
        
    try:
        # Run the scraper
        leads = scrape_google_maps(query, qty, on_progress=on_progress)
        scraping_state["leads"] = leads
        scraping_state["msg"] = "Finished"
        scraping_state["pct"] = 100
        return jsonify({"leads": leads})
    except Exception as e:
        scraping_state["msg"] = f"Error: {str(e)}"
        return jsonify({"error": str(e)}), 500
    finally:
        scraping_state["is_searching"] = False

@app.route("/export", methods=["POST"])
def export():
    data = request.json
    export_type = data.get("type", "all")
    leads = data.get("leads", [])
    
    if not leads:
        return jsonify({"error": "No leads provided"}), 400
        
    df = pd.DataFrame(leads)
    
    # Filter for no-website if requested
    if export_type == "no_website":
        # Match index.html logic for "No Website"
        mask = df['website'].isna() | (df['website'].astype(str).str.strip().str.upper() == "N/A") | (df['website'].astype(str).str.strip() == "")
        df = df[mask]

    # Professional Column Names
    rename_map = {
        "name": "Business Name",
        "phone": "Phone Number",
        "address": "Address",
        "website": "Website URL",
        "rating": "Google Rating"
    }
    df = df.rename(columns=rename_map)
    
    # Use only available columns
    available_cols = [v for k, v in rename_map.items() if v in df.columns]
    if available_cols:
        df = df[available_cols]

    # Create Excel in memory
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Leads')
    
    output.seek(0)
    
    filename = "No_Website_Leads.xlsx" if export_type == "no_website" else "All_Leads.xlsx"
    
    return send_file(
        output,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=filename
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting Lead Generation Dashboard on http://localhost:{port}")
    # debug=True can cause threading issues with dual-process restarts, but useful for dev
    app.run(host="0.0.0.0", port=port, threaded=True)
