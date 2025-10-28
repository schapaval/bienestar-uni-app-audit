from django.test import TestCase
from django.urls import reverse
from torneoDeportivo.models import Torneo, Equipo, Participante, Partido, EventoPartido
from datetime import date, time

class TorneoManagerViewTest(TestCase):
    def setUp(self):
        # Crear datos iniciales
        self.torneo = Torneo.objects.create(nombre="Copa Test")
        self.equipo1 = Equipo.objects.create(nombre="Equipo 1")
        self.equipo2 = Equipo.objects.create(nombre="Equipo 2")
        self.participante1 = Participante.objects.create(nombre="Jugador 1", equipo=self.equipo1)
        self.participante2 = Participante.objects.create(nombre="Jugador 2", equipo=self.equipo2)
        self.partido = Partido.objects.create(
            torneo=self.torneo,
            equipo_local=self.equipo1,
            equipo_visitante=self.equipo2,
            fecha=date.today(),
            hora=time(15, 0),
            estado='Programado',
            fase='Fase de Grupos'
        )

    # --- Test GET ---
    def test_get_manager_view(self):
        response = self.client.get(reverse('torneo_manager'))  # Ajusta el nombre de la URL
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'torneoDeportivo/torneo_manager.html')
        self.assertIn('torneos', response.context)
        self.assertIn('equipos', response.context)
        self.assertIn('participantes_por_equipo_json', response.context)

    # --- Test POST: Crear Torneo ---
    def test_post_create_torneo(self):
        data = {
            'action': 'create_torneo',
            'nombre': 'Copa Nueva',
            'etapa_actual': 'Fase Final'
        }
        response = self.client.post(reverse('torneo_manager'), data)
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(
            str(response.content, encoding='utf8'),
            {'status': 'success', 'message': 'Torneo "Copa Nueva" creado con éxito. Actualiza para ver el cambio.'}
        )
        self.assertTrue(Torneo.objects.filter(nombre="Copa Nueva").exists())

    # --- Test POST: Crear Equipo ---
    def test_post_create_equipo(self):
        data = {
            'action': 'create_equipo',
            'nombre': 'Equipo Test',
            'logo_url': 'http://logo.com/logo.png'
        }
        response = self.client.post(reverse('torneo_manager'), data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Equipo.objects.filter(nombre='Equipo Test').exists())

    # --- Test POST: Crear Participante ---
    def test_post_create_participante(self):
        data = {
            'action': 'create_participante',
            'nombre': 'Jugador Test',
            'equipo': self.equipo1.id,
            'foto_url': 'http://foto.com/jugador.png'
        }
        response = self.client.post(reverse('torneo_manager'), data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Participante.objects.filter(nombre='Jugador Test').exists())

    # --- Test POST: Crear Evento ---
    def test_post_create_evento(self):
        data = {
            'action': 'create_evento',
            'partido': self.partido.id,
            'participante': self.participante1.id,
            'tipo': 'Gol',
            'minuto': 23,
        }
        response = self.client.post(reverse('torneo_manager'), data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(EventoPartido.objects.filter(participante=self.participante1, tipo='Gol').exists())

    # --- Test POST: Acción no reconocida ---
    def test_post_invalid_action(self):
        data = {'action': 'invalid_action'}
        response = self.client.post(reverse('torneo_manager'), data)
        self.assertEqual(response.status_code, 400)
        self.assertJSONEqual(
            str(response.content, encoding='utf8'),
            {'status': 'error', 'message': 'Acción no reconocida.'}
        )
