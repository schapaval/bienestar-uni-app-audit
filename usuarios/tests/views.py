from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages

from deportes.models import Deporte, HorarioDeporte, InscripcionDeporte
from usuarios.models import Perfil  # Ajusta según la app donde tengas el modelo Perfil

User = get_user_model()

class InscribirHorarioViewTest(TestCase):
    def setUp(self):
        # Crear un usuario de prueba
        self.user = User.objects.create_user(username="testuser", password="12345")
        # Crear su perfil
        Perfil.objects.create(user=self.user, carrera="ING_SIS")

        # Crear un deporte y un horario
        self.deporte = Deporte.objects.create(nombre="Fútbol", es_conjunto=True)
        self.horario = HorarioDeporte.objects.create(
            deporte=self.deporte,
            dia="Lunes",
            horario="10:00 - 12:00"
        )

        self.url = reverse("inscribir_horario", args=[self.horario.id])

    def test_inscripcion_exitosa(self):
        self.client.login(username="testuser", password="12345")
        response = self.client.post(self.url, follow=True)

        # Verificar que se creó la inscripción
        self.assertTrue(
            InscripcionDeporte.objects.filter(estudiante=self.user, horario=self.horario).exists()
        )

        # Verificar mensaje de éxito
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn("¡Inscripción exitosa", messages[0])

    def test_inscripcion_duplicada(self):
        # Crear primera inscripción manual
        InscripcionDeporte.objects.create(estudiante=self.user, horario=self.horario, estado="Activa")

        self.client.login(username="testuser", password="12345")
        response = self.client.post(self.url, follow=True)

        # Verificar que no se creó una segunda inscripción
        self.assertEqual(
            InscripcionDeporte.objects.filter(estudiante=self.user, horario=self.horario).count(),
            1
        )

        # Verificar mensaje de advertencia
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn("Ya estás inscrito", messages[0])

    def test_sin_login_redirige(self):
        response = self.client.post(self.url)
        # Como requiere login, debe redirigir al login
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.url)
