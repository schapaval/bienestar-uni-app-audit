from django.test import TestCase

# Create your tests here.

from django.test import TestCase
from django.contrib.auth import get_user_model
from evaluacion.models import Evaluacion, CALIFICACION_CHOICES
from evaluacion.forms import EvaluacionForm


User = get_user_model()


class EvaluacionFormTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="pepito",
            password="password123"
        )

    def test_form_valido_con_datos_correctos(self):
        form_data = {
            "servicio": 1,  # asumiendo que existe un servicio con id=1
            "calificacion": 4,
            "comentario": "Muy buen servicio"
        }
        form = EvaluacionForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valido_sin_calificacion(self):
        """Si no se envía calificación, debería tomar el default=5."""
        form_data = {
            "servicio": 1,
            "comentario": "Sin calificación explícita"
        }
        form = EvaluacionForm(data=form_data)
        self.assertTrue(form.is_valid())
        evaluacion = form.save(commit=False)
        # Como el modelo tiene default=5, debería guardarse así
        self.assertEqual(evaluacion.calificacion, 5)

    def test_form_invalido_sin_servicio(self):
        """El campo servicio es obligatorio, así que debe fallar."""
        form_data = {
            "calificacion": 3,
            "comentario": "Falta servicio"
        }
        form = EvaluacionForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("servicio", form.errors)

    def test_labels_y_widgets(self):
        """Verificamos que los labels y widgets se configuraron bien."""
        form = EvaluacionForm()
        self.assertEqual(
            form.fields["servicio"].label,
            "Selecciona el servicio que deseas evaluar:"
        )
        self.assertEqual(
            form.fields["comentario"].widget.attrs["placeholder"],
            "¿Tienes algún comentario o sugerencia? (Opcional)"
        )
        self.assertEqual(
            form.fields["calificacion"].widget.__class__.__name__,
            "RadioSelect"
        )

    def test_choices_calificacion(self):
        """El campo calificación debe tener las opciones definidas en el modelo."""
        form = EvaluacionForm()
        self.assertEqual(form.fields["calificacion"].choices, CALIFICACION_CHOICES)
