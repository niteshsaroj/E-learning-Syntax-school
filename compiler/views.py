from django.shortcuts import render
import subprocess
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
import json
from .execute_code import execute_code


@csrf_exempt
def back_end(request):
    output = ""
    error = ""
    user_code = ""  
    user_input = ""
    selected_language = "python"  # Default language

    if request.method == "POST":
        selected_language = request.POST.get("language", "python")
        user_code = request.POST.get("code", "")
        user_input = request.POST.get("user_input", "")

        if selected_language and user_code:
            result = execute_code(selected_language, user_code, user_input)
            output = result.get("stdout", "")
            error = result.get("stderr", "")

    return render(request, "back_end.html", {
        "output": output,
        "error": error,
        "user_code": user_code,
        "user_input": user_input,
        "selected_language": selected_language
    })




def compiler(request):
    return render(request,'compiler.html')
def front_end(request):
    return render(request,'front_end.html')

