from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from .serializers import RegisterSerializer


@require_http_methods(["GET", "POST"])
def login_page(request):
    if request.method == "POST":
        user = authenticate(request, email=request.POST.get("email", "").strip().lower(),
                            password=request.POST.get("password", ""))
        if user is not None:
            login(request, user)
            target = request.GET.get("next", "")
            # only follow local addresses, never another site
            if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()},
                                                          require_https=request.is_secure()):
                return redirect(target)
            return redirect("dashboard")
        messages.error(request, "Invalid email or password.")
    return render(request, "site/login.html")


@require_http_methods(["GET", "POST"])
def register_page(request):
    errors, data = {}, {}
    if request.method == "POST":
        data = request.POST
        serializer = RegisterSerializer(data=data)   # same validation as the API
        if serializer.is_valid():
            user = serializer.save()
            login(request, user, backend="django.contrib.auth.backends.ModelBackend")
            messages.success(request, "Welcome to EventHub. Your account is ready.")
            return redirect("dashboard")
        errors = {k: " ".join(v) for k, v in serializer.errors.items()}
    return render(request, "site/register.html", {"errors": errors, "data": data})


@require_POST
def logout_page(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("dashboard")
