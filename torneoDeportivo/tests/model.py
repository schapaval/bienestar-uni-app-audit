from django.test import TestCase
from torneoDeportivo.models import Equipo, Participante, Torneo, Partido, EventoPartido
from django.utils.text import slugify
from datetime import date, time

class TorneoModelTest(TestCase):
    def setUp(self):
        self.torneo = Torneo.objects.create(nombre="Copa Prueba")

    def test_slug_generado(self):
        self.assertEqual(self.torneo.slug, slugify(self.torneo.nombre))

    def test_str(self):
        self.assertEqual(str(self.torneo), "Copa Prueba")


class EquipoParticipanteTest(TestCase):
    def setUp(self):
        self.equipo = Equipo.objects.create(nombre="Equipo A")
        self.participante = Participante.objects.create(
            nombre="Jugador 1",
            equipo=self.equipo
        )

    def test_equipo_str(self):
        self.assertEqual(str(self.equipo), "Equipo A")

    def test_participante_str(self):
        self.assertEqual(str(self.participante), "Jugador 1 (Equipo A)")


class PartidoModelTest(TestCase):
    def setUp(self):
        self.equipo1 = Equipo.objects.create(nombre="Equipo A")
        self.equipo2 = Equipo.objects.create(nombre="Equipo B")
        self.torneo = Torneo.objects.create(nombre="Copa Test")
        self.partido = Partido.objects.create(
            torneo=self.torneo,
            equipo_local=self.equipo1,
            equipo_visitante=self.equipo2,
            fecha=date.today()
        )

    def test_str_partido(self):
        self.assertEqual(str(self.partido), f"{self.equipo1} vs {self.equipo2} - Fase de Grupos")


class EventoPartidoModelTest(TestCase):
    def setUp(self):
        self.equipo1 = Equipo.objects.create(nombre="Equipo A")
        self.equipo2 = Equipo.objects.create(nombre="Equipo B")
        self.participante = Participante.objects.create(nombre="Jugador 1", equipo=self.equipo1)
        self.torneo = Torneo.objects.create(nombre="Copa Test")
        self.partido = Partido.objects.create(
            torneo=self.torneo,
            equipo_local=self.equipo1,
            equipo_visitante=self.equipo2,
            fecha=date.today()
        )
        self.evento = EventoPartido.objects.create(
            partido=self.partido,
            participante=self.participante,
            tipo="Gol",
            minuto=23
        )

    def test_str_evento(self):
        expected = f"Gol de {self.participante.nombre} en {self.partido}"
        self.assertEqual(str(self.evento), expected)

    def test_asistencia_opcional(self):
        # Debe permitir crear evento con asistencia nula
        self.assertIsNone(self.evento.asistencia)
