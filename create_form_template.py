
from PIL import Image, ImageDraw, ImageFont
import os

# Create output directory
os.makedirs("form_template", exist_ok=True)

# Create blank white form
width = 1200
height = 850

image = Image.new("RGB", (width, height), "white")
draw = ImageDraw.Draw(image)

# Load fonts
try:
    title_font = ImageFont.truetype("arial.ttf", 42)
    heading_font = ImageFont.truetype("arial.ttf", 25)
    label_font = ImageFont.truetype("arial.ttf", 23)
except OSError:
    title_font = ImageFont.load_default()
    heading_font = ImageFont.load_default()
    label_font = ImageFont.load_default()

# Draw outer border
draw.rectangle(
    (40, 40, 1160, 810),
    outline="black",
    width=4
)

# Form title
draw.text(
    (350, 75),
    "STUDENT INFORMATION FORM",
    fill="black",
    font=title_font
)

draw.line((80, 145, 1120, 145), fill="black", width=3)

# Form instructions
draw.text(
    (90, 175),
    "Please fill in the following information:",
    fill="black",
    font=heading_font
)

# Name field
draw.text((100, 260), "Student Name:", fill="black", font=label_font)
draw.rectangle((340, 245, 1080, 300), outline="black", width=3)

# Roll number field
draw.text((100, 370), "Roll Number:", fill="black", font=label_font)
draw.rectangle((340, 355, 1080, 410), outline="black", width=3)

# Marks field
draw.text((100, 480), "Marks:", fill="black", font=label_font)
draw.rectangle((340, 465, 1080, 520), outline="black", width=3)

# Date field
draw.text((100, 590), "Date:", fill="black", font=label_font)
draw.rectangle((340, 575, 1080, 630), outline="black", width=3)

# Signature field
draw.text((100, 700), "Signature:", fill="black", font=label_font)
draw.rectangle((340, 680, 1080, 745), outline="black", width=3)

# Save form template
output_path = "form_template/student_form.png"
image.save(output_path)

print("Student form template created successfully!")
print("Saved at:", output_path)
