import pandas as pd
import json
from pandas import ExcelWriter

# Load data
with open("data/ticket_summary_HO00010652.json") as f:
    data = json.load(f)

df = pd.DataFrame(data)
df["date_only"] = pd.to_datetime(df["date"]).dt.date.astype(str)

# Helper to write multiple tables per sheet, with per-date total row

def write_tables_by_date(writer, sheet_name, df, columns, groupby_cols=None, agg_funcs=None):
    worksheet = writer.book.add_worksheet(sheet_name)
    writer.sheets[sheet_name] = worksheet
    row = 0
    all_dates = sorted(df["date_only"].unique())
    for date in all_dates:
        subdf = df[df["date_only"] == date]
        if groupby_cols:
            table = subdf.groupby(groupby_cols).agg(agg_funcs).reset_index()
            # Add show_count if in Show Summary or Cinema Summary
            if sheet_name in ["Show Summary", "Cinema Summary"]:
                table['show_count'] = subdf.groupby(groupby_cols).size().values
            # Calculate occupancy as bookedSeats/totalSeats
            if 'bookedSeats' in table.columns and 'totalSeats' in table.columns:
                table['occupancy'] = (table['bookedSeats'] / table['totalSeats']).round(2)
        else:
            table = subdf[columns].copy()
        # Write date header
        worksheet.write(row, 0, f"Date: {date}", writer.book.add_format({'bold': True, 'bg_color': '#FFD966', 'border': 1, 'align': 'left'}))
        row += 1
        # Write table
        table.to_excel(writer, sheet_name=sheet_name, startrow=row, index=False, header=True)
        # Style header
        for col in range(len(table.columns)):
            worksheet.write(row, col, table.columns[col], writer.book.add_format({'bold': True, 'bg_color': '#4472C4', 'font_color': 'white', 'border': 1, 'align': 'left'}))
        row += 1
        # Per-date total row
        total_row = table.select_dtypes(include='number').sum()
        # For occupancy, recalculate as total booked / total seats
        if 'bookedSeats' in table.columns and 'totalSeats' in table.columns:
            total_occupancy = (total_row['bookedSeats'] / total_row['totalSeats']) if total_row['totalSeats'] else 0
            total_row['occupancy'] = round(total_occupancy, 2)
        total_row = ["Total"] + [total_row.get(col, "") for col in table.columns[1:]]
        for col, val in enumerate(total_row):
            worksheet.write(row + len(table), col, val, writer.book.add_format({'bold': True, 'bg_color': '#D9E1F2', 'border': 1, 'align': 'left'}))
        row += len(table) + 1
    # Aggregate table
    worksheet.write(row, 0, "Aggregate (All Dates)", writer.book.add_format({'bold': True, 'bg_color': '#A9D08E', 'border': 1, 'align': 'left'}))
    row += 1
    if groupby_cols:
        agg_table = df.groupby(groupby_cols).agg(agg_funcs).reset_index()
        # Add show_count if in Show Summary or Cinema Summary
        if sheet_name in ["Show Summary", "Cinema Summary"]:
            agg_table['show_count'] = df.groupby(groupby_cols).size().values
        if 'bookedSeats' in agg_table.columns and 'totalSeats' in agg_table.columns:
            agg_table['occupancy'] = (agg_table['bookedSeats'] / agg_table['totalSeats']).round(2)
    else:
        agg_table = df[columns].copy()
    agg_table.to_excel(writer, sheet_name=sheet_name, startrow=row, index=False, header=True)
    for col in range(len(agg_table.columns)):
        worksheet.write(row, col, agg_table.columns[col], writer.book.add_format({'bold': True, 'bg_color': '#4472C4', 'font_color': 'white', 'border': 1, 'align': 'left'}))
    # Aggregate total row
    total_row = agg_table.select_dtypes(include='number').sum()
    if 'bookedSeats' in agg_table.columns and 'totalSeats' in agg_table.columns:
        total_occupancy = (total_row['bookedSeats'] / total_row['totalSeats']) if total_row['totalSeats'] else 0
        total_row['occupancy'] = round(total_occupancy, 2)
    total_row = ["Total"] + [total_row.get(col, "") for col in agg_table.columns[1:]]
    for col, val in enumerate(total_row):
        worksheet.write(row + len(agg_table), col, val, writer.book.add_format({'bold': True, 'bg_color': '#D9E1F2', 'border': 1, 'align': 'left'}))
    # Compact columns
    for col in range(len(agg_table.columns)):
        worksheet.set_column(col, col, 12)

with ExcelWriter("data/ticket_summary_HO00010652_bydate_final.xlsx", engine="xlsxwriter") as writer:
    # Sheet 1: Full Data by date
    write_tables_by_date(
        writer, "Full Data",
        df,
        columns=list(df.columns.drop("date_only")),
        groupby_cols=None,
        agg_funcs=None
    )
    # Sheet 2: Show List by date
    write_tables_by_date(
        writer, "Show List",
        df,
        columns=["cinemaId", "screenName", "date", "totalSeats", "availableSeats", "bookedSeats", "occupancy"],
        groupby_cols=None,
        agg_funcs=None
    )
    # Sheet 3: Show Summary by date
    write_tables_by_date(
        writer, "Show Summary",
        df,
        columns=["cinemaId", "screenName", "date", "totalSeats", "availableSeats", "bookedSeats", "occupancy"],
        groupby_cols=["cinemaId", "screenName", "date_only"],
        agg_funcs={
            "totalSeats": "sum",
            "availableSeats": "sum",
            "bookedSeats": "sum",
            "occupancy": "mean"
        }
    )
    # Sheet 4: Cinema Summary by date
    write_tables_by_date(
        writer, "Cinema Summary",
        df,
        columns=["cinemaId", "screenName", "date", "totalSeats", "availableSeats", "bookedSeats", "occupancy"],
        groupby_cols=["cinemaId", "date_only"],
        agg_funcs={
            "screenName": pd.Series.nunique,
            "totalSeats": "sum",
            "availableSeats": "sum",
            "bookedSeats": "sum",
            "occupancy": "mean"
        }
    )

print("Excel file created: data/ticket_summary_HO00010652_bydate_final.xlsx")
