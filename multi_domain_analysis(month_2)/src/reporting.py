"""Generate a repeatable PDF report from analysis results."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, PageBreak)
from reportlab.lib.units import cm

NAVY = colors.HexColor('#18354A')
TEAL = colors.HexColor('#087F8C')
GRAY = colors.HexColor('#526779')


def generate_report(path, df, audit, results, test, charts, insights, recommendations):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='TitleNew', fontName='Helvetica-Bold', fontSize=25,
                              leading=29, textColor=NAVY, spaceAfter=12))
    styles.add(ParagraphStyle(name='SectionNew', fontName='Helvetica-Bold', fontSize=16,
                              leading=20, spaceBefore=10, spaceAfter=8, textColor=NAVY))
    styles.add(ParagraphStyle(name='BodyNew', fontSize=10.5, leading=15,
                              spaceAfter=7, textColor=NAVY))
    styles.add(ParagraphStyle(name='SmallNew', fontSize=9, leading=12,
                              textColor=GRAY, spaceAfter=6))
    story = []

    def para(text, style='BodyNew'):
        story.append(Paragraph(escape(str(text)), styles[style]))

    def heading(text):
        para(text, 'SectionNew')

    def table(rows, widths):
        t = Table(rows, colWidths=widths, repeatRows=1, hAlign='LEFT')
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), NAVY),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#EFF5F7'), colors.white]),
            ('TEXTCOLOR', (0, 1), (-1, -1), NAVY),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(t)
        story.append(Spacer(1, 8))

    def chart(key, caption, height=6.3*cm):
        img = Image(str(charts[key]))
        img._restrictSize(17.1*cm, height)
        story.append(img)
        para(caption, 'SmallNew')

    start, end = df['Date'].min(), df['Date'].max()
    total = df['Total'].sum()
    n = len(df)
    flags = int(audit['Conditional reconciliation flags'])
    para('RETAIL ANALYTICS  |  PROJECT 01', 'SmallNew')
    para('Supermarket Sales Analysis', 'TitleNew')
    para(f'Executive report  |  {start:%d %b %Y} to {end:%d %b %Y}', 'SmallNew')
    heading('Executive summary')
    para('This analysis explores the supplied transaction data to identify spending patterns, leading product lines, and differences between customer groups. Figures are descriptive and do not establish causal effects.')
    table([['Recorded transaction total', 'Transactions', 'Mean transaction'],
           [f'{total:,.2f}', f'{n:,}', f'{total/n:,.2f}'],
           ['Units sold', 'Median transaction', 'Mean rating'],
           [f"{df['Quantity'].sum():,}", f"{df['Total'].median():,.2f}", f"{df['Rating'].mean():.2f}/10"]], [5.8*cm,5.3*cm,5.8*cm])
    para('Amounts are in dataset units; no currency is specified.', 'SmallNew')
    heading('Key findings')
    for item in insights:
        para('• ' + item)
    heading('Data quality and interpretation')
    para(f"{int(audit['Rows excluded']):,} rows were excluded by hard validation rules. {flags:,} of {n:,} accepted rows ({flags/n:.2%}) differ from Unit_Price × Quantity + Tax by more than 0.01. This formula is a conditional assumption, not a verified accounting rule. Original Total values have been retained and labelled recorded amounts. Do not use them for financial reconciliation without source confirmation.")
    para('Source: instructor-supplied supermarket_sales.csv. The raw CSV is preserved. No individual customer ID, currency field, costs, discounts or promotion history are provided.', 'SmallNew')

    story.append(PageBreak())
    para('Sales patterns and product mix', 'TitleNew')
    chart('monthly', 'Figure 1. Recorded transaction totals by calendar month. Month length and transaction volume vary.', 6.2*cm)
    chart('products', 'Figure 2. Product-line totals; individual SKUs are not available.', 6.7*cm)
    heading('Product line ranking')
    product = results['products'].sort_values('Recorded_Total', ascending=False)
    table([['Product line', 'Recorded total', 'Units']] +
          [[str(name), f"{row.Recorded_Total:,.2f}", f"{int(row.Units):,}"] for name,row in product.iterrows()],
          [7*cm,5.7*cm,4.2*cm])
    para('Volume and recorded value measure different things; neither establishes profitability.', 'SmallNew')

    story.append(PageBreak())
    para('Customers and operating patterns', 'TitleNew')
    chart('hourly', 'Figure 3. Recorded amounts by transaction hour; compare volume before changing staffing.', 6.7*cm)
    chart('membership', 'Figure 4. Transaction values by membership status (not spend per person).', 6.3*cm)
    heading('Statistical assessment')
    para(f"Welch's two-sided t-test compares member and normal transactions. Members (n={test['member_n']:,}) averaged {test['member_mean']:.2f}; normal transactions (n={test['normal_n']:,}) averaged {test['normal_mean']:.2f}. Difference: {test['difference']:.2f}; 95% CI [{test['ci_low']:.2f}, {test['ci_high']:.2f}]; p={test['p']:.4f}. {'Reject' if test['p'] < .05 else 'Fail to reject'} the equal-mean null at alpha=0.05. This test assumes independent observations; repeat customers cannot be identified.")
    rating_corr = df['Total'].corr(df['Rating'])
    para(f"The Pearson correlation between recorded Total and Rating is {rating_corr:.3f}. It describes linear association only; weak association is not proof of no relationship.")

    story.append(PageBreak())
    para('Recommendations and next steps', 'TitleNew')
    heading('Actions to test')
    for item in recommendations:
        para('• ' + item)
    heading('Quality limitations')
    para('The data does not document how Total or Tax was calculated, whether records are real or simulated, or how customers and branches are identified. Each branch label appears across multiple cities in the supplied data; branch and city are analysed separately. Daily averages use observed transaction dates only, not missing calendar days. The report cannot estimate profit, repeat-customer spending, or the causal impact of promotions.')
    heading('Reproducible workflow')
    para('The notebook checks the dataset schema, parses dates and times, validates numeric ranges, flags reconciliation differences, creates derived time fields and groups records with pandas. The same summary tables drive charts and this PDF. An offline dashboard allows filtering by branch, month and customer type.')
    chart('correlation', 'Figure 5. Pearson correlations across available numerical columns; recorded Total is not a validated accounting measure.', 7.2*cm)
    para('Prepared from the supplied dataset; results should be verified against source documentation before operational use.', 'SmallNew')

    def footer(canvas, doc):
        canvas.setStrokeColor(colors.HexColor('#CFDEE4'))
        canvas.line(1.8*cm, 1.5*cm, 19.2*cm, 1.5*cm)
        canvas.setFillColor(GRAY)
        canvas.setFont('Helvetica', 8)
        canvas.drawString(1.8*cm, 1.05*cm, 'Multi-domain data analysis portfolio  /  Retail')
        canvas.drawRightString(19.2*cm, 1.05*cm, f'{doc.page}')

    doc = SimpleDocTemplate(str(path), title='Supermarket Sales Analysis', author='Retail Analytics Portfolio', pagesize=A4, topMargin=1.55*cm, bottomMargin=1.9*cm,
                            leftMargin=1.8*cm, rightMargin=1.8*cm)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return path
