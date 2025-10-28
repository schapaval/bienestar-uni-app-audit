from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from news.models import Noticia
from datetime import timedelta

User = get_user_model()

class NoticiaModelTest(TestCase):

    def setUp(self):
        # Crear usuario autor para las pruebas
        self.autor = User.objects.create_user(
            username='autor_test',
            email='autor@example.com',
            password='testpass123'
        )
        
        # Crear noticia de prueba
        self.noticia = Noticia.objects.create(
            titulo='Nueva Actualización del Sistema',
            descripcion='Se ha implementado una nueva actualización con mejoras en el rendimiento.',
            imagen_url='https://ejemplo.com/imagen.jpg',
            autor=self.autor,
            activa=True
        )

    def test_creacion_noticia(self):
        """Prueba la creación básica de una noticia"""
        self.assertEqual(self.noticia.titulo, 'Nueva Actualización del Sistema')
        self.assertEqual(self.noticia.descripcion, 'Se ha implementado una nueva actualización con mejoras en el rendimiento.')
        self.assertEqual(self.noticia.imagen_url, 'https://ejemplo.com/imagen.jpg')
        self.assertEqual(self.noticia.autor, self.autor)
        self.assertTrue(self.noticia.activa)
        self.assertIsNotNone(self.noticia.fecha_creacion)
        self.assertIsNotNone(self.noticia.fecha_actualizacion)

    def test_str_representation(self):
        """Prueba el método __str__ de la noticia"""
        self.assertEqual(str(self.noticia), 'Nueva Actualización del Sistema')

    def test_meta_attributes(self):
        """Prueba los atributos Meta del modelo"""
        self.assertEqual(Noticia._meta.verbose_name, "Noticia")
        self.assertEqual(Noticia._meta.verbose_name_plural, "Noticias")
        self.assertEqual(Noticia._meta.ordering, ['-fecha_creacion'])

    def test_tiene_imagen_property_with_image(self):
        """Prueba la propiedad tiene_imagen cuando hay imagen"""
        self.assertTrue(self.noticia.tiene_imagen)

    def test_tiene_imagen_property_without_image(self):
        """Prueba la propiedad tiene_imagen cuando no hay imagen"""
        noticia_sin_imagen = Noticia.objects.create(
            titulo='Noticia sin Imagen',
            descripcion='Descripción sin imagen',
            autor=self.autor
        )
        self.assertFalse(noticia_sin_imagen.tiene_imagen)

    def test_tiene_imagen_property_empty_string(self):
        """Prueba la propiedad tiene_imagen con string vacío"""
        noticia_imagen_vacia = Noticia.objects.create(
            titulo='Noticia con Imagen Vacía',
            descripcion='Descripción',
            imagen_url='',
            autor=self.autor
        )
        self.assertFalse(noticia_imagen_vacia.tiene_imagen)

    def test_tiene_imagen_property_none(self):
        """Prueba la propiedad tiene_imagen con None"""
        noticia_imagen_none = Noticia.objects.create(
            titulo='Noticia con Imagen None',
            descripcion='Descripción',
            imagen_url=None,
            autor=self.autor
        )
        self.assertFalse(noticia_imagen_none.tiene_imagen)

    def test_campos_obligatorios(self):
        """Prueba que los campos requeridos son obligatorios"""
        # Debería fallar sin título
        with self.assertRaises(Exception):
            Noticia.objects.create(
                descripcion='Descripción sin título',
                autor=self.autor
            )
        
        # Debería fallar sin descripción
        with self.assertRaises(Exception):
            Noticia.objects.create(
                titulo='Título sin descripción',
                autor=self.autor
            )
        
        # Debería fallar sin autor
        with self.assertRaises(Exception):
            Noticia.objects.create(
                titulo='Título sin autor',
                descripcion='Descripción sin autor'
            )

    def test_imagen_url_opcional(self):
        """Prueba que imagen_url es opcional"""
        noticia_sin_imagen = Noticia.objects.create(
            titulo='Noticia sin URL de Imagen',
            descripcion='Descripción sin imagen',
            autor=self.autor
        )
        self.assertIsNone(noticia_sin_imagen.imagen_url)

    def test_activa_default_value(self):
        """Prueba el valor por defecto del campo activa"""
        noticia_default = Noticia.objects.create(
            titulo='Noticia con Activa por Defecto',
            descripcion='Descripción',
            autor=self.autor
        )
        self.assertTrue(noticia_default.activa)

    def test_fecha_creacion_auto_now_add(self):
        """Prueba que fecha_creacion se establece automáticamente"""
        before_creation = timezone.now()
        nueva_noticia = Noticia.objects.create(
            titulo='Noticia para probar fecha creación',
            descripcion='Descripción',
            autor=self.autor
        )
        after_creation = timezone.now()
        
        self.assertIsNotNone(nueva_noticia.fecha_creacion)
        self.assertTrue(before_creation <= nueva_noticia.fecha_creacion <= after_creation)

    def test_fecha_actualizacion_auto_now(self):
        """Prueba que fecha_actualizacion se actualiza automáticamente"""
        # Crear noticia y guardar fecha inicial
        noticia = Noticia.objects.create(
            titulo='Noticia para probar actualización',
            descripcion='Descripción inicial',
            autor=self.autor
        )
        fecha_actualizacion_inicial = noticia.fecha_actualizacion
        
        # Esperar un poco y actualizar
        import time
        time.sleep(0.1)
        
        # Actualizar la noticia
        noticia.titulo = 'Título actualizado'
        noticia.save()
        
        # Verificar que fecha_actualizacion cambió
        self.assertGreater(noticia.fecha_actualizacion, fecha_actualizacion_inicial)

    def test_ordering_by_fecha_creacion_desc(self):
        """Prueba el ordenamiento por fecha_creacion descendente"""
        # Crear noticias en diferentes momentos
        noticia_antigua = Noticia.objects.create(
            titulo='Noticia Antigua',
            descripcion='Descripción antigua',
            autor=self.autor
        )
        
        # Forzar una fecha específica para la noticia antigua
        noticia_antigua.fecha_creacion = timezone.now() - timedelta(days=2)
        noticia_antigua.save()
        
        noticia_reciente = Noticia.objects.create(
            titulo='Noticia Reciente',
            descripcion='Descripción reciente',
            autor=self.autor
        )
        
        # Obtener noticias ordenadas
        noticias = Noticia.objects.all()
        
        # La más reciente debería ser la primera
        self.assertEqual(noticias[0], noticia_reciente)
        self.assertEqual(noticias[1], noticia_antigua)

    def test_relacion_autor(self):
        """Prueba la relación con el modelo User"""
        self.assertEqual(self.noticia.autor, self.autor)
        self.assertIn(self.noticia, self.autor.noticia_set.all())

    def test_campo_imagen_url_max_length(self):
        """Prueba la longitud máxima del campo imagen_url"""
        # URL muy larga debería ser aceptada (500 caracteres)
        long_url = 'https://ejemplo.com/' + 'a' * 475 + '.jpg'
        noticia_url_larga = Noticia.objects.create(
            titulo='Noticia con URL larga',
            descripcion='Descripción',
            imagen_url=long_url,
            autor=self.autor
        )
        self.assertEqual(noticia_url_larga.imagen_url, long_url)

    def test_campo_titulo_max_length(self):
        """Prueba la longitud máxima del campo título"""
        # Título de exactamente 200 caracteres debería funcionar
        titulo_largo = 'T' * 200
        noticia_titulo_largo = Noticia.objects.create(
            titulo=titulo_largo,
            descripcion='Descripción',
            autor=self.autor
        )
        self.assertEqual(noticia_titulo_largo.titulo, titulo_largo)

    def test_noticia_inactiva(self):
        """Prueba la creación de una noticia inactiva"""
        noticia_inactiva = Noticia.objects.create(
            titulo='Noticia Inactiva',
            descripcion='Esta noticia está desactivada',
            autor=self.autor,
            activa=False
        )
        self.assertFalse(noticia_inactiva.activa)

    def test_verbose_names(self):
        """Prueba que los verbose_names estén configurados correctamente"""
        field_verbose_names = {
            'titulo': 'Título',
            'descripcion': 'Descripción',
            'imagen_url': 'URL de la Imagen',
            'autor': 'Autor',
            'fecha_creacion': 'Fecha de creación',
            'fecha_actualizacion': 'Fecha de actualización',
            'activa': 'Activa'
        }
        
        for field_name, expected_verbose in field_verbose_names.items():
            field = Noticia._meta.get_field(field_name)
            self.assertEqual(field.verbose_name, expected_verbose)

    def test_help_text_imagen_url(self):
        """Prueba el texto de ayuda del campo imagen_url"""
        field = Noticia._meta.get_field('imagen_url')
        expected_help_text = "URL completa de la imagen (ej: 'https://ejemplo.com/imagen.jpg')"
        self.assertEqual(field.help_text, expected_help_text)


class NoticiaQuerySetTest(TestCase):
    """Pruebas para consultas comunes de Noticia"""

    def setUp(self):
        self.autor = User.objects.create_user(
            username='autor_queryset',
            email='autor@example.com',
            password='testpass123'
        )
        
        # Crear noticias de prueba con diferentes estados
        self.noticia_activa = Noticia.objects.create(
            titulo='Noticia Activa 1',
            descripcion='Descripción activa',
            autor=self.autor,
            activa=True
        )
        
        self.noticia_activa_2 = Noticia.objects.create(
            titulo='Noticia Activa 2',
            descripcion='Otra descripción activa',
            autor=self.autor,
            activa=True
        )
        
        self.noticia_inactiva = Noticia.objects.create(
            titulo='Noticia Inactiva',
            descripcion='Descripción inactiva',
            autor=self.autor,
            activa=False
        )

    def test_filter_activas(self):
        """Prueba el filtro de noticias activas"""
        noticias_activas = Noticia.objects.filter(activa=True)
        self.assertEqual(noticias_activas.count(), 2)
        self.assertIn(self.noticia_activa, noticias_activas)
        self.assertIn(self.noticia_activa_2, noticias_activas)
        self.assertNotIn(self.noticia_inactiva, noticias_activas)

    def test_filter_inactivas(self):
        """Prueba el filtro de noticias inactivas"""
        noticias_inactivas = Noticia.objects.filter(activa=False)
        self.assertEqual(noticias_inactivas.count(), 1)
        self.assertIn(self.noticia_inactiva, noticias_inactivas)
        self.assertNotIn(self.noticia_activa, noticias_inactivas)

    def test_ordering_reciente_primero(self):
        """Prueba que las noticias más recientes aparecen primero"""
        noticias = Noticia.objects.all()
        
        # Las noticias deberían estar ordenadas por fecha_creacion descendente
        for i in range(len(noticias) - 1):
            self.assertGreaterEqual(
                noticias[i].fecha_creacion, 
                noticias[i + 1].fecha_creacion
            )


class NoticiaIntegrationTest(TestCase):
    """Pruebas de integración para Noticia"""

    def test_noticia_with_different_authors(self):
        """Prueba noticias con diferentes autores"""
        autor1 = User.objects.create_user(
            username='autor1',
            email='autor1@example.com',
            password='testpass123'
        )
        
        autor2 = User.objects.create_user(
            username='autor2',
            email='autor2@example.com',
            password='testpass123'
        )
        
        noticia1 = Noticia.objects.create(
            titulo='Noticia Autor 1',
            descripcion='Descripción autor 1',
            autor=autor1
        )
        
        noticia2 = Noticia.objects.create(
            titulo='Noticia Autor 2',
            descripcion='Descripción autor 2',
            autor=autor2
        )
        
        # Verificar relaciones
        self.assertEqual(noticia1.autor, autor1)
        self.assertEqual(noticia2.autor, autor2)
        self.assertIn(noticia1, autor1.noticia_set.all())
        self.assertIn(noticia2, autor2.noticia_set.all())
        self.assertNotIn(noticia1, autor2.noticia_set.all())
        self.assertNotIn(noticia2, autor1.noticia_set.all())

    def test_noticia_completa_informacion(self):
        """Prueba una noticia con toda la información posible"""
        autor = User.objects.create_user(
            username='autor_completo',
            email='completo@example.com',
            password='testpass123'
        )
        
        noticia_completa = Noticia.objects.create(
            titulo='Noticia Completa de Prueba',
            descripcion='Esta es una noticia de prueba con todos los campos completados incluyendo una URL de imagen válida y estando activa.',
            imagen_url='https://ejemplo.com/imagen-completa.jpg',
            autor=autor,
            activa=True
        )
        
        # Verificar todos los campos
        self.assertEqual(noticia_completa.titulo, 'Noticia Completa de Prueba')
        self.assertIn('noticia de prueba', noticia_completa.descripcion)
        self.assertEqual(noticia_completa.imagen_url, 'https://ejemplo.com/imagen-completa.jpg')
        self.assertEqual(noticia_completa.autor, autor)
        self.assertTrue(noticia_completa.activa)
        self.assertTrue(noticia_completa.tiene_imagen)
        self.assertIsNotNone(noticia_completa.fecha_creacion)
        self.assertIsNotNone(noticia_completa.fecha_actualizacion)

