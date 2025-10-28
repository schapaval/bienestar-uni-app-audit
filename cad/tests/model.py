from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from cad.models import ActividadCAD, HorarioActividadCAD, InscripcionCAD

User = get_user_model()

class ActividadCADModelTest(TestCase):

    def setUp(self):
        self.actividad = ActividadCAD.objects.create(
            nombre="Ballet Clásico",
            tipo="Artistica",
            descripcion="Clases de ballet para principiantes",
            imagen_url="cad/img/ballet.jpg"
        )

    def test_creacion_actividad(self):
        """Verifica que la actividad se crea correctamente"""
        self.assertEqual(self.actividad.nombre, "Ballet Clásico")
        self.assertEqual(self.actividad.tipo, "Artistica")
        self.assertEqual(self.actividad.descripcion, "Clases de ballet para principiantes")
        self.assertEqual(self.actividad.imagen_url, "cad/img/ballet.jpg")

    def test_str_representation(self):
        """Verifica el método __str__"""
        self.assertEqual(str(self.actividad), "Ballet Clásico")

    def test_meta_attributes(self):
        """Verifica los atributos Meta del modelo"""
        self.assertEqual(ActividadCAD._meta.verbose_name, "Actividad CAD")
        self.assertEqual(ActividadCAD._meta.verbose_name_plural, "Actividades CAD")
        self.assertEqual(ActividadCAD._meta.ordering, ['nombre'])

    def test_tipo_choices(self):
        """Verifica que el tipo solo acepta valores válidos"""
        actividad = ActividadCAD(
            nombre="Fútbol",
            tipo="Deportiva",
            descripcion="Clases de fútbol",
            imagen_url="cad/img/futbol.jpg"
        )
        actividad.full_clean()  # No debería lanzar excepción

    def test_tipo_default(self):
        """Verifica el valor por defecto del tipo"""
        actividad = ActividadCAD.objects.create(
            nombre="Taller de Cocina",
            descripcion="Aprende a cocinar",
            imagen_url="cad/img/cocina.jpg"
        )
        self.assertEqual(actividad.tipo, "Otro")

    def test_descripcion_default(self):
        """Verifica la descripción por defecto"""
        actividad = ActividadCAD.objects.create(
            nombre="Actividad Test",
            imagen_url="cad/img/test.jpg"
        )
        self.assertIn("Descripción detallada", actividad.descripcion)


class HorarioActividadCADModelTest(TestCase):

    def setUp(self):
        self.actividad = ActividadCAD.objects.create(
            nombre="Yoga",
            tipo="Deportiva",
            descripcion="Clases de yoga",
            imagen_url="cad/img/yoga.jpg"
        )
        self.horario = HorarioActividadCAD.objects.create(
            actividad=self.actividad,
            dia="Lunes",
            horario="10:00 - 12:00",
            espacio="Sala Multiusos",
            profesor="María González"
        )

    def test_creacion_horario(self):
        """Verifica que el horario se crea correctamente"""
        self.assertEqual(self.horario.actividad, self.actividad)
        self.assertEqual(self.horario.dia, "Lunes")
        self.assertEqual(self.horario.horario, "10:00 - 12:00")
        self.assertEqual(self.horario.espacio, "Sala Multiusos")
        self.assertEqual(self.horario.profesor, "María González")

    def test_str_representation(self):
        """Verifica el método __str__ del horario"""
        expected_str = f"Yoga - Lunes (10:00 - 12:00)"
        self.assertEqual(str(self.horario), expected_str)

    def test_meta_attributes(self):
        """Verifica los atributos Meta del horario"""
        self.assertEqual(HorarioActividadCAD._meta.verbose_name, "Horario CAD")
        self.assertEqual(HorarioActividadCAD._meta.verbose_name_plural, "Horarios CAD")
        self.assertEqual(HorarioActividadCAD._meta.ordering, ['dia', 'horario'])

    def test_relacion_actividad(self):
        """Verifica la relación con ActividadCAD"""
        self.assertEqual(self.horario.actividad.nombre, "Yoga")
        self.assertIn(self.horario, self.actividad.horarios.all())


class InscripcionCADModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="estudiante1",
            email="estudiante1@example.com",
            password="testpass123"
        )
        self.actividad = ActividadCAD.objects.create(
            nombre="Pintura",
            tipo="Artistica",
            descripcion="Clases de pintura",
            imagen_url="cad/img/pintura.jpg"
        )
        self.horario = HorarioActividadCAD.objects.create(
            actividad=self.actividad,
            dia="Martes",
            horario="15:00 - 17:00",
            espacio="Taller de Arte",
            profesor="Carlos Ruiz"
        )
        self.inscripcion = InscripcionCAD.objects.create(
            estudiante=self.user,
            horario=self.horario
        )

    def test_creacion_inscripcion(self):
        """Verifica que la inscripción se crea correctamente"""
        self.assertEqual(self.inscripcion.estudiante, self.user)
        self.assertEqual(self.inscripcion.horario, self.horario)
        self.assertEqual(self.inscripcion.estado, "Activa")
        self.assertFalse(self.inscripcion.evaluada)
        self.assertIsNotNone(self.inscripcion.fecha_inscripcion)

    def test_str_representation(self):
        """Verifica el método __str__ de la inscripción"""
        expected_str = f"estudiante1 inscrito en Pintura"
        self.assertEqual(str(self.inscripcion), expected_str)

    def test_unique_together_constraint(self):
        """Verifica que no se puede inscribir dos veces al mismo horario"""
        with self.assertRaises(Exception):  # IntegrityError
            InscripcionCAD.objects.create(
                estudiante=self.user,
                horario=self.horario
            )

    def test_meta_attributes(self):
        """Verifica los atributos Meta de la inscripción"""
        self.assertEqual(InscripcionCAD._meta.verbose_name, "Inscripción a CAD")
        self.assertEqual(InscripcionCAD._meta.verbose_name_plural, "Inscripciones a CAD")
        self.assertEqual(InscripcionCAD._meta.unique_together, (('estudiante', 'horario'),))

    def test_relaciones(self):
        """Verifica las relaciones con User y Horario"""
        self.assertIn(self.inscripcion, self.user.inscripciones_cad.all())
        self.assertIn(self.inscripcion, self.horario.inscripciones_horario_cad.all())
