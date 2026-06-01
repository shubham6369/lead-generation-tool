"""
Filter businesses with NO website and export to Excel.
Reads from: leads.csv (and omkar_leads.csv if it exists)
Exports to: no_website_leads.xlsx
"""

import pandas as pd
import os
from datetime import datetime

def filter_no_website_leads():
    # ─── Load CSV files ────────────────────────────────────────────────
    dfs = []
    sources = ["leads.csv", "omkar_leads.csv"]
    for src in sources:
        if os.path.exists(src):
            try:
                df = pd.read_csv(src)
                df["_source"] = src
                dfs.append(df)
                print(f"  Loaded {len(df)} rows from {src}")
            except Exception as e:
                print(f"  Could not read {src}: {e}")

    if not dfs:
        print("❌ No leads files found. Run the scraper first.")
        return

    combined = pd.concat(dfs, ignore_index=True)
    print(f"\n[INFO] Total leads loaded: {len(combined)}")

    # Normalise column names
    combined.columns = [c.strip().lower() for c in combined.columns]

    # Figure out which column holds website info
    website_col = None
    for possible in ["website", "Website", "url", "URL"]:
        if possible.lower() in combined.columns:
            website_col = possible.lower()
            break

    if website_col is None:
        print("[ERROR] Could not find a 'website' column in the data.")
        print("   Available columns:", combined.columns.tolist())
        return

    # Filter: no website = N/A, blank, or None
    no_website = combined[
        combined[website_col].isna() |
        combined[website_col].str.strip().str.upper().eq("N/A") |
        combined[website_col].str.strip().eq("")
    ].copy()

    print(f"[FOUND] Businesses WITHOUT a website: {len(no_website)}")

    if no_website.empty:
        print("No businesses without a website found in the data.")
        return

    # ─── Clean up export ──────────────────────────────────────────────
    # Rename to presentable column names
    rename_map = {
        "name": "Business Name",
        "phone": "Phone Number",
        "address": "Address",
        website_col: "Website",
    }
    no_website = no_website.rename(columns={k: v for k, v in rename_map.items() if k in no_website.columns})

    # Keep only useful columns
    useful_cols = ["Business Name", "Phone Number", "Address", "Website"]
    export_cols = [c for c in useful_cols if c in no_website.columns]
    export_df = no_website[export_cols].drop_duplicates(subset=["Business Name"]).reset_index(drop=True)

    # Replace N/A website with blank for clarity
    if "Website" in export_df.columns:
        export_df["Website"] = export_df["Website"].apply(
            lambda x: "" if pd.isna(x) or str(x).strip().upper() == "N/A" else x
        )

    # ─── Write to Excel with formatting ───────────────────────────────
    output_file = "no_website_leads.xlsx"
    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        export_df.to_excel(writer, sheet_name="No Website Leads", index=False)

        ws = writer.sheets["No Website Leads"]

        # Header style
        from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

        header_fill   = PatternFill("solid", fgColor="1F4E79")  # dark blue
        header_font   = Font(bold=True, color="FFFFFF", size=12)
        row_fill_even = PatternFill("solid", fgColor="D9E1F2")  # light blue
        row_fill_odd  = PatternFill("solid", fgColor="FFFFFF")  # white
        thin_border   = Border(
            left=Side(style="thin"), right=Side(style="thin"),
            top=Side(style="thin"), bottom=Side(style="thin"),
        )

        # Column widths
        col_widths = {"Business Name": 45, "Phone Number": 18, "Address": 55, "Website": 10}
        for col_idx, col_name in enumerate(export_df.columns, 1):
            ws.column_dimensions[ws.cell(1, col_idx).column_letter].width = col_widths.get(col_name, 20)

        for row_idx, row in enumerate(ws.iter_rows(), 1):
            for cell in row:
                cell.border = thin_border
                cell.alignment = Alignment(wrap_text=True, vertical="center")
                if row_idx == 1:
                    cell.fill = header_fill
                    cell.font = header_font
                else:
                    cell.fill = row_fill_even if row_idx % 2 == 0 else row_fill_odd

        # Freeze top row
        ws.freeze_panes = "A2"

        # Add a timestamp note
        ws["A1"].comment = None  # clear any old comment

    print(f"\n[DONE] Exported {len(export_df)} businesses to: {output_file}")
    print(f"   File saved at: {os.path.abspath(output_file)}")

    # Print a quick preview
    print("\n[PREVIEW]")
    print(export_df[["Business Name", "Phone Number"]].to_string(index=True))

if __name__ == "__main__":
    filter_no_website_leads()
