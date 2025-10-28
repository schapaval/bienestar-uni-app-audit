from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages
from cad.models import ActividadCAD, HorarioActividadCAD, InscripcionCAD

User = get_user_model()

class CADViewsTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="estudiante_test",
            email="estudiante@example.com",
            password="testpass123"
        )
        self.cadi_user = User.objects.create_user(
            username="cadi_user",
            email="cadi@example.com",
            password="testpass123"
        )
        # Simular que es colaborador (necesitarías implementar es_colaborador)
        self.cadi_user.es_colaborador = lambda: True
        
        self.actividad = ActividadCAD.objects.create(
            nombre="Danza Contemporánea",
            tipo="Artistica",
            descripcion="Clases de danza contemporánea",
            imagen_url="cad/img/danza.jpg"
        )
        self.horario = HorarioActividadCAD.objects.create(
            actividad=self.actividad,
            dia="Miércoles",
            horario="16:00 - 18:00",
            espacio="Sala de Danza",
            profesor="Laura Méndez"
        )

    # ==========================================================================
    # VISTAS PÚBLICAS
    # ==========================================================================

    def test_lista_actividades_view(self):
        """Prueba la vista de lista de actividades"""
        response = self.client.get(reverse('cad:lista_actividades'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cad/index.html')
        self.assertIn('artisticas', response.context)
        self.assertIn('deportivas', response.context)
        self.assertIn('otros', response.context)

    def test_detalle_actividad_view(self):
        """Prueba la vista de detalle de actividad"""
        response = self.client.get(reverse('cad:detalle_actividad', args=[self.actividad.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cad/detalle.html')
        self.assertEqual(response.context['actividad'], self.actividad)
        self.assertIn('horarios', response.context)

    def test_detalle_actividad_con_horarios_inscritos(self):
        """Prueba que los horarios inscritos se identifican correctamente"""
        # Crear una inscripción
        InscripcionCAD.objects.create(
            estudiante=self.user,
            horario=self.horario
        )
        
        self.client.login(username="estudiante_test", password="testpass123")
        response = self.client.get(reverse('cad:detalle_actividad', args=[self.actividad.id]))
        
        self.assertIn(self.horario.id, response.context['horarios_inscritos_ids'])

    # ==========================================================================
    # VISTAS DE INSCRIPCIÓN
    # ==========================================================================

    def test_inscribir_horario_success(self):
        """Prueba inscripción exitosa a un horario"""
        self.client.login(username="estudiante_test", password="testpass123")
        
        response = self.client.post(reverse('cad:inscribir_horario', args=[self.horario.id]))
        
        self.assertEqual(response.status_code, 302)  # Redirect
        self.assertTrue(InscripcionCAD.objects.filter(
            estudiante=self.user, 
            horario=self.horario
        ).exists())
        
        # Verificar mensaje de éxito
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any('Inscripción exitosa' in str(message) for message in messages))

    def test_inscribir_horario_duplicado(self):
        """Prueba intentar inscribirse dos veces al mismo horario"""
        self.client.login(username="estudiante_test", password="testpass123")
        
        # Primera inscripción
        self.client.post(reverse('cad:inscribir_horario', args=[self.horario.id]))
        
        # Segunda inscripción (debería fallar)
        response = self.client.post(reverse('cad:inscribir_horario', args=[self.horario.id]))
        
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any('Ya estás inscrito' in str(message) for message in messages))

    def test_inscribir_horario_sin_autenticar(self):
        """Prueba que usuarios no autenticados no pueden inscribirse"""
        response = self.client.post(reverse('cad:inscribir_horario', args=[self.horario.id]))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    # ==========================================================================
    # VISTAS DE PERFIL
    # ==========================================================================

    def test_mis_inscripciones_view(self):
        """Prueba la vista de mis inscripciones"""
        # Crear una inscripción para el usuario
        inscripcion = InscripcionCAD.objects.create(
            estudiante=self.user,
            horario=self.horario
        )
        
        self.client.login(username="estudiante_test", password="testpass123")
        response = self.client.get(reverse('cad:mis_inscripciones'))
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cad/mis_inscripciones.html')
        self.assertIn('inscripciones', response.context)
        self.assertIn(inscripcion, response.context['inscripciones'])

    def test_mis_inscripciones_sin_autenticar(self):
        """Prueba acceso a mis_inscripciones sin autenticar"""
        response = self.client.get(reverse('cad:mis_inscripciones'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    # ==========================================================================
    # VISTAS DE GESTIÓN (CAD MANAGER)
    # ==========================================================================

    def test_cad_manager_view_get(self):
        """Prueba GET a cad_manager_view"""
        self.client.login(username="cadi_user", password="testpass123")
        response = self.client.get(reverse('cad:cad_manager'))
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cad/actividad_manager.html')
        self.assertIn('actividades', response.context)
        self.assertIn('ACTIVIDAD_TIPO_CHOICES', response.context)
        self.assertIn('DIA_CHOICES', response.context)

    def test_create_actividad_success(self):
        """Prueba creación exitosa de actividad"""
        self.client.login(username="cadi_user", password="testpass123")
        
        data = {
            'action': 'create_actividad',
            'nombre': 'Nueva Actividad Test',
            'tipo': 'Deportiva',
            'descripcion': 'Descripción de prueba',
            'imagen_url': 'cad/img/test.jpg'
        }
        
        response = self.client.post(reverse('cad:cad_manager'), data)
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(ActividadCAD.objects.filter(nombre='Nueva Actividad Test').exists())

    def test_create_actividad_missing_fields(self):
        """Prueba creación de actividad con campos faltantes"""
        self.client.login(username="cadi_user", password="testpass123")
        
        data = {
            'action': 'create_actividad',
            'nombre': 'Actividad Incompleta',
            # Faltan otros campos obligatorios
        }
        
        response = self.client.post(reverse('cad:cad_manager'), data)
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('Faltan campos obligatorios', response.json()['message'])

    def test_create_horario_success(self):
        """Prueba creación exitosa de horario"""
        self.client.login(username="cadi_user", password="testpass123")
        
        data = {
            'action': 'create_horario',
            'actividad': self.actividad.id,
            'dia': 'Viernes',
            'horario': '14:00 - 16:00',
            'espacio': 'Cancha Principal',
            'profesor': 'Profesor Test'
        }
        
        response = self.client.post(reverse('cad:cad_manager'), data)
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(HorarioActividadCAD.objects.filter(
            actividad=self.actividad, 
            dia='Viernes'
        ).exists())

    def test_create_horario_actividad_inexistente(self):
        """Prueba creación de horario con actividad inexistente"""
        self.client.login(username="cadi_user", password="testpass123")
        
        data = {
            'action': 'create_horario',
            'actividad': 999,  # ID inexistente
            'dia': 'Viernes',
            'horario': '14:00 - 16:00',
            'espacio': 'Cancha Principal',
            'profesor': 'Profesor Test'
        }
        
        response = self.client.post(reverse('cad:cad_manager'), data)
        
        self.assertEqual(response.status_code, 404)
        self.assertIn('La actividad seleccionada no existe', response.json()['message'])

    # ==========================================================================
    # VISTAS DE EDICIÓN (SOLO CADI)
    # ==========================================================================

    def test_lista_edicion_actividades_sin_permisos(self):
        """Prueba acceso a lista_edicion_actividades sin permisos CADI"""
        self.client.login(username="estudiante_test", password="testpass123")
        
        response = self.client.get(reverse('cad:lista_edicion_actividades'))
        
        self.assertEqual(response.status_code, 302)  # Redirect
        # Verificar que redirige a la lista normal de actividades

    def test_eliminar_horario_sin_permisos(self):
        """Prueba eliminar horario sin permisos CADI"""
        self.client.login(username="estudiante_test", password="testpass123")
        
        response = self.client.post(reverse('cad:eliminar_horario', args=[self.horario.id]))
        
        self.assertEqual(response.status_code, 403)
        self.assertIn('No tienes permisos', response.json()['message'])

    def test_eliminar_actividad_sin_permisos(self):
        """Prueba eliminar actividad sin permisos CADI"""
        self.client.login(username="estudiante_test", password="testpass123")
        
        response = self.client.post(reverse('cad:eliminar_actividad', args=[self.actividad.id]))
        
        self.assertEqual(response.status_code, 403)
        self.assertIn('No tienes permisos', response.json()['message'])

    # ==========================================================================
    # PRUEBAS DE ACCIONES NO VÁLIDAS
    # ==========================================================================

    def test_cad_manager_post_accion_invalida(self):
        """Prueba POST con acción no válida a cad_manager"""
        self.client.login(username="cadi_user", password="testpass123")
        
        data = {
            'action': 'accion_invalida'
        }
        
        response = self.client.post(reverse('cad:cad_manager'), data)
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('Acción no válida', response.json()['message'])
