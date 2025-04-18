from django.shortcuts import render,redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.core.mail import send_mail
import random
from django.utils import timezone
from django.urls import reverse
from .models import *
from category.models import *
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from .forms import ContactForm


def roadmap(request):
    return render(request,'roadmap.html')

def index(request):
    category=Category.objects.all()

    # if request.user.is_staff:
    #     return render(request, 'authentication/forbidden.html', status=403)
     
    return render(request,'index.html',{'category':category})

def register(request):
    if request.method == 'POST':   
      first_name=request.POST.get('first_name')
      last_name=request.POST.get('last_name')
      username=request.POST.get('username')
      email=request.POST.get('email')
      password=request.POST.get('password')

      user_error=False
      
      if User.objects.filter(username=username).exists():
          user_error=True
          messages.error(request,'Username already exists')
      if User.objects.filter(email=email).exists():
          user_error=True
          messages.error(request,'Email already exists')
      if len(password) < 7:
          user_error=True
          messages.error(request,'Password must be 6 length')
      if user_error:
          return redirect('register')
      else:
          newuser=User.objects.create_user(
              first_name=first_name,
              last_name=last_name,
             
              email=email,
              password=password,
              username=username
          )
          messages.success(request,'Account created successfuly')
          return redirect('login')          

    return render(request,'authentication/register.html')

def loginview(request):

    if request.method == "POST":
        username=request.POST.get('username')
        password=request.POST.get('password')

        user=authenticate(request,username=username,password=password)

        if user is not None:
            login(request,user)
            return redirect('home')
        else:
            messages.error(request,'Invalid login credentials')
            return redirect('login')

    return render(request,'authentication/login.html')


def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get('email')


        try:
            user = User.objects.get(email=email)

            
            otp_code = str(random.randint(1000, 9999))

            
            request.session['reset_email'] = email
            request.session['otp_code'] = otp_code
            request.session['otp_time'] = str(timezone.now())  

            
            email_html = render_to_string("emails/otp_email.html", {
                "user": user,
                "otp_code": otp_code,
                "site_url": f"{request.scheme}://{request.get_host()}/reset-password/",
                "current_year": timezone.now().year
            })
            email_text = strip_tags(email_html)  # Get plain text version for email clients that don’t support HTML

            # Send email
            email_message = EmailMultiAlternatives(
                subject="Password Reset OTP",
                body=email_text,  # Plain text version
                from_email=settings.EMAIL_HOST_USER,
                to=[email]
            )
            email_message.attach_alternative(email_html, "text/html")  # Attach HTML version
            email_message.send()

            return redirect('verify_otp')

        except User.DoesNotExist:
            messages.error(request, "No user found with this email.")
            return redirect('forgot_password')

    return render(request, 'authentication/forgot_password.html')


def verify_otp(request):
    if request.method == "POST":
        entered_otp = request.POST.get('otp')
        session_otp = request.session.get('otp_code')
        session_time = request.session.get('otp_time')

        if not session_otp or not session_time:
            messages.error(request, "OTP expired or invalid. Please request a new one.")
            return redirect('forgot_password')

        
        if entered_otp == session_otp:
            return redirect('reset_password') 
        else:
            messages.error(request, "Invalid OTP. Please try again.")
            return redirect('verify_otp')
        
    if request.method == "GET" and request.GET.get('resend_otp'):
        email = request.session.get('reset_email')

        if email:
            otp_code = str(random.randint(1000, 9999))  # Generate a new OTP
            request.session['otp_code'] = otp_code  # Update session with new OTP
            request.session['otp_time'] = str(timezone.now())  # Update OTP generation time

            try:
                # Prepare the email content
                email_html = render_to_string("emails/otp_email.html", {
                    "otp_code": otp_code,
                    "site_url": f"{request.scheme}://{request.get_host()}/reset-password/",
                    "current_year": timezone.now().year
                })
                email_text = strip_tags(email_html)  # Get plain text version for email clients that don’t support HTML

                # Send the email
                email_message = EmailMultiAlternatives(
                    subject="Password Reset OTP",
                    body=email_text,  # Plain text version
                    from_email=settings.EMAIL_HOST_USER,
                    to=[email]
                )
                email_message.attach_alternative(email_html, "text/html")  # Attach HTML version
                email_message.send()

                messages.success(request, "A new OTP has been sent to your email.")
            except Exception as e:
                messages.error(request, "There was an error sending the OTP. Please try again.")
        
        return redirect('verify_otp')
    return render(request, 'authentication/verify_otp.html')


def reset_password(request):
     
    email = request.session.get('reset_email')

    if request.method == "POST":
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return redirect('reset_password')

        try:
            user = User.objects.get(email=email)
            user.set_password(password)
            user.save()

            request.session.flush()

            messages.success(request, "Password reset successful. Please log in.")
            return redirect('login')

        except User.DoesNotExist:
            messages.error(request, "Something went wrong. Try again.")
            return redirect('forgot_password')
    return render(request, 'authentication/reset_password.html')


def logoutview(request):
    logout(request)
    return redirect('login')



# CONTACT MAIL

def support(request):
    return render(request,'contact.html')
def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)  # Initialize the form with POST data
        if form.is_valid():
            # Extract data from the form

            contact_instance = form.save()
            
            # Prepare email content
            subject = "Thanks for using Syntax School"
            body = """
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        background-color: #f9f9f9;
                        color: #333;
                        padding: 20px;
                        margin: 0;
                    }}
                    .container {{
                        background-color: #ffffff;
                        border-radius: 8px;
                        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
                        padding: 20px;
                        max-width: 600px;
                        margin: auto;
                    }}
                    .header {{
                        background-color: #4CAF50; /* Green */
                        color: white;
                        padding: 10px 15px;
                        text-align: center;
                        border-radius: 8px 8px 0 0;
                    }}
                    .footer {{
                        margin-top: 20px;
                        text-align: center;
                        font-size: 12px;
                        color: #777;
                    }}
                    .message {{
                        font-size: 16px;
                        line-height: 1.5;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Contact Confirmation</h1>
                    </div>
                    <div class="message">
                        <p><strong>Name:</strong> {name}</p>
                        <p><strong>Email:</strong> {email}</p>
                    </div>
                    <div class="footer">
                        <p>Our team will contact you within 24 hours.</p>
                    </div>
                </div>
            </body>
            </html>
            """.format(name=contact_instance.name, email=contact_instance.email,)
        
            email_from = settings.EMAIL_HOST_USER
            recipient_list = [contact_instance.email]    # Make sure this is a list

            # Send the email
            send_mail(
                subject,
                'Thanks for contacting us',  # Plain text message
                email_from,
                recipient_list,
                html_message=body,
                fail_silently=False,
            )
            messages.success(request, "✅ Your message has been sent! We'll get back to you shortly.")
        return redirect('contact')
    else:
        form = ContactForm()  # Initialize an empty form for GET request

    # Render the contact form template with the form context
    context = {'form': form}
    return render(request, 'contact.html', context)