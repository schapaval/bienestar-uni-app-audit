from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from users.models import Usuario  # Importar tu modelo personalizado

def logIn(request):
    # Si el usuario ya está autenticado, redirigir al menú principal
    if request.user.is_authenticated:
        return redirect('main_menu')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')

            user = authenticate(username=username, password=password)

            if user is not None:
                login(request, user)

                # Mensaje de bienvenida personalizado
                tipo_usuario = user.get_tipo_usuario_display()
                messages.success(request, f"¡Bienvenido/a {user.username}! - {tipo_usuario}")

                # Manejar "Recordarme" si lo implementas
                if not request.POST.get('remember'):
                    # Si no marcó "Recordarme", la sesión expira al cerrar el navegador
                    request.session.set_expiry(0)

                return redirect('main_menu')
            else:
                messages.error(request, "Usuario o contraseña incorrectos.")
        else:
            messages.error(request, "Por favor, corrige los errores en el formulario.")

    else:
        form = AuthenticationForm()

    return render(request, 'logIn/index.html', {'form': form})

def logOut(request):
    logout(request)
    messages.success(request, "Has cerrado sesión correctamente.")
    return redirect('logIn:login_base')