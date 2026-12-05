from io import BytesIO
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, Image)
from reportlab.lib.utils import ImageReader
import plotly.io as pio
import matplotlib.pyplot as plt


def _header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawString(doc.leftMargin, 0.45*inch, "DataPilot AI | Confidential analysis")
    canvas.drawRightString(A4[0]-doc.rightMargin, 0.45*inch, f"Page {doc.page}")
    canvas.restoreState()


def generate_pdf_report(df, issues, insights, ml_result=None, profile=None, figures=None):
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4, rightMargin=48, leftMargin=48,
                            topMargin=54, bottomMargin=48, title="DataPilot AI Report")
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontSize=28,
                              alignment=TA_CENTER, textColor=colors.HexColor("#0f172a"), leading=34))
    story = [Spacer(1, 1.8*inch),
             Paragraph("DataPilot AI", styles["CoverTitle"]),
             Spacer(1, .15*inch),
             Paragraph("From raw data to meaningful decisions.", styles["Heading2"]),
             Spacer(1, .5*inch),
             Paragraph(datetime.now().strftime("Generated %B %d, %Y at %H:%M"), styles["Normal"]),
             PageBreak()]
    story.append(Paragraph("1. Dataset Overview", styles["Heading1"]))
    story.append(Paragraph(f"This report analyzes {len(df):,} rows and {len(df.columns):,} columns.", styles["Normal"]))
    if profile:
        overview = [
            ["Metric", "Value"],
            ["Rows", f"{profile['rows']:,}"],
            ["Columns", f"{profile['columns']:,}"],
            ["Missing cells", f"{profile['missing_cells']:,}"],
            ["Duplicate rows", f"{profile['duplicate_rows']:,}"],
            ["Memory", f"{profile['memory_bytes']/1024/1024:.2f} MB"],
        ]
        story.append(Table(overview, colWidths=[220, 220], repeatRows=1,
                           style=TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1e293b")),
                                             ("TEXTCOLOR",(0,0),(-1,0),colors.white),
                                             ("GRID",(0,0),(-1,-1),.5,colors.HexColor("#cbd5e1")),
                                             ("ROWBACKGROUNDS",(0,1),(-1,-1),
                                              [colors.white, colors.HexColor("#f8fafc")])])))
    story.append(Spacer(1, 12))
    story.append(Paragraph("2. Dataset Statistics", styles["Heading1"]))
    numeric = df.select_dtypes(include="number")
    if not numeric.empty:
        desc = numeric.describe().T.reset_index().head(20)
        table_data = [["Column"] + [str(c) for c in desc.columns[1:]]] 
        for _, row in desc.iterrows():
            table_data.append([str(row.iloc[0])] + [f"{v:.3g}" if isinstance(v, (int,float)) else str(v) for v in row.iloc[1:].tolist()])
        story.append(Table(table_data, repeatRows=1,
                           style=TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#334155")),
                                             ("TEXTCOLOR",(0,0),(-1,0),colors.white),
                                             ("GRID",(0,0),(-1,-1),.25,colors.HexColor("#94a3b8")),
                                             ("FONTSIZE",(0,0),(-1,-1),7)])))
    story.append(Spacer(1, 12))
    story.append(Paragraph("3. Data Quality Findings", styles["Heading1"]))
    if issues:
        data = [["Issue", "Column", "Severity", "Affected"]]
        for item in issues[:100]:
            data.append([item["issue"], item["column"], item["severity"], str(item["affected"])])
        story.append(Table(data, repeatRows=1, colWidths=[150, 170, 65, 55],
                           style=TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#334155")),
                                             ("TEXTCOLOR",(0,0),(-1,0),colors.white),
                                             ("GRID",(0,0),(-1,-1),.25,colors.HexColor("#94a3b8")),
                                             ("FONTSIZE",(0,0),(-1,-1),7)])))
    else:
        story.append(Paragraph("No quality findings were detected.", styles["Normal"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph("4. Key Insights", styles["Heading1"]))
    for item in insights[:50]:
        story.append(Paragraph(f"<b>{item['title']}</b>", styles["Heading3"]))
        story.append(Paragraph(item["explanation"], styles["Normal"]))
        story.append(Paragraph(f"Evidence: {item['evidence']}", styles["Normal"]))
        story.append(Paragraph(f"Next step: {item['next_step']}", styles["Normal"]))
    if ml_result:
        story.append(Spacer(1, 12))
        story.append(Paragraph("5. Machine Learning Comparison", styles["Heading1"]))
        comparison = ml_result["comparison"].fillna("N/A")
        data = [comparison.columns.tolist()] + [[str(v) for v in row] for row in comparison.itertuples(index=False)]
        story.append(Table(data[:21], repeatRows=1,
                           style=TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#334155")),
                                             ("TEXTCOLOR",(0,0),(-1,0),colors.white),
                                             ("GRID",(0,0),(-1,-1),.25,colors.HexColor("#94a3b8")),
                                             ("FONTSIZE",(0,0),(-1,-1),7)])))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Visualizations", styles["Heading1"]))
    if df.isna().sum().sum():
        missing = df.isna().sum()
        missing = missing[missing > 0].sort_values(ascending=False).head(15)
        chart = BytesIO()
        fig, ax = plt.subplots(figsize=(7, 3.2))
        ax.bar(missing.index.astype(str), missing.values, color="#404040")
        ax.set_title("Missing values by column")
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        fig.savefig(chart, format="png", dpi=150)
        plt.close(fig)
        chart.seek(0)
        story.append(Image(chart, width=6.5*inch, height=3*inch))
    numeric = df.select_dtypes(include="number")
    if len(numeric.columns) >= 2:
        chart = BytesIO()
        fig, ax = plt.subplots(figsize=(7, 5))
        corr = numeric.corr()
        image = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
        ax.set_xticks(range(len(corr.columns)), corr.columns, rotation=45, ha="right")
        ax.set_yticks(range(len(corr.columns)), corr.columns)
        fig.colorbar(image, ax=ax)
        ax.set_title("Numerical correlation")
        fig.tight_layout()
        fig.savefig(chart, format="png", dpi=150)
        plt.close(fig)
        chart.seek(0)
        story.append(Spacer(1, 12))
        story.append(Image(chart, width=6.5*inch, height=4.6*inch))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Limitations and Recommendations", styles["Heading1"]))
    story.append(Paragraph("Results describe this uploaded dataset only. Test-set performance is not a guarantee of future real-world performance. Correlation is not causation. Random splits may be inappropriate for time-ordered observations.", styles["Normal"]))
    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    output.seek(0)
    return output
