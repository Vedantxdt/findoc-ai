"""
4 sample PDFs banata hai (sab SAMPLE marked, koi real company/client nahi):
  1. annual-report-sample.pdf      — FY 2025-26 revenue/profit table + risk
  2. annual-report-fy25-sample.pdf — FY 2024-25 (compare mode ke liye purana saal;
                                     numbers FY26 report ke previous-year column
                                     se match karte hain)
  3. gst-notice-sample.pdf         — GST demand notice
  4. tds-circular-sample.pdf       — TDS rate circular
Run: python samples/make_samples.py
"""

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib import colors

OUT = Path(__file__).parent
TITLE = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=17, leading=21, spaceAfter=6)
H = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=12.5, leading=16, spaceBefore=12, spaceAfter=5)
BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, leading=15, spaceAfter=7)
SMALL = ParagraphStyle("small", fontName="Helvetica-Oblique", fontSize=9, leading=12, textColor=colors.grey)


def build(filename, story):
    doc = SimpleDocTemplate(str(OUT / filename), pagesize=A4,
                            leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=18 * mm, bottomMargin=18 * mm)
    doc.build(story)
    print("made", filename)


def table(rows):
    t = Table(rows, colWidths=[62 * mm, 38 * mm, 38 * mm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.black),
        ("LINEBELOW", (0, 1), (-1, -2), 0.4, colors.lightgrey),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def annual_report():
    story = [
        Paragraph("SAMPLE DOCUMENT — FOR DEMO ONLY", SMALL),
        Paragraph("Nova Industries Limited", TITLE),
        Paragraph("Annual Report 2025-26 (Extract)", H),
        Paragraph(
            "Nova Industries Limited is a fictional sample company created only for the "
            "FinDoc AI demo. During the financial year 2025-26, the company reported total "
            "revenue of Rs 4,820 crore, compared to Rs 4,105 crore in the previous year. "
            "Revenue growth was driven mainly by the engineering products division, which "
            "contributed 58 percent of total sales. Export revenue increased by 21 percent "
            "year on year as demand recovered in Southeast Asian markets.", BODY),
        Paragraph(
            "The Board of Directors recommends a dividend of Rs 6 per equity share for the "
            "financial year 2025-26. The company employed 12,400 people as of 31 March 2026. "
            "Capital expenditure during the year stood at Rs 410 crore, largely towards the "
            "new Pune manufacturing facility which became operational in January 2026.", BODY),
        PageBreak(),
        Paragraph("Financial Highlights", H),
        table([
            ["Particulars", "FY 2025-26", "FY 2024-25"],
            ["Total revenue (Rs crore)", "4,820", "4,105"],
            ["Operating profit / EBITDA (Rs crore)", "812", "655"],
            ["Net profit after tax (Rs crore)", "486", "372"],
            ["Net profit margin (%)", "10.1", "9.1"],
            ["Total debt (Rs crore)", "1,150", "1,340"],
            ["Cash and bank balance (Rs crore)", "620", "455"],
        ]),
        Spacer(1, 6),
        Paragraph(
            "Net profit after tax rose to Rs 486 crore from Rs 372 crore, an increase of "
            "about 31 percent. The net profit margin improved to 10.1 percent because raw "
            "material costs fell and the product mix shifted towards higher margin exports. "
            "Total debt reduced to Rs 1,150 crore as the company repaid long term loans of "
            "Rs 190 crore during the year.", BODY),
        PageBreak(),
        Paragraph("Risk Factors", H),
        Paragraph(
            "The principal risks facing the company are raw material price volatility, "
            "currency fluctuation and customer concentration. Steel and aluminium together "
            "form 46 percent of total input cost, so a sharp rise in metal prices can "
            "directly reduce operating margins. About 34 percent of revenue is billed in "
            "US dollars, which exposes the company to exchange rate risk.", BODY),
        Paragraph(
            "Customer concentration is another key risk: the top five customers account for "
            "41 percent of total revenue. Loss of any one major customer could materially "
            "affect sales. To reduce this risk, the company added 28 new customers during "
            "the year and plans to expand in the Middle East market in 2026-27. Interest "
            "rate risk is limited because 72 percent of borrowings carry a fixed rate.", BODY),
        Paragraph("SAMPLE DOCUMENT — numbers are fictional, do not use for investment.", SMALL),
    ]
    build("annual-report-sample.pdf", story)


def annual_report_prev():
    """FY 2024-25 report — compare mode me FY 2025-26 se side-by-side rakho."""
    story = [
        Paragraph("SAMPLE DOCUMENT — FOR DEMO ONLY", SMALL),
        Paragraph("Nova Industries Limited", TITLE),
        Paragraph("Annual Report 2024-25 (Extract)", H),
        Paragraph(
            "Nova Industries Limited is a fictional sample company created only for the "
            "FinDoc AI demo. During the financial year 2024-25, the company reported total "
            "revenue of Rs 4,105 crore, compared to Rs 3,640 crore in the previous year. "
            "Revenue growth was led by domestic demand, while export revenue increased by "
            "12 percent year on year. The engineering products division contributed "
            "54 percent of total sales.", BODY),
        Paragraph(
            "The Board of Directors recommends a dividend of Rs 5 per equity share for the "
            "financial year 2024-25. The company employed 11,800 people as of 31 March 2025. "
            "Capital expenditure during the year stood at Rs 355 crore, mainly towards "
            "construction of the new Pune manufacturing facility.", BODY),
        PageBreak(),
        Paragraph("Financial Highlights", H),
        table([
            ["Particulars", "FY 2024-25", "FY 2023-24"],
            ["Total revenue (Rs crore)", "4,105", "3,640"],
            ["Operating profit / EBITDA (Rs crore)", "655", "560"],
            ["Net profit after tax (Rs crore)", "372", "298"],
            ["Net profit margin (%)", "9.1", "8.2"],
            ["Total debt (Rs crore)", "1,340", "1,420"],
            ["Cash and bank balance (Rs crore)", "455", "380"],
        ]),
        Spacer(1, 6),
        Paragraph(
            "Net profit after tax rose to Rs 372 crore from Rs 298 crore, an increase of "
            "about 25 percent. The net profit margin improved to 9.1 percent on better "
            "capacity utilisation, though raw material costs remained high. Total debt "
            "stood at Rs 1,340 crore after repayment of long term loans of Rs 80 crore "
            "during the year.", BODY),
        PageBreak(),
        Paragraph("Risk Factors", H),
        Paragraph(
            "The principal risks facing the company are raw material price volatility, "
            "currency fluctuation and customer concentration. Steel and aluminium together "
            "form 52 percent of total input cost, so a sharp rise in metal prices can "
            "directly reduce operating margins. About 28 percent of revenue is billed in "
            "US dollars, which exposes the company to exchange rate risk.", BODY),
        Paragraph(
            "Customer concentration is another key risk: the top five customers account for "
            "47 percent of total revenue. Loss of any one major customer could materially "
            "affect sales. To reduce this risk, the company added 19 new customers during "
            "the year. Interest rate risk is moderate because 65 percent of borrowings "
            "carry a fixed rate.", BODY),
        Paragraph("SAMPLE DOCUMENT — numbers are fictional, do not use for investment.", SMALL),
    ]
    build("annual-report-fy25-sample.pdf", story)


def gst_notice():
    story = [
        Paragraph("SAMPLE DOCUMENT — FOR DEMO ONLY", SMALL),
        Paragraph("Goods and Services Tax Department", TITLE),
        Paragraph("Show Cause Notice under Section 73 of the CGST Act", H),
        Paragraph(
            "To, M/s Shree Traders (sample taxpayer), GSTIN 27ABCDE1234F1Z5. During scrutiny "
            "of your returns for the period April 2024 to March 2025, it was noticed that "
            "input tax credit of Rs 8,42,600 claimed in GSTR-3B exceeds the credit reflected "
            "in GSTR-2B by Rs 3,17,450. This mismatch indicates excess availment of input tax "
            "credit for the said period.", BODY),
        Paragraph(
            "You are hereby called upon to show cause as to why the excess input tax credit "
            "of Rs 3,17,450 should not be recovered from you along with interest under "
            "Section 50 of the CGST Act and penalty under Section 73(9).", BODY),
        PageBreak(),
        Paragraph("Demand Summary", H),
        table([
            ["Particulars", "Amount (Rs)", "Section"],
            ["Excess ITC to be reversed", "3,17,450", "Section 73"],
            ["Interest payable", "41,280", "Section 50"],
            ["Penalty proposed", "31,745", "Section 73(9)"],
            ["Total demand", "3,90,475", ""],
        ]),
        Spacer(1, 6),
        Paragraph(
            "The total demand raised in this notice is Rs 3,90,475, comprising tax of "
            "Rs 3,17,450, interest of Rs 41,280 and penalty of Rs 31,745. If the tax and "
            "interest are paid within 30 days of issue of this notice, no penalty shall be "
            "payable as per Section 73(8) of the CGST Act.", BODY),
        PageBreak(),
        Paragraph("Reply and Hearing", H),
        Paragraph(
            "Your written reply to this notice must reach the undersigned on or before "
            "15 January 2027. A personal hearing is fixed on 22 January 2027 at 11:00 AM at "
            "the GST Bhavan, Mumbai. If no reply is received by the due date, the case will "
            "be decided ex-parte on the basis of records available with the department.", BODY),
        Paragraph(
            "Documents to be submitted with the reply include purchase register, GSTR-2B "
            "reconciliation statement and proof of payment to suppliers. This is a sample "
            "notice generated for software demonstration and has no legal validity.", BODY),
    ]
    build("gst-notice-sample.pdf", story)


def tds_circular():
    story = [
        Paragraph("SAMPLE DOCUMENT — FOR DEMO ONLY", SMALL),
        Paragraph("Central Board of Direct Taxes", TITLE),
        Paragraph("Circular: Revised TDS Rates for Financial Year 2026-27", H),
        Paragraph(
            "This sample circular summarises the rates at which tax is to be deducted at "
            "source (TDS) during the financial year 2026-27. Every person responsible for "
            "paying specified sums must deduct tax at the rates given in this circular and "
            "deposit the same to the credit of the Central Government within the prescribed "
            "time limit.", BODY),
        Paragraph(
            "Tax deducted at source must be deposited by the 7th day of the following month. "
            "For the month of March, the due date for deposit of TDS is 30 April. Quarterly "
            "TDS statements in Form 24Q and Form 26Q must be filed by 31 July, 31 October, "
            "31 January and 31 May respectively.", BODY),
        PageBreak(),
        Paragraph("Rate Chart", H),
        table([
            ["Nature of payment", "Section", "TDS rate"],
            ["Salary", "192", "Slab rate"],
            ["Interest other than securities", "194A", "10 percent"],
            ["Contractor payments", "194C", "1 percent / 2 percent"],
            ["Commission or brokerage", "194H", "2 percent"],
            ["Rent of building", "194-I", "10 percent"],
            ["Professional fees", "194J", "10 percent"],
            ["Technical services fees", "194J", "2 percent"],
        ]),
        Spacer(1, 6),
        Paragraph(
            "TDS on professional fees under Section 194J is 10 percent, while fees for "
            "technical services attract TDS at 2 percent. Rent of land or building attracts "
            "TDS at 10 percent under Section 194-I, and rent of plant and machinery at "
            "2 percent. Commission or brokerage under Section 194H is subject to TDS at "
            "2 percent with effect from 1 April 2026.", BODY),
        PageBreak(),
        Paragraph("Consequences of Default", H),
        Paragraph(
            "If tax is not deducted or, after deduction, is not deposited, interest under "
            "Section 201(1A) is payable at 1 percent per month for failure to deduct and "
            "1.5 percent per month for failure to deposit after deduction. Late filing of "
            "the quarterly TDS statement attracts a fee of Rs 200 per day under Section "
            "234E, subject to a maximum of the tax deductible amount.", BODY),
        Paragraph(
            "Where the deductee does not furnish PAN, tax must be deducted at the higher "
            "rate of 20 percent under Section 206AA. This circular is a sample document "
            "created for the FinDoc AI demo and must not be relied upon for compliance.", BODY),
    ]
    build("tds-circular-sample.pdf", story)


if __name__ == "__main__":
    annual_report()
    annual_report_prev()
    gst_notice()
    tds_circular()
