from django.test import TestCase

# Create your tests here.

from django.test import TestCase
from django.contrib.auth import get_user_model
from deportes.models import Deporte, HorarioDeporte, InscripcionDeporte


User = get_user_model()  # Para no acoplar el test al User predeterminado


class DeporteModelTest(TestCase):
    def setUp(self):
        self.deporte = Deporte.objects.create(
            nombre="Fútbol",
            es_conjunto=True,
            imagen_url="deportes/futbol.png",
            descripcion="Deporte en equipo muy popular."
        )

    def test_creacion_deporte(self):
        self.assertEqual(self.deporte.nombre, "Fútbol")
        self.assertTrue(self.deporte.es_conjunto)
        self.assertEqual(self.deporte.imagen_url, "deportes/futbol.png")

    def test_str_deporte(self):
        self.assertEqual(str(self.deporte), "Fútbol")


class HorarioDeporteModelTest(TestCase):
    def setUp(self):
        self.deporte = Deporte.objects.create(
            nombre="Natación",
            es_conjunto=False,
            imagen_url="deportes/natacion.png"
        )
        self.horario = HorarioDeporte.objects.create(
            deporte=self.deporte,
            dia="Lunes",
            horario="10:00 - 12:00",
            espacio="Piscina Olímpica",
            profesor="Juan Pérez"
        )

    def test_creacion_horario(self):
        self.assertEqual(self.horario.deporte.nombre, "Natación")
        self.assertEqual(self.horario.dia, "Lunes")
        self.assertEqual(self.horario.espacio, "Piscina Olímpica")

    def test_str_horario(self):
        self.assertEqual(str(self.horario), "Natación - Lunes (10:00 - 12:00)")


class InscripcionDeporteModelTest(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(
            username="pepito",
            password="password123"
        )
        self.deporte = Deporte.objects.create(
            nombre="Baloncesto",
            es_conjunto=True,
            imagen_url="deportes/baloncesto.png"
        )
        self.horario = HorarioDeporte.objects.create(
            deporte=self.deporte,
            dia="Martes",
            horario="14:00 - 16:00",
            espacio="Cancha Principal",
            profesor="Carlos Ruiz"
        )
        self.inscripcion = InscripcionDeporte.objects.create(
            estudiante=self.usuario,
            horario=self.horario
        )

    def test_creacion_inscripcion(self):
        self.assertEqual(self.inscripcion.estudiante.username, "pepito")
        self.assertEqual(self.inscripcion.horario.deporte.nombre, "Baloncesto")
        self.assertEqual(self.inscripcion.estado, "Activa")
        self.assertFalse(self.inscripcion.evaluada)

    def test_str_inscripcion(self):
        self.assertIn("pepito", str(self.inscripcion))
        self.assertIn("Baloncesto", str(self.inscripcion))

    def test_unicidad_inscripcion(self):
        with self.assertRaises(Exception):  
            InscripcionDeporte.objects.create(
                estudiante=self.usuario,
                horario=self.horario
            )
