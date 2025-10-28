from django.test import TestCase
from django.contrib.auth import get_user_model
from usuarios.models import Perfil

User = get_user_model()

class PerfilModelTest(TestCase):
    def setUp(self):
        # Creamos un usuario de prueba
        self.user = User.objects.create_user(username="testuser", password="12345")

    def test_creacion_perfil(self):
        perfil = Perfil.objects.create(user=self.user, carrera="ING_SIS")
        self.assertEqual(perfil.user.username, "testuser")
        self.assertEqual(perfil.carrera, "ING_SIS")
        self.assertEqual(str(perfil), "Perfil de testuser")

    def test_default_carrera(self):
        # Si no especificamos carrera, debe ser 'OTRO'
        perfil = Perfil.objects.create(user=self.user)
        self.assertEqual(perfil.carrera, "OTRO")

    def test_carreras_choices(self):
        # Verificar que las opciones de carrera contienen Medicina
        opciones = dict(Perfil.CARRERA_CHOICES)
        self.assertIn("MED", opciones)
        self.assertEqual(opciones["MED"], "Medicina")
