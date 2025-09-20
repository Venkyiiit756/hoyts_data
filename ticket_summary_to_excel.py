import pandas as pd
import json
from collections import defaultdict
from pandas import ExcelWriter

# Load data
with open("data/ticket_summary_HO00010652.json") as f:
    data = json.load(f)

df = pd.DataFrame(data)

# Sheet 1: Full data
sheet1 = df.copy()

# Sheet 2: cinemaId, screenName, date, totalSeats, availableSeats, bookedSeats, occupancy
sheet2 = df[["cinemaId", "screenName", "date", "totalSeats", "availableSeats", "bookedSeats", "occupancy"]].copy()

# Sheet 3: Group by cinemaId, screenName, date (shows), aggregate seat stats
sheet3 = df.groupby(["cinemaId", "screenName", "date"]).agg({
    "totalSeats": "sum",
    "availableSeats": "sum",
    "bookedSeats": "sum",
    "occupancy": "mean"
}).reset_index()

# Sheet 4: Cinema summary
cinema_group = df.groupby(["cinemaId"]).agg(
    screen_count=("screenName", pd.Series.nunique),
    show_count=("sessionId", "count"),
    totalSeats=("totalSeats", "sum"),
    availableSeats=("availableSeats", "sum"),
    bookedSeats=("bookedSeats", "sum"),
    occupancy=("occupancy", "mean")
).reset_index()

# Add total rows
sheet1.loc["Total"] = sheet1.select_dtypes(include='number').sum()
sheet2.loc["Total"] = sheet2.select_dtypes(include='number').sum()
sheet3.loc["Total"] = sheet3.select_dtypes(include='number').sum()
cinema_group.loc["Total"] = cinema_group.select_dtypes(include='number').sum()

# Excel formatting
with ExcelWriter("data/ticket_summary_HO00010652.xlsx", engine="xlsxwriter") as writer:
    sheet1.to_excel(writer, sheet_name="Full Data", index=False)
    sheet2.to_excel(writer, sheet_name="Show List", index=False)
    sheet3.to_excel(writer, sheet_name="Show Summary", index=False)
    cinema_group.to_excel(writer, sheet_name="Cinema Summary", index=False)

    workbook = writer.book
    header_format = workbook.add_format({
        'bold': True, 'bg_color': '#4472C4', 'font_color': 'white', 'border': 1, 'align': 'center'})
    total_format = workbook.add_format({
        'bold': True, 'bg_color': '#D9E1F2', 'border': 1, 'align': 'center'})
    border_format = workbook.add_format({'border': 1})

    for sheet_name in ["Full Data", "Show List", "Show Summary", "Cinema Summary"]:
        worksheet = writer.sheets[sheet_name]
        nrows, ncols = writer.sheets[sheet_name].dim_rowmax+1, writer.sheets[sheet_name].dim_colmax+1
        # Header
        worksheet.set_row(0, None, header_format)
        # Borders
        worksheet.conditional_format(0, 0, nrows, ncols-1, {'type': 'no_blanks', 'format': border_format})
        worksheet.conditional_format(0, 0, nrows, ncols-1, {'type': 'blanks', 'format': border_format})
        # Total row
        worksheet.set_row(nrows-1, None, total_format)
        # Autofit columns
        for col in range(ncols):
            worksheet.set_column(col, col, 18)

print("Excel file created: data/ticket_summary_HO00010652.xlsx")
