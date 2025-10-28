from django.test import TestCase
from datetime import date
from psu.models import ActividadPSU  # Ajusta el import según tu app

class ActividadPSUTest(TestCase):

    def setUp(self):
        # Crear un objeto de prueba
        self.actividad = ActividadPSU.objects.create(
            nombre_actividad="Jornada de Limpieza",
            descripcion="Limpiamos la playa en grupo",
            nombre_coordinador="Ana Pérez",
            email_coordinador="ana.perez@example.com"
        )

    def test_creacion_actividad(self):
        """Verifica que la actividad se crea correctamente en la base de datos."""
        actividad = ActividadPSU.objects.get(id=self.actividad.id)
        self.assertEqual(actividad.nombre_actividad, "Jornada de Limpieza")
        self.assertEqual(actividad.nombre_coordinador, "Ana Pérez")
        self.assertEqual(actividad.email_coordinador, "ana.perez@example.com")
        self.assertEqual(actividad.descripcion, "Limpiamos la playa en grupo")
        # Comprobar que imagen_url tiene valor por defecto
        self.assertEqual(actividad.imagen_url, "psu/img/default_psu.png")

    def test_str_actividad(self):
        """Verifica el método __str__ devuelve el formato esperado."""
        expected_str = f'{self.actividad.nombre_actividad} ({self.actividad.fecha})'
        self.assertEqual(str(self.actividad), expected_str)

    def test_fecha_por_defecto(self):
        """Verifica que la fecha por defecto se asigna correctamente."""
        today = date.today()
        self.assertEqual(self.actividad.fecha, today)

    def test_meta_ordering(self):
        """Verifica que el meta ordering está definido correctamente."""
        self.assertEqual(ActividadPSU._meta.ordering, ['fecha', 'nombre_actividad'])

