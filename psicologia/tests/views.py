import unittest
from django.test import Client
from django.urls import reverse
from psicologia.models import CupoCita, Psicologo  # importa tus modelos reales

class PsicologiaInicioViewTest(unittest.TestCase):
    def setUp(self):
        self.client = Client()
        # Creamos un psicólogo de prueba
        self.psicologo = Psicologo.objects.create(
            nombre="Psicólogo Demo",
            email="psico@example.com"
        )
        # Creamos un cupo de cita de prueba
        self.cupo = CupoCita.objects.create(
            psicologo=self.psicologo,
            fecha="2025-10-15",  # Ajusta según tu modelo
            hora="10:00"         # Ajusta según tu modelo
        )

    def test_psicologia_inicio_view_status_and_context(self):
        """La vista debe devolver 200 y contener los cupos en el contexto."""
        response = self.client.get(reverse('psicologia:inicio'))  # Nombre de la URL en urls.py
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'psicologia/index.html')
        self.assertIn('cupos_citas', response.context)
        # El cupo que creamos debe estar en el contexto
        self.assertIn(self.cupo, response.context['cupos_citas'])

if __name__ == "__main__":
    unittest.main()

