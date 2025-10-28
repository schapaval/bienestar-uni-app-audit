import unittest
from django.test import Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from users.models import EstudiantePerfil
from deportes.models import InscripcionDeporte

User = get_user_model()

class PerfilViewsTest(unittest.TestCase):
    def setUp(self):
        self.client = Client()

        # Creamos un usuario tipo estudiante y lo logueamos
        self.estudiante = User.objects.create_user(
            username='estudiante1',
            password='pass123',
            tipo_usuario='estudiante'
        )
        EstudiantePerfil.objects.create(user=self.estudiante)

        # Creamos un usuario tipo gestor (colaborador)
        self.gestor = User.objects.create_user(
            username='gestor1',
            password='pass123',
            tipo_usuario='colaborador'
        )

    def test_perfil_main_estudiante(self):
        """La vista perfil_main debe devolver contexto correcto para estudiante."""
        self.client.login(username='estudiante1', password='pass123')
        response = self.client.get(reverse('perfil:main'))  # Ajusta nombre de url
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'perfil/perfil_main.html')
        self.assertIn('usuario', response.context)
        self.assertIn('es_gestor', response.context)
        self.assertIn('perfil_estudiante', response.context)
        # Es estudiante => es_gestor debe ser False
        self.assertFalse(response.context['es_gestor'])
        self.assertIsNotNone(response.context['perfil_estudiante'])

    def test_perfil_main_gestor(self):
        """La vista perfil_main debe devolver contexto correcto para gestor."""
        self.client.login(username='gestor1', password='pass123')
        response = self.client.get(reverse('perfil:main'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'perfil/perfil_main.html')
        # Es gestor => es_gestor True
        self.assertTrue(response.context['es_gestor'])
        self.assertIsNone(response.context['perfil_estudiante'])

    def test_dashboard_actividades_estudiante(self):
        """La vista dashboard_actividades debe listar inscripciones para estudiante."""
        self.client.login(username='estudiante1', password='pass123')
        response = self.client.get(reverse('perfil:dashboard_actividades'))  # Ajusta url name
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'perfil/dashboard_actividades.html')
        self.assertIn('actividades_inscritas', response.context)
        self.assertIn('actividades_creadas', response.context)
        self.assertFalse(response.context['es_gestor'])

    def test_dashboard_actividades_gestor(self):
        """La vista dashboard_actividades debe funcionar para gestor (actividades_creadas vacías)."""
        self.client.login(username='gestor1', password='pass123')
        response = self.client.get(reverse('perfil:dashboard_actividades'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'perfil/dashboard_actividades.html')
        self.assertTrue(response.context['es_gestor'])
        self.assertIn('actividades_creadas', response.context)


if __name__ == "__main__":
    unittest.main()


