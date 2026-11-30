import os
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
        
        # Running header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 750, "DRUNKEN GLASS — US Cross-Border E-Commerce Playbook")
            self.setStrokeColor(colors.HexColor("#E2E8F0"))
            self.setLineWidth(0.75)
            self.line(54, 744, 558, 744)

        # Running footer
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 36, page_str)
        self.drawString(54, 36, "CONFIDENTIAL · OPERATING SYSTEM ARCHITECTURE")
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.75)
        self.line(54, 48, 558, 48)
        self.restoreState()

def build_pdf(filename="Drunken_Glass_US_CrossBorder_Mastery_Playbook.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom styles
    primary_color = colors.HexColor("#1A365D")   # Deep navy
    secondary_color = colors.HexColor("#2B6CB0") # Brand blue
    dark_text = colors.HexColor("#2D3748")       # Slate
    muted_text = colors.HexColor("#718096")      # Light gray text
    card_bg = colors.HexColor("#F7FAFC")         # Paper background
    accent_green = colors.HexColor("#276749")    # Forest green
    accent_red = colors.HexColor("#C53030")      # Warning red

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=primary_color,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=secondary_color,
        spaceAfter=14
    )

    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=primary_color,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=secondary_color,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=dark_text,
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'DocBullet',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13.5,
        textColor=dark_text,
        leftIndent=14,
        spaceAfter=4
    )

    callout_style = ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13.5,
        textColor=dark_text
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11,
        textColor=colors.white,
        alignment=0
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=dark_text
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11.5,
        textColor=primary_color
    )

    story = []

    # Title & Metadata Header Block
    story.append(Paragraph("DRUNKEN GLASS (US CROSS-BORDER LAUNCH)", title_style))
    story.append(Paragraph("Founder's Strategic Blueprint: 1-Click Checkouts, Payment Gateways (The Truth on Skydo/Stripe), & Glassware Shipping", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=primary_color, spaceAfter=14))

    # Executive Overview
    story.append(Paragraph("Executive Briefing", h1_style))
    story.append(Paragraph(
        "Selling handcrafted Indian borosilicate glassware to US consumers represents an exceptional high-margin opportunity: "
        "production costs in Agra are Rs. 300–500 ($4–$6), while US market willingness-to-pay ranges from <b>$34 to $48 per coupe</b> "
        "(a 6x–8x gross multiple). However, cross-border success depends on three foundational pillars: frictionless 1-click checkout, "
        "a zero-decline payment gateway architecture, and zero-breakage international logistics.",
        body_style
    ))
    story.append(Spacer(1, 8))

    # Section 1: 1-Click Checkout in the US (GoKwik vs US Ecosystem)
    story.append(Paragraph("1. US 1-Click Checkout: The American Equivalent of GoKwik & Shopflo", h1_style))
    story.append(Paragraph(
        "In India, apps like GoKwik, Fastrr, and Shopflo dominate because India is a <b>Cash-on-Delivery (COD) and phone-number driven market</b> "
        "where 80% of buyers lack credit cards. They verify phone numbers with an SMS OTP and autofill the saved Indian delivery address.",
        body_style
    ))
    story.append(Paragraph(
        "In the United States, <b>COD DOES NOT EXIST (0% usage)</b>. The US is a <b>Credit Card and Mobile Biometric (FaceID/Fingerprint)</b> ecosystem. "
        "US buyers demand seamless, instant payment without typing 16-digit card numbers or billing addresses.",
        body_style
    ))

    # Table 1: Checkout Comparison
    t1_data = [
        [
            Paragraph("System / App", table_header_style),
            Paragraph("Market Share & Reach", table_header_style),
            Paragraph("How It Works in the US", table_header_style),
            Paragraph("Conversion Impact", table_header_style)
        ],
        [
            Paragraph("<b>Shop Pay</b><br/>(Shopify Native)", table_cell_style),
            Paragraph("<b>#1 in US</b><br/>150M+ active US shoppers", table_cell_style),
            Paragraph("Pre-saves card, billing, and address across all Shopify stores. Automatically detects buyer email/device and triggers a 1-tap SMS code or FaceID.", table_cell_style),
            Paragraph("<b>+50% faster checkout</b><br/><b>4x higher conversion</b> than guest checkout.", table_cell_style)
        ],
        [
            Paragraph("<b>Apple Pay</b><br/>(iOS Native)", table_cell_style),
            Paragraph("<b>~60% of US mobile</b> shoppers use iPhones", table_cell_style),
            Paragraph("Direct on-page button on PDP and Cart Drawer. Double-click side button + FaceID instantly sends shipping address and charges Apple Card/Visa.", table_cell_style),
            Paragraph("<b>4-second checkout.</b> Near 100% completion rate for mobile traffic.", table_cell_style)
        ],
        [
            Paragraph("<b>Google Pay</b><br/>(Android / Chrome)", table_cell_style),
            Paragraph("<b>~35% of US mobile</b> shoppers", table_cell_style),
            Paragraph("Autofills saved addresses and cards linked to Google Account across Chrome and Android devices.", table_cell_style),
            Paragraph("Critical for desktop Chrome and Android users.", table_cell_style)
        ],
        [
            Paragraph("<b>PayPal One-Touch</b>", table_cell_style),
            Paragraph("<b>25%–30% of US buyers</b>", table_cell_style),
            Paragraph("US buyers who see an unknown international brand often refuse to type cards and choose PayPal for 100% Buyer Protection.", table_cell_style),
            Paragraph("Mandatory safety net for first-time cross-border buyers.", table_cell_style)
        ],
        [
            Paragraph("<b>Bolt / Link by Stripe</b>", table_cell_style),
            Paragraph("US standalone 1-click network", table_cell_style),
            Paragraph("Bolt is the direct equivalent of GoKwik for custom non-Shopify sites. Link is Stripe's saved card autofill service.", table_cell_style),
            Paragraph("On Shopify, Shop Pay is vastly superior to Bolt.", table_cell_style)
        ]
    ]

    t1 = Table(t1_data, colWidths=[90, 100, 190, 124])
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), primary_color),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, card_bg]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
    ]))
    story.append(t1)
    story.append(Spacer(1, 10))

    # Section 2: Payment Gateways - The Truth About Skydo
    story.append(Paragraph("2. Payment Gateways: The Truth About Skydo, Stripe, and Shopify Payments", h1_style))
    story.append(Paragraph(
        "<b>Critical Misconception: Skydo is NOT a Customer-Facing Payment Gateway!</b><br/>"
        "You cannot install Skydo on your Shopify checkout for a customer in New York to enter their credit card. "
        "Skydo is a <b>B2B Cross-Border Virtual Bank Account and FX Remittance Service</b> (similar to Wise Business or Payoneer). "
        "It provides you with a US Virtual Checking Account (Routing Number + Account Number) to collect payouts in USD and transfer them "
        "to your Indian Current Account (HDFC/ICICI) at wholesale forex rates with automated Foreign Inward Remittance Advice (FIRA).",
        body_style
    ))
    story.append(Spacer(1, 4))

    # Architecture Box
    flow_box = [
        [
            Paragraph("<b>HOW THE US CROSS-BORDER PAYMENT PIPELINE ACTUALLY WORKS:</b><br/><br/>"
                      "<b>Step 1 (Customer Checkout):</b> US Customer pays on Drunken Glass via <b>Shop Pay, Apple Pay, or Credit Card</b>.<br/>"
                      "<b>Step 2 (Payment Gateway):</b> Handled by <b>Shopify Payments</b> (or Stripe / PayPal). Funds collected in USD.<br/>"
                      "<b>Step 3 (Payout Destination):</b> Gateway deposits USD payouts into your US Bank Account (<b>Mercury Bank</b> or <b>Skydo Virtual US Account</b>).<br/>"
                      "<b>Step 4 (Remittance to India):</b> Skydo transfers USD to your Indian Current Account with <b>instant digital FIRA</b> (RBI/GST compliant) at just $19–$29 flat fee or 0.4% markup (saving 2–3% compared to Indian banks).", callout_style)
        ]
    ]
    t_flow = Table(flow_box, colWidths=[504])
    t_flow.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), card_bg),
        ('BOX', (0, 0), (-1, -1), 1.5, secondary_color),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(t_flow)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Which Gateway Should You Use to Collect Payments?", h2_style))
    story.append(Paragraph(
        "<b>Option A (The Gold Standard): US Single-Member LLC + Shopify Payments</b><br/>"
        "• <b>How it works:</b> Form a US LLC in Wyoming or Delaware (takes 3–5 days via Doola, Firstbase, or Stripe Atlas; cost ~$250–$400). You receive a US Employer Identification Number (EIN) and open a US Business Bank Account (Mercury Bank or Relay).<br/>"
        "• <b>Why it is the best:</b> It unlocks <b>Shopify Payments</b> directly inside your store. This activates <b>Shop Pay, Apple Pay, Google Pay</b> natively with zero third-party transaction penalties (saving 2% Shopify tax) and 99% card authorization rate.<br/>"
        "• <b>Skydo's Role:</b> You link Skydo to your US Mercury account or Stripe account to remit your profit to your Indian HDFC/ICICI account with automated FIRA.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Option B (Operating 100% from India Today without US LLC):</b><br/>"
        "• <b>PayPal India (Business Account):</b> Enable PayPal Express Checkout on Shopify. US buyers love PayPal. Requires Indian GST + IEC.<br/>"
        "• <b>Razorpay / Cashfree International:</b> Can accept international cards, but US domestic cards face high decline rates (30%–40% fraud drops due to Indian 3D-Secure protocols).<br/>"
        "• <b>Recommendation:</b> If launching immediately, use <b>PayPal Business + Stripe India (if available)</b>; for serious scaling, form the <b>Wyoming LLC</b> within 30 days.",
        body_style
    ))

    story.append(PageBreak())

    # Section 3: Shipping & Logistics
    story.append(Paragraph("3. Cross-Border Glassware Logistics: ShipGlobal vs Shipmozo vs 3PL", h1_style))
    story.append(Paragraph(
        "Glassware logistics has zero tolerance for poor shipping: if a cocktail coupe arrives shattered, you lose the product cost, the shipping cost, "
        "and get a chargeback that damages your merchant account. Let's compare the options:",
        body_style
    ))

    t2_data = [
        [
            Paragraph("Logistics Provider", table_header_style),
            Paragraph("Service Type", table_header_style),
            Paragraph("Transit Time", table_header_style),
            Paragraph("Cost (per 1kg)", table_header_style),
            Paragraph("Evaluation for US Glassware", table_header_style)
        ],
        [
            Paragraph("<b>Shipmozo</b>", table_cell_bold),
            Paragraph("Domestic India Aggregator (Delhivery, Bluedart)", table_cell_style),
            Paragraph("N/A", table_cell_style),
            Paragraph("N/A", table_cell_style),
            Paragraph("<b>Not Recommended for US:</b> Shipmozo is built for pan-India domestic COD. It does not provide end-to-end US customs DDP clearance.", table_cell_style)
        ],
        [
            Paragraph("<b>ShipGlobal.in</b>", table_cell_bold),
            Paragraph("India-to-US Cross-Border D2C Specialist", table_cell_style),
            Paragraph("6–9 Business Days", table_cell_style),
            Paragraph("Rs. 950 – 1,400<br/>($11 – $16)", table_cell_style),
            Paragraph("<b>Best Direct-from-India Option:</b> Picks up from Agra/Delhi, airfreights to US, clears Section 321 customs (duty-free under $800), and hands to USPS for domestic delivery with live tracking.", table_cell_style)
        ],
        [
            Paragraph("<b>DHL Express / FedEx</b>", table_cell_bold),
            Paragraph("Premium International Express Courier", table_cell_style),
            Paragraph("3–4 Business Days", table_cell_style),
            Paragraph("Rs. 2,200 – 3,200<br/>($26 – $38)", table_cell_style),
            Paragraph("<b>Best for B2B & Cartons:</b> Extremely safe and fast, but too expensive for single $36–$38 glasses. Use for $120+ cartons and wholesale.", table_cell_style)
        ],
        [
            Paragraph("<b>US 3PL Fulfillment</b><br/>(ShipBob / Red Stag)", table_cell_bold),
            Paragraph("Domestic US Warehousing & 2-Day Delivery", table_cell_style),
            Paragraph("<b>1–2 Business Days</b>", table_cell_style),
            Paragraph("<b>$5 – $8</b> per order<br/>(domestic USPS)", table_cell_style),
            Paragraph("<b>The Ultimate Endgame:</b> Ship 500–1,000 units by pallet to US warehouse. Cuts unit shipping cost to $6, eliminates air turbulence breakage, and gives 2-day delivery.", table_cell_style)
        ]
    ]

    t2 = Table(t2_data, colWidths=[95, 105, 80, 85, 139])
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), primary_color),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, card_bg]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
    ]))
    story.append(t2)
    story.append(Spacer(1, 10))

    # Section 4: Glassware Packaging Protocol
    story.append(Paragraph("4. Glassware Transit Packaging: The 4-Foot Drop-Test Protocol", h1_style))
    story.append(Paragraph(
        "Standard bubble wrap inside a cardboard box will result in a <b>20%–30% breakage rate</b> on international air routes due to conveyor belt drops and cargo pressure. "
        "To guarantee zero breakage, Drunken Glass must mandate the following packaging spec at the Agra furnace:",
        body_style
    ))
    story.append(Paragraph("• <b>Precision Molded EPE Foam Casing:</b> Every stem glass (especially banana-stem coupes) must sit in a custom-cut high-density Expanded Polyethylene (EPE) foam cavity with at least 1.5 inches of foam protecting every side.", bullet_style))
    story.append(Paragraph("• <b>Stem & Rim Structural Support:</b> The fragile junction where the banana stem joins the bowl must be fully immobilized so shock waves cannot snap the glass.", bullet_style))
    story.append(Paragraph("• <b>5-Ply Corrugated Outer Box (200 lb Burst Test):</b> Rigid, moisture-resistant master cartons.", bullet_style))
    story.append(Paragraph("• <b>Mandatory 4-Foot Drop Test:</b> Before shipping any batch, drop the fully packed box from 4 feet onto hard concrete across all 6 faces and 4 corners. If the coupe survives, it will survive international flight handling.", bullet_style))
    story.append(Paragraph("• <b>US Section 321 Customs Compliance:</b> Keep individual D2C orders under $800 to enjoy 100% duty-free and tariff-free entry into the US.", bullet_style))
    story.append(Spacer(1, 8))

    # Section 5: Step-by-Step Action Roadmap
    story.append(Paragraph("5. Founder's Execution Roadmap for US Launch", h1_style))

    roadmap_data = [
        [Paragraph("Phase", table_header_style), Paragraph("Action Items", table_header_style), Paragraph("Timeline", table_header_style)],
        [
            Paragraph("<b>Phase 1: Immediate</b><br/>(Storefront & Legal)", table_cell_bold),
            Paragraph("1. Enable United States Market in Shopify Settings (Base Currency: USD $).<br/>"
                      "2. Publish standard US Refund, Shipping, and Terms policies to eliminate 404s.<br/>"
                      "3. Connect PayPal Business India and test live $1 checkout.<br/>"
                      "4. Verify Schema.org Product JSON-LD rich snippet on Google Rich Results Test.", table_cell_style),
            Paragraph("<b>48 Hours</b>", table_cell_style)
        ],
        [
            Paragraph("<b>Phase 2: Logistics</b><br/>(ShipGlobal Integration)", table_cell_bold),
            Paragraph("1. Create account on ShipGlobal.in and link Shopify store via API.<br/>"
                      "2. Produce 50 units of custom EPE foam packaging for hero SKUs.<br/>"
                      "3. Execute 4-foot drop test on sample boxes.<br/>"
                      "4. Configure live USPS tracking notifications in Shopify.", table_cell_style),
            Paragraph("<b>Week 1</b>", table_cell_style)
        ],
        [
            Paragraph("<b>Phase 3: Scaling</b><br/>(US LLC & Shop Pay)", table_cell_bold),
            Paragraph("1. Form Wyoming Single-Member LLC via Doola or Firstbase.<br/>"
                      "2. Open US Mercury Bank account and obtain EIN.<br/>"
                      "3. Activate Shopify Payments to unlock native <b>Shop Pay & Apple Pay</b>.<br/>"
                      "4. Link Skydo to remit USD profits into Indian Current Account with automated FIRA.", table_cell_style),
            Paragraph("<b>Week 2–3</b>", table_cell_style)
        ]
    ]

    t_road = Table(roadmap_data, colWidths=[100, 324, 80])
    t_road.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), primary_color),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, card_bg]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
    ]))
    story.append(t_road)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF successfully built: {filename}")

if __name__ == '__main__':
    build_pdf()
