from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Evaluacion
from .forms import EvaluacionForm # Esto se define en el siguiente paso
from django.contrib import messages
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from evaluacion.models import Evaluacion

@login_required # Aseguramos que solo usuarios autenticados puedan acceder
def evaluar_servicio(request):
    """Maneja la presentación y procesamiento del formulario de evaluación."""
    if request.method == 'POST':
        form = EvaluacionForm(request.POST)
        if form.is_valid():
            # No guardamos inmediatamente, primero asignamos el usuario
            evaluacion = form.save(commit=False)
            evaluacion.usuario = request.user
            evaluacion.save()
            messages.success(request, '¡Gracias! Tu opinión ha sido registrada con éxito.')
            # Redirigir de vuelta a la misma página o a una de confirmación
            return redirect('evaluacion:evaluar')
        else:
            messages.error(request, 'Hubo un error al procesar tu evaluación. Por favor, revisa los campos.')
    else:
        # Creamos una instancia del formulario para el método GET
        form = EvaluacionForm()

    contexto = {
        'form': form,
        'evaluaciones_recientes': Evaluacion.objects.all().order_by('-fecha_creacion')[:5]
    }
    return render(request, 'evaluacion/index.html', contexto)

class EvaluarServicioViewTest(TestCase):
    def setUp(self):
        # Crear un usuario de prueba
        self.user = User.objects.create_user(username="testuser", password="12345")
        self.url = reverse("evaluacion:evaluar")

    def test_redirect_if_not_logged_in(self):
        """Si el usuario NO está autenticado, debe redirigir al login"""
        response = self.client.get(self.url)
        self.assertRedirects(response, f"/accounts/login/?next={self.url}")

    def test_get_request_authenticated(self):
        """Si el usuario está autenticado, debe renderizar el formulario"""
        self.client.login(username="testuser", password="12345")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "evaluacion/index.html")
        self.assertIn("form", response.context)
        self.assertIn("evaluaciones_recientes", response.context)

    def test_post_valid_form(self):
        """Con datos válidos, debe crear la evaluación y redirigir"""
        self.client.login(username="testuser", password="12345")
        data = {"comentario": "Excelente servicio", "calificacion": 9}
        response = self.client.post(self.url, data)
        # Redirige después de guardar
        self.assertRedirects(response, self.url)
        # Se guarda en la base de datos
        self.assertEqual(Evaluacion.objects.count(), 1)
        evaluacion = Evaluacion.objects.first()
        self.assertEqual(evaluacion.comentario, "Excelente servicio")
        self.assertEqual(evaluacion.usuario, self.user)

    def test_post_invalid_form(self):
        """Con datos inválidos, no debe guardar nada y debe mostrar error"""
        self.client.login(username="testuser", password="12345")
        data = {"comentario": "", "calificacion": ""}  # datos vacíos
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "evaluacion/index.html")
        # No debe guardar
        self.assertEqual(Evaluacion.objects.count(), 0)
        # El formulario debe contener errores
        self.assertTrue(response.context["form"].errors)