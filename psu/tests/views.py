from django.test import TestCase, Client
from django.urls import reverse
from datetime import date, timedelta
from psu.models import ActividadPSU

class ActividadPSUViewsTest(TestCase):

    def setUp(self):
        self.client = Client()
        # Crear actividades de prueba
        self.actividad_pasada = ActividadPSU.objects.create(
            nombre_actividad="Actividad Pasada",
            fecha=date.today() - timedelta(days=5),
            descripcion="Actividad que ya pasó",
            nombre_coordinador="Coordinador 1",
            email_coordinador="coordinador1@example.com"
        )
        self.actividad_futura = ActividadPSU.objects.create(
            nombre_actividad="Actividad Futura",
            fecha=date.today() + timedelta(days=5),
            descripcion="Actividad que viene",
            nombre_coordinador="Coordinador 2",
            email_coordinador="coordinador2@example.com"
        )

    def test_lista_actividades_view(self):
        """Prueba que la vista lista_actividades separa actividades futuras y pasadas."""
        response = self.client.get(reverse('psu:lista_actividades'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('proximas', response.context)
        self.assertIn('pasadas', response.context)
        # Verificar que las actividades estén en la categoría correcta
        self.assertIn(self.actividad_futura, response.context['proximas'])
        self.assertIn(self.actividad_pasada, response.context['pasadas'])

    def test_detalle_actividad_view(self):
        """Prueba que detalle_actividad devuelve correctamente la actividad."""
        response = self.client.get(reverse('psu:detalle_actividad', args=[self.actividad_futura.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['actividad'], self.actividad_futura)

    def test_actividad_manager_get(self):
        """Prueba que GET a actividad_manager_view devuelve la plantilla de gestión."""
        response = self.client.get(reverse('psu:actividad_manager'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'psu/actividad_manager.html')

    def test_actividad_manager_post_creacion_exitosa(self):
        """Prueba la creación exitosa de una actividad mediante POST."""
        data = {
            'action': 'create_actividad_psu',
            'nombre_actividad': 'Nueva Actividad',
            'fecha': date.today().isoformat(),
            'descripcion': 'Descripción de prueba',
            'nombre_coordinador': 'Coordinador X',
            'email_coordinador': 'correo@example.com'
        }
        response = self.client.post(reverse('psu:actividad_manager'), data)
        self.assertEqual(response.status_code, 201)
        self.assertJSONEqual(
            response.content,
            {'message': f'Actividad "Nueva Actividad" creada con éxito.'}
        )
        # Verificar que realmente se creó
        self.assertTrue(ActividadPSU.objects.filter(nombre_actividad='Nueva Actividad').exists())

    def test_actividad_manager_post_error_fecha_invalida(self):
        """Prueba que POST con fecha inválida devuelve error."""
        data = {
            'action': 'create_actividad_psu',
            'nombre_actividad': 'Actividad Errónea',
            'fecha': '2025-99-99',  # Fecha inválida
            'descripcion': 'Descripción',
            'nombre_coordinador': 'Coordinador X',
            'email_coordinador': 'correo@example.com'
        }
        response = self.client.post(reverse('psu:actividad_manager'), data)
        self.assertEqual(response.status_code, 400)
        self.assertIn('Formato de fecha no válido', response.json()['message'])

    def test_actividad_manager_post_campo_faltante(self):
        """Prueba que POST sin un campo obligatorio devuelve error."""
        data = {
            'action': 'create_actividad_psu',
            'fecha': date.today().isoformat(),
            'descripcion': 'Descripción',
            'nombre_coordinador': 'Coordinador X',
            'email_coordinador': 'correo@example.com'
        }  # Falta 'nombre_actividad'
        response = self.client.post(reverse('psu:actividad_manager'), data)
        self.assertEqual(response.status_code, 400)
        self.assertIn('El campo "Nombre Actividad" es obligatorio', response.json()['message'])
