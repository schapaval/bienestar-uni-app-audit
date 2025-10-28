from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.contrib.messages import get_messages
from django.db import IntegrityError

from deportes.models import Deporte, HorarioDeporte, InscripcionDeporte


class InscribirHorarioViewTest(TestCase):
    def setUp(self):
        # Usuario
        self.user = User.objects.create_user(username="testuser", password="12345")

        # Deporte
        self.deporte = Deporte.objects.create(
            nombre="Fútbol",
            es_conjunto=True,
            imagen_url="futbol.png",
            descripcion="Juego en equipo"
        )

        # Horario del deporte
        self.horario = HorarioDeporte.objects.create(
            deporte=self.deporte,
            dia="Lunes",
            horario="10:00 - 12:00",
            espacio="Cancha A",
            profesor="Profesor X"
        )

        self.url = reverse("inscribir_horario", args=[self.horario.pk])

    def test_redirect_if_not_logged_in(self):
        """Si no está logueado → redirige al login"""
        response = self.client.post(self.url)
        self.assertRedirects(response, f"/accounts/login/?next={self.url}")

    def test_inscripcion_exitosa(self):
        """Un usuario logueado puede inscribirse correctamente"""
        self.client.login(username="testuser", password="12345")
        response = self.client.post(self.url, follow=True)

        # Redirige a detalle_deporte
        expected_url = reverse("detalle_deporte", args=[self.deporte.pk])
        self.assertRedirects(response, expected_url)

        # Se crea la inscripción
        self.assertEqual(InscripcionDeporte.objects.count(), 1)
        inscripcion = InscripcionDeporte.objects.first()
        self.assertEqual(inscripcion.estudiante, self.user)
        self.assertEqual(inscripcion.horario, self.horario)

        # Mensaje de éxito
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("¡Inscripción exitosa" in str(m) for m in messages))

    def test_inscripcion_repetida(self):
        """Si ya está inscrito, debe mostrar mensaje warning y no duplicar"""
        InscripcionDeporte.objects.create(estudiante=self.user, horario=self.horario)

        self.client.login(username="testuser", password="12345")
        response = self.client.post(self.url, follow=True)

        # Sigue habiendo solo una inscripción
        self.assertEqual(InscripcionDeporte.objects.count(), 1)

        # Mensaje de advertencia
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("Ya estás inscrito" in str(m) for m in messages))

    def test_error_generico(self):
        """Si ocurre un error inesperado, debe mostrar mensaje de error"""
        self.client.login(username="testuser", password="12345")

        # Forzamos un error: borrar el horario para que no exista
        self.horario.delete()

        bad_url = reverse("inscribir_horario", args=[9999])  # ID que no existe
        response = self.client.post(bad_url, follow=True)

        # No se crean inscripciones
        self.assertEqual(InscripcionDeporte.objects.count(), 0)

        # Mensaje de error
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("Ocurrió un error" in str(m) for m in messages))
