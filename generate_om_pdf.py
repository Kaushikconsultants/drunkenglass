import os
import shutil
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#718096"))
        
        # Header (Pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 750, "OM INTERNATIONAL · DRUNKEN GLASS — US Cross-Border Launch Blueprint")
            self.setStrokeColor(colors.HexColor("#E2E8F0"))
            self.setLineWidth(0.75)
            self.line(54, 744, 558, 744)

        # Footer
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 36, page_str)
        self.drawString(54, 36, "OM INTERNATIONAL LEGAL & OPERATIONAL BLUEPRINT · CONFIDENTIAL")
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.75)
        self.line(54, 48, 558, 48)
        self.restoreState()

def build_pdf(filename="Drunken_Glass_US_Launch_Blueprint_Om_International.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    primary_color = colors.HexColor("#1A365D")   # Deep navy
    secondary_color = colors.HexColor("#2B6CB0") # Brand blue
    dark_text = colors.HexColor("#2D3748")       # Slate
    muted_text = colors.HexColor("#718096")      # Light gray text
    card_bg = colors.HexColor("#F7FAFC")         # Paper background
    accent_green = colors.HexColor("#276749")    # Forest green
    accent_red = colors.HexColor("#C53030")      # Warning red
    gold_color = colors.HexColor("#D69E2E")      # Gold / amber

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=primary_color,
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=15,
        textColor=secondary_color,
        spaceAfter=12
    )

    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=primary_color,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=secondary_color,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13.5,
        textColor=dark_text,
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'DocBullet',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=13,
        textColor=dark_text,
        leftIndent=12,
        spaceAfter=3
    )

    callout_style = ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12.5,
        textColor=dark_text
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=dark_text
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=11,
        textColor=primary_color
    )

    story = []

    # Title Banner
    story.append(Paragraph("OM INTERNATIONAL — DRUNKEN GLASS", title_style))
    story.append(Paragraph("US Cross-Border E-Commerce Launch Blueprint: Zero-LLC & Zero-3PL Model via PayPal India & ShipGlobal", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=primary_color, spaceAfter=12))

    # Executive Summary Box
    summary_box = [
        [
            Paragraph("<b>FOUNDER BRIEFING: OPERATING 100% FROM INDIA UNDER OM INTERNATIONAL</b><br/>"
                      "• <b>Legal Entity:</b> OM INTERNATIONAL (India Registered Entity).<br/>"
                      "• <b>Brand Asset:</b> DRUNKEN GLASS (Registered Trademark owned by Om International).<br/>"
                      "• <b>Operating Model:</b> 100% Direct-from-India Cross-Border D2C (No US LLC formation, No US 3PL required).<br/>"
                      "• <b>Payment Gateway:</b> PayPal India Business Account (USD Checkout with instant guest credit card option).<br/>"
                      "• <b>Shipping Partner:</b> ShipGlobal.in (Agra/Delhi pickup → Airfreight → US Customs Section 321 → USPS 6–9 days).<br/>"
                      "• <b>Tax Advantage:</b> 0% Export GST under Letter of Undertaking (LUT) with automated FIRA remittance.", callout_style)
        ]
    ]
    t_sum = Table(summary_box, colWidths=[504])
    t_sum.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), card_bg),
        ('BOX', (0, 0), (-1, -1), 1.5, secondary_color),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(t_sum)
    story.append(Spacer(1, 8))

    # Section 1: Will PayPal Work Well?
    story.append(Paragraph("1. Will PayPal Work Well for the US? (The Honest Truth & Strategy)", h1_style))
    story.append(Paragraph(
        "<b>YES, PayPal India will work remarkably well for launching in the US.</b> In fact, for a brand new international D2C storefront, "
        "having PayPal is often a <b>higher conversion asset than a standard credit card form</b>. Here is why:",
        body_style
    ))
    story.append(Paragraph("• <b>High US Buyer Trust:</b> When American consumers see an advertisement for an unfamiliar brand, over <b>25% to 35%</b> will deliberately choose PayPal because PayPal provides 180-day Buyer Protection. It eliminates their fear of fraud.", bullet_style))
    story.append(Paragraph("• <b>Guest Credit Card Checkout (No PayPal Account Needed):</b> US shoppers DO NOT need to sign in to PayPal. When they click PayPal Express on Drunken Glass, a popup gives them the option to simply click <i>'Pay with Debit or Credit Card'</i> as a guest.", bullet_style))
    story.append(Paragraph("• <b>High Card Authorization Rate (>95%):</b> Unlike Indian gateways (Razorpay/Cashfree) which trigger Indian 3D-Secure OTPs and decline 40% of US domestic credit cards, PayPal processes US cards through its US merchant network seamlessly.", bullet_style))
    story.append(Paragraph("• <b>Direct Auto-Settlement to Indian Account:</b> PayPal automatically converts incoming USD payments to INR and deposits them into Om International's Indian Current Account (HDFC/ICICI) within 24 to 48 hours.", bullet_style))
    story.append(Paragraph("• <b>Automated Digital FIRA (Monthly):</b> PayPal India generates automated Foreign Inward Remittance Advice (FIRA) certificates monthly, giving your Chartered Accountant 100% clean documentation for RBI/GST export compliance.", bullet_style))
    story.append(Spacer(1, 6))

    # Warning Box: Avoiding Holds
    hold_box = [
        [
            Paragraph("<b>CRITICAL ACTION TO PREVENT PAYPAL 21-DAY PAYMENT HOLDS:</b><br/>"
                      "New PayPal merchant accounts are subject to a rolling 21-day reserve <b>UNLESS</b> you provide valid proof of shipment. "
                      "<b>The Solution:</b> Install the <b>Synctrack</b> or <b>TrackiPal</b> app on Shopify ($5/month). The moment ShipGlobal generates "
                      "the USPS tracking number in Shopify, it automatically syncs into PayPal's backend. Once USPS marks the package 'In-Transit' "
                      "or 'Delivered', PayPal unlocks your funds immediately!", callout_style)
        ]
    ]
    t_hold = Table(hold_box, colWidths=[504])
    t_hold.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FFF5F5")),
        ('BOX', (0, 0), (-1, -1), 1.5, accent_red),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(t_hold)
    story.append(Spacer(1, 8))

    # Section 2: Mapping Trademark to Om International
    story.append(Paragraph("2. Legal Mapping: Om International vs Drunken Glass Trademark", h1_style))
    story.append(Paragraph(
        "Because <b>Drunken Glass</b> is already a registered Trademark under <b>Om International</b>, you have an airtight legal advantage. "
        "Here is exactly how to configure your business identity across payment gateways to prevent customer confusion and chargebacks:",
        body_style
    ))
    story.append(Paragraph("• <b>Legal Entity Name (Backend):</b> Set to <b>OM INTERNATIONAL</b> (must match Company PAN, GST, and Current Bank Account).", bullet_style))
    story.append(Paragraph("• <b>Customer Service Business Name / DBA (Frontend):</b> Set to <b>DRUNKEN GLASS</b> in PayPal Business Settings.", bullet_style))
    story.append(Paragraph("• <b>Credit Card Statement Descriptor:</b> Configure the descriptor as <code>PAYPAL * DRUNKEN GLASS</code>. When the US customer checks their Chase or Amex statement, they will immediately recognize the purchase and will not file an accidental fraud dispute.", bullet_style))
    story.append(Spacer(1, 6))

    story.append(PageBreak())

    # Section 3: Master Document Checklist
    story.append(Paragraph("3. Master Document Checklist: Everything Required to Go Live", h1_style))
    story.append(Paragraph(
        "To get your PayPal India Business Account approved and activate ShipGlobal.in for cross-border export from India, gather the following documents:",
        body_style
    ))

    doc_table_data = [
        [
            Paragraph("Category", table_header_style),
            Paragraph("Document Name", table_header_style),
            Paragraph("Purpose & Issuing Authority", table_header_style),
            Paragraph("Status & Action Needed", table_header_style)
        ],
        [
            Paragraph("<b>Entity Proof</b>", table_cell_bold),
            Paragraph("Om International PAN Card", table_cell_style),
            Paragraph("Company / Entity Permanent Account Number (Income Tax Dept)", table_cell_style),
            Paragraph("Ready (Match with bank)", table_cell_style)
        ],
        [
            Paragraph("<b>Entity Proof</b>", table_cell_bold),
            Paragraph("GST Certificate<br/>(Form GST REG-06)", table_cell_style),
            Paragraph("Proves registered Indian business address and legal constitution", table_cell_style),
            Paragraph("Ready (Om International)", table_cell_style)
        ],
        [
            Paragraph("<b>Brand Proof</b>", table_cell_bold),
            Paragraph("Trademark Registration Certificate", table_cell_style),
            Paragraph("Trademark Certificate for 'DRUNKEN GLASS' (Class 21 - Glassware) under Om International", table_cell_style),
            Paragraph("Ready (Upload to PayPal for brand verification)", table_cell_style)
        ],
        [
            Paragraph("<b>Export License</b>", table_cell_bold),
            Paragraph("Import Export Code (IEC)", table_cell_style),
            Paragraph("Mandatory 10-digit code issued by DGFT (Directorate General of Foreign Trade) for foreign remittance", table_cell_style),
            Paragraph("Takes 24 hours online on dgft.gov.in (₹500 fee)", table_cell_style)
        ],
        [
            Paragraph("<b>Tax Exemption</b>", table_cell_bold),
            Paragraph("GST Letter of Undertaking (LUT)", table_cell_style),
            Paragraph("Form GST RFD-11 on gst.gov.in. Allows Om International to <b>export at 0% GST</b> without paying IGST upfront.", table_cell_style),
            Paragraph("<b>100% Free</b> (Filed online in 5 minutes by your CA)", table_cell_style)
        ],
        [
            Paragraph("<b>Customs Clearance</b>", table_cell_bold),
            Paragraph("Authorized Dealer (AD) Code", table_cell_style),
            Paragraph("14-digit code issued by your Current Account bank (HDFC/ICICI) registered with ICEGATE for export clearance.", table_cell_style),
            Paragraph("Request from bank branch (Takes 2–3 days)", table_cell_style)
        ],
        [
            Paragraph("<b>Banking Proof</b>", table_cell_bold),
            Paragraph("Cancelled Cheque / Bank Statement", table_cell_style),
            Paragraph("Current Account of Om International (Must show Name, Account #, IFSC, and Bank Seal)", table_cell_style),
            Paragraph("Ready (For PayPal & ShipGlobal KYC)", table_cell_style)
        ],
        [
            Paragraph("<b>Signatory KYC</b>", table_cell_bold),
            Paragraph("Director / Owner PAN & Aadhaar", table_cell_style),
            Paragraph("Authorized signatory identity and address verification", table_cell_style),
            Paragraph("Ready", table_cell_style)
        ],
        [
            Paragraph("<b>FEMA Code</b>", table_cell_bold),
            Paragraph("PayPal Purpose Code: <b>P0103</b>", table_cell_style),
            Paragraph("RBI Purpose Code for 'Export of goods (Normal export through courier/post)'.", table_cell_style),
            Paragraph("Select <b>P0103</b> inside PayPal settings during onboarding", table_cell_style)
        ]
    ]

    t_doc = Table(doc_table_data, colWidths=[80, 115, 175, 134])
    t_doc.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), primary_color),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, card_bg]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
    ]))
    story.append(t_doc)
    story.append(Spacer(1, 10))

    # Section 4: Shipping via ShipGlobal.in
    story.append(Paragraph("4. Logistics Architecture: ShipGlobal.in Direct-from-India Setup", h1_style))
    story.append(Paragraph(
        "Without a US 3PL, you will fulfill every order directly from your Agra furnace / Delhi fulfillment hub using <b>ShipGlobal.in</b>. "
        "Here is the operational process:",
        body_style
    ))
    story.append(Paragraph("1. <b>Shopify Order Received:</b> Customer buys on Drunken Glass in USD. Order details flow into Shopify.", bullet_style))
    story.append(Paragraph("2. <b>Auto-Label Generation via ShipGlobal API:</b> ShipGlobal's Shopify app generates a combined Commercial Invoice + Shipping Label + <b>USPS Domestic Tracking Barcode</b>.", bullet_style))
    story.append(Paragraph("3. <b>Doorstep Pickup:</b> ShipGlobal picks up the packaged box from your Agra/Delhi location.", bullet_style))
    story.append(Paragraph("4. <b>Airfreight & Section 321 Clearance:</b> Flys directly to New York (JFK) or Chicago (ORD). Clears US Customs electronically under Section 321 (100% duty-free for orders under $800).", bullet_style))
    story.append(Paragraph("5. <b>USPS Last-Mile Delivery:</b> Injected into the USPS Priority / Ground Advantage network. Customer receives the package in <b>6 to 9 business days</b> with complete tracking updates.", bullet_style))
    story.append(Paragraph("6. <b>Shipping Cost Economics:</b> Approximately ₹950 – ₹1,350 ($11 – $16) per 1kg packaged box. Since our minimum price is $36–$38 and average order value is $75+, shipping is completely covered by product margin.", bullet_style))
    story.append(Spacer(1, 8))

    # Section 5: Step-by-Step 72-Hour Go-Live Action Plan
    story.append(Paragraph("5. 72-Hour Launch Action Checklist for the Founder", h1_style))

    plan_data = [
        [Paragraph("Step", table_header_style), Paragraph("Action Required", table_header_style), Paragraph("Responsible & Time", table_header_style)],
        [
            Paragraph("<b>Step 1</b>", table_cell_bold),
            Paragraph("<b>Create PayPal India Business Account:</b><br/>Sign up at paypal.com/in/business. Select 'Om International', enter Company PAN, GST, and Bank Account. Set Purpose Code to <b>P0103</b>.", table_cell_style),
            Paragraph("Founder · 20 Mins", table_cell_style)
        ],
        [
            Paragraph("<b>Step 2</b>", table_cell_bold),
            Paragraph("<b>Configure Brand DBA Descriptor:</b><br/>In PayPal Account Settings → Business Information, set Business Display Name and Statement Descriptor to <b>DRUNKEN GLASS</b>.", table_cell_style),
            Paragraph("Founder · 5 Mins", table_cell_style)
        ],
        [
            Paragraph("<b>Step 3</b>", table_cell_bold),
            Paragraph("<b>Connect PayPal to Shopify:</b><br/>Shopify Admin → Settings → Payments → Choose PayPal → Log in to authenticate. PayPal Express Checkout will appear live on PDP and Bag Drawer.", table_cell_style),
            Paragraph("Developer / Founder · 10 Mins", table_cell_style)
        ],
        [
            Paragraph("<b>Step 4</b>", table_cell_bold),
            Paragraph("<b>File GST LUT (Letter of Undertaking):</b><br/>Ask your CA to file Form GST RFD-11 on the GST portal for Om International. This ensures 0% export GST on all US orders.", table_cell_style),
            Paragraph("CA · 15 Mins (Free)", table_cell_style)
        ],
        [
            Paragraph("<b>Step 5</b>", table_cell_bold),
            Paragraph("<b>Register with ShipGlobal.in:</b><br/>Submit Om International PAN, GST, IEC, and Cancelled Cheque. Connect the ShipGlobal Shopify app.", table_cell_style),
            Paragraph("Founder · 24 Hours", table_cell_style)
        ],
        [
            Paragraph("<b>Step 6</b>", table_cell_bold),
            Paragraph("<b>Install Synctrack / TrackiPal:</b><br/>Install app on Shopify to automatically sync USPS tracking numbers into PayPal backend to prevent rolling reserves.", table_cell_style),
            Paragraph("Developer · 10 Mins", table_cell_style)
        ]
    ]

    t_plan = Table(plan_data, colWidths=[65, 335, 104])
    t_plan.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), primary_color),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, card_bg]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
    ]))
    story.append(t_plan)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Blueprint PDF built: {filename}")

if __name__ == '__main__':
    build_pdf()
