from django.test import TestCase
from psicologia.models import Psicologo, CupoCita

class PsicologiaModelsTest(TestCase):

    def setUp(self):
        # Crear un psicólogo de prueba
        self.psicologo = Psicologo.objects.create(
            nombre="Dr. Juan Pérez",
            imagen_url="psicologia/img/juan.png"
        )

        # Crear un cupo de cita asociado
        self.cupo = CupoCita.objects.create(
            psicologo=self.psicologo,
            dia="Lunes",
            horario="10:00 - 11:00",
            reservado=False
        )

    def test_psicologo_creation(self):
        """Prueba la creación de un Psicologo y su __str__"""
        psic = Psicologo.objects.get(id=self.psicologo.id)
        self.assertEqual(psic.nombre, "Dr. Juan Pérez")
        self.assertEqual(psic.imagen_url, "psicologia/img/juan.png")
        self.assertEqual(str(psic), "Dr. Juan Pérez")

    def test_cupocita_creation(self):
        """Prueba la creación de un CupoCita y su __str__"""
        cupo = CupoCita.objects.get(id=self.cupo.id)
        self.assertEqual(cupo.psicologo, self.psicologo)
        self.assertEqual(cupo.dia, "Lunes")
        self.assertEqual(cupo.horario, "10:00 - 11:00")
        self.assertFalse(cupo.reservado)
        self.assertEqual(
            str(cupo),
            f"Cita con {self.psicologo.nombre} el Lunes en el horario 10:00 - 11:00"
        )

    def test_relacion_psicologo_cupos(self):
        """Prueba la relación inversa: psicologo.cupos"""
        cupos = self.psicologo.cupos.all()
        self.assertEqual(cupos.count(), 1)
        self.assertEqual(cupos.first(), self.cupo)

    def test_cupo_reservado_toggle(self):
        """Prueba actualizar el estado de reservado"""
        self.cupo.reservado = True
        self.cupo.save()
        self.cupo.refresh_from_db()
        self.assertTrue(self.cupo.reservado)

