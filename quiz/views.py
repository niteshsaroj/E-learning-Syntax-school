from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.contrib import messages
from .models import Type, Question, QuizResult
from Dashboard.models import Coin 
from reportlab.lib.colors import HexColor
from .forms import UsernameForm
import random
import json
from PIL import Image, ImageDraw
from io import BytesIO
import base64
from django.core.cache import cache
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import black, gold, blue
from PIL import Image, ImageDraw, ImageFont
import os
from datetime import date
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def quiz_home(request):
    types = cache.get('quiz_types')
    if not types:
        types = list(Type.objects.all())
        cache.set('quiz_types', types, timeout=300)  # Cache for 5 minutes

    return render(request, 'quiz/home.html', {'types': types})

def quiz_start(request, type_id):
    quiz_type = get_object_or_404(Type, id=type_id)

    if not request.user.is_authenticated:
        messages.error(request, "Please log in to access the quiz.")
        return redirect('login')

    # Fetch or create the user's coin balance
    user_coin, created = Coin.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = UsernameForm(request.POST)
        if form.is_valid():
            if user_coin.reward_coins < 50:
                messages.error(request, "You need at least 50 coins to start the quiz!")
                return redirect('quiz_home')

            # Deduct 10 coins
            if user_coin.spend_coin_amount(50):
                messages.success(request, "50 coins deducted. Good luck with the quiz!")
                request.session['username'] = form.cleaned_data['username']
                return redirect('quiz_questions', type_id=type_id)
            else:
                messages.error(request, "Insufficient coins. Cannot start the quiz.")
                return redirect('quiz_home')
    else:
        form = UsernameForm()
    
    return render(request, 'quiz/start.html', {'form': form, 'type': quiz_type})

def quiz_questions(request, type_id):
    quiz_type = get_object_or_404(Type, id=type_id)
    questions = list(quiz_type.questions.all())
    random.shuffle(questions)

    questions_json = json.dumps([
        {
            "id": q.id,
            "text": q.text,
            "option1": q.option1,
            "option2": q.option2,
            "option3": q.option3,
            "option4": q.option4,
            "correct_option": q.correct_option  # ✅ Added this line
        }
        for q in questions
    ])
    
    return render(request, 'quiz/questions.html', {'questions_json': questions_json, 'type': quiz_type})

def quiz_results(request, type_id):
    quiz_type = get_object_or_404(Type, id=type_id)
    username = request.session.get('username')

    if not username:
        return redirect('quiz_start', type_id=type_id)

    try:
        score = int(request.GET.get('score', 0))
        if score < 16 or score > 20:
            raise ValueError
    except ValueError:
        return redirect('quiz_home')

    result = QuizResult.objects.create(username=username, type=quiz_type, score=score)

    certificate_image = None
    if score >= 16:
        certificate_image = generate_certificate_image(username, quiz_type.name, score)

    return render(request, 'quiz/results.html', {
        'result': result,
        'type': quiz_type,
        'failed': score < 1,
        'certificate_image': certificate_image,
        'score': score,
        'username': username
    })


def generate_certificate_image(username, quiz_type, score):
    width, height = 800, 600  # Smaller dimensions for preview
    image = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(image)

    # Paths
    logo_path = os.path.join('static', 'images', 'ctlogo.png')
    signature_path = os.path.join('static', 'images', 'signature.png')
    watermark_path = os.path.join('static', 'images', 'watermark.png')

    # Load and draw watermark
    try:
        watermark = Image.open(watermark_path).convert("RGBA")
        watermark = watermark.resize((int(width * 0.8), int(height * 0.5)))
        watermark.putalpha(30)  # Faint watermark
        image.paste(watermark, (int(width * 0.1), int(height * 0.25)), watermark)
    except Exception as e:
        print("Watermark error:", e)

    # Load and draw logo
    try:
        logo = Image.open(logo_path).resize((80, 80))
        image.paste(logo, (width // 2 - 40, 30))
    except Exception as e:
        print("Logo error:", e)

    # Add border (golden)
    border_color = "#FFD700"
    draw.rectangle([(10, 10), (width - 10, height - 10)], outline=border_color, width=4)

    # Fonts
    try:
        title_font = ImageFont.truetype("arialbd.ttf", 28)
        text_font = ImageFont.truetype("arial.ttf", 16)
        small_font = ImageFont.truetype("ariali.ttf", 14)
    except:
        title_font = ImageFont.load_default()
        text_font = ImageFont.load_default()
        small_font = ImageFont.load_default()

    # Text
    draw.text((width // 2 - 160, 120), "Certificate of Achievement", font=title_font, fill="black")
    draw.text((width // 2 - 110, 180), "This is to certify that", font=text_font, fill="black")
    draw.text((width // 2 - 70, 210), username, font=title_font, fill="black")
    draw.text((width // 2 - 180, 250), f"has successfully completed the {quiz_type} Quiz", font=text_font, fill="black")
    draw.text((width // 2 - 80, 280), f"with a score of {score}/20", font=text_font, fill="black")
    draw.text((width // 2 - 160, 320), "Keep up the great work!", font=small_font, fill="black")

    # Signature
    try:
        sign = Image.open(signature_path).resize((100, 40))
        image.paste(sign, (width - 160, height - 90))
        draw.text((width - 160, height - 50), "Authorized Signature", font=small_font, fill="black")
    except Exception as e:
        print("Signature error:", e)

    # Convert to base64
    buffer = BytesIO()
    image.thumbnail((400, 300))  # Even smaller preview size
    image.save(buffer, format="PNG")
    preview_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    buffer.close()

    return preview_base64  # Use in <img src="data:image/png;base64,{{ preview_base64 }}"> in template


def download_certificate(request, username, quiz_type, score):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{username}_certificate.pdf"'

    p = canvas.Canvas(response, pagesize=letter)
    width, height = letter

    # Image paths
    logo_path = os.path.join('static', 'images', 'ctlogo.png')
    signature_path = os.path.join('static', 'images', 'signature.png')
    watermark_path = os.path.join('static', 'images', 'watermark.png')
    # Load watermark, logo, and signature
    if os.path.exists(watermark_path):
        watermark = Image.open(watermark_path)
        watermark = watermark.convert("RGBA")
        watermark = watermark.resize((int(width), int(height)))  # Resize to cover entire page
        watermark.putalpha(50)  # 50% transparency
        
        p.saveState()
        p.setFillAlpha(0.1)  # Set transparency for watermark
        p.drawImage(watermark_path, 0, 0, width=int(width), height=int(height), mask='auto')  # Place watermark
        p.restoreState()

    # Border
    p.setStrokeColor(HexColor("#FFD700"))
    p.setLineWidth(4)
    p.rect(40, 40, width - 80, height - 80)

    # Logo
    if os.path.exists(logo_path):
        p.drawImage(logo_path, width / 2 - 60, height - 110, width=100, height=100, mask='auto')

    # Heading
    p.setFillColor(HexColor("#1C1C1C"))
    p.setFont("Helvetica-Bold", 26)
    p.drawCentredString(width / 2, height - 140, "Certificate of Achievement")

    # Recipient Section
    p.setFont("Helvetica", 16)
    p.drawCentredString(width / 2, height - 175, "This is to proudly certify that")

    p.setFont("Helvetica-Bold", 22)
    p.drawCentredString(width / 2, height - 205, username)

    p.setFont("Helvetica", 14)
    p.drawCentredString(width / 2, height - 235, f"has successfully completed the {quiz_type} Quiz")
    p.drawCentredString(width / 2, height - 255, f"with a score of {score}/20.")

    # Paragraphs (properly wrapped and aligned within margins)
    para1 = (
        "By successfully completing this quiz, the recipient has demonstrated strong analytical thinking, "
        "problem-solving capabilities, and foundational expertise in technical topics. This certificate "
        "recognizes the commitment to academic excellence and self-driven learning."
    )

    para2 = (
        "We congratulate and encourage continued progress in this journey of growth."
    )

    # Paragraph Formatting
    text1 = p.beginText(80, height - 320)
    text1.setFont("Helvetica", 12)
    text1.setLeading(18)

    for line in split_text(para1, 80):
        text1.textLine(line)
    p.drawText(text1)

    text2 = p.beginText(80, height - 420)
    text2.setFont("Helvetica-Oblique", 11)
    text2.setLeading(18)

    for line in split_text(para2, 80):
        text2.textLine(line)
    p.drawText(text2)

    # Signature
    if os.path.exists(signature_path):
        p.drawImage(signature_path, width - 180, 80, width=120, height=60, mask='auto')
        p.setFont("Helvetica-Oblique", 10)
        p.drawString(width - 180, 70, "Authorized Signature")

    # Date
    today = date.today().strftime("%B %d, %Y")
    p.setFont("Helvetica", 10)
    p.drawString(50, 70, f"Awarded on: {today}")

    p.showPage()
    p.save()
    return response

def split_text(text, max_chars):
    """
    Helper function to split paragraph text into lines with max characters.
    """
    words = text.split()
    lines = []
    current_line = ""
    for word in words:
        if len(current_line + word) <= max_chars:
            current_line += word + " "
        else:
            lines.append(current_line.strip())
            current_line = word + " "
    if current_line:
        lines.append(current_line.strip())
    return lines


