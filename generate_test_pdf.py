from reportlab.pdfgen import canvas # type: ignore

def create_pdf(path):
    c = canvas.Canvas(path)
    c.drawString(100, 750, "Sample Stock Market Report")
    c.drawString(100, 730, "Market is performing well today.")
    c.save()

if __name__ == "__main__":
    create_pdf("test.pdf")
