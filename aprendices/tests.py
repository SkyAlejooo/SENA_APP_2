from django.test import TestCase, Client
from django.urls import reverse
from django.db import IntegrityError
from aprendices.models import Aprendiz
from aprendices.forms import AprendizForm

# Clase base reutilizable
class AprendizTestBase(TestCase):

    def setUp(self):
        self.aprendiz = Aprendiz.objects.create(
            documento_identidad='1054282639',
            nombre='Alejandro',
            apellido='Zapata',
            telefono='3208916055',
            correo='ftwgames884@gmail.com',
            fecha_nacimiento='2004-07-24',
            ciudad='Sogamoso',
            programa='Análisis y Desarrollo de Software'
        )

        self.client = Client()


class AprendizModelTest(AprendizTestBase):

    def test_aprendiz_se_crea_correctamente(self):
        aprendiz = Aprendiz.objects.get(documento_identidad='1054282639')
        self.assertEqual(aprendiz.nombre, 'Alejandro')
        self.assertEqual(aprendiz.apellido, 'Zapata')
        self.assertEqual(aprendiz.ciudad, 'Sogamoso')

    def test_str_retorna_nombre_y_apellido(self):
        self.assertEqual(str(self.aprendiz), 'Alejandro Zapata')

    def test_nombre_completo_concatena_correctamente(self):
        self.assertEqual(self.aprendiz.nombre_completo(), 'Alejandro Zapata')

    def test_documento_identidad_debe_ser_unico(self):
        with self.assertRaises(IntegrityError):
            Aprendiz.objects.create(
                documento_identidad='1054282639',  
                nombre='Otro',
                apellido='Usuario',
                correo='otro@email.com',
                fecha_nacimiento='1995-05-20',
                ciudad='Bogotá',
                programa='Sistemas'
            )

    def test_campos_opcionales_aceptan_null(self):
        aprendiz_minimo = Aprendiz.objects.create(
            documento_identidad='999999999',
            nombre='Maria',
            apellido='Gomez',
            correo='maria@email.com',
            fecha_nacimiento='2001-03-10',
            ciudad='Medellín',
            programa='Contabilidad'
        )
        self.assertIsNone(aprendiz_minimo.telefono)


class AprendizFormTest(TestCase):
    
    def get_datos_validos(self):
        return {
            'documento_identidad': '1098765432',
            'nombre': 'Laura',
            'apellido': 'García',
            'telefono': '3209876543',
            'correo': 'laura@sena.edu.co',
            'fecha_nacimiento': '2002-07-20',
            'ciudad': 'Medellín',
            'programa': 'Análisis y Desarrollo de Software',
        }

    def test_formulario_valido_con_datos_correctos(self):
        form = AprendizForm(data=self.get_datos_validos())
        self.assertTrue(form.is_valid(), msg=f'Errores: {form.errors}')

    def test_documento_con_letras_es_invalido(self):
        datos = self.get_datos_validos()
        datos['documento_identidad'] = 'ABC123456'
        form = AprendizForm(data=datos)
        self.assertFalse(form.is_valid())
        self.assertIn('documento_identidad', form.errors)

    def test_telefono_con_letras_es_invalido(self):
        datos = self.get_datos_validos()
        datos['telefono'] = 'abc1234567'
        form = AprendizForm(data=datos)
        self.assertFalse(form.is_valid())
        self.assertIn('telefono', form.errors)

    def test_telefono_con_menos_de_10_digitos_es_invalido(self):
        datos = self.get_datos_validos()
        datos['telefono'] = '31012345'
        form = AprendizForm(data=datos)
        self.assertFalse(form.is_valid())
        self.assertIn('telefono', form.errors)

    def test_correo_invalido_es_rechazado(self):
        datos = self.get_datos_validos()
        datos['correo'] = 'esto_no_es_un_correo'
        form = AprendizForm(data=datos)
        self.assertFalse(form.is_valid())
        self.assertIn('correo', form.errors)

    def test_campos_obligatorios_vacios_invalidan_formulario(self):
        form = AprendizForm(data={})
        self.assertFalse(form.is_valid())
        campos_requeridos = ['documento_identidad', 'nombre', 'apellido', 'correo', 'ciudad', 'programa']
        for campo in campos_requeridos:
            self.assertIn(campo, form.errors)


class AprendizViewsTest(AprendizTestBase):

    def test_lista_aprendices_responde_200(self):
        url = reverse('aprendices:lista_aprendices')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_lista_aprendices_usa_template_correcto(self):
        url = reverse('aprendices:lista_aprendices')
        response = self.client.get(url)
        self.assertTemplateUsed(response, 'lista_aprendices.html')

    def test_lista_aprendices_contiene_el_aprendiz_creado(self):
        url = reverse('aprendices:lista_aprendices')
        response = self.client.get(url)
        self.assertContains(response, 'Alejandro')
        self.assertContains(response, 'Zapata')

    def test_detalle_aprendiz_existente_responde_200(self):
        url = reverse('aprendices:detalle_aprendiz', args=[self.aprendiz.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'aprendiz_detail.html')  # <--- CORREGIDO
        self.assertContains(response, '1054282639')

    def test_crear_aprendiz_con_datos_validos_redirige(self):
        url = reverse('aprendices:crear_aprendiz')
        datos = {
            'documento_identidad': '5555555555',
            'nombre': 'Carlos',
            'apellido': 'López',
            'telefono': '3001112233',
            'correo': 'carlos@test.com',
            'fecha_nacimiento': '1999-11-05',
            'ciudad': 'Cali',
            'programa': 'Ingeniería de Sistemas',
        }
        response = self.client.post(url, data=datos)
        self.assertEqual(response.status_code, 302)  # Redirección después de crear
        self.assertTrue(
            Aprendiz.objects.filter(documento_identidad='5555555555').exists()
        )

    def test_crear_aprendiz_con_datos_invalidos_no_redirige(self):
        url = reverse('aprendices:crear_aprendiz')
        datos_invalidos = {
            'documento_identidad': 'INVALIDO',
            'nombre': '',
            'apellido': 'Test',
            'correo': 'test@test.com',
            'fecha_nacimiento': '2000-01-01',
            'ciudad': 'Bogotá',
            'programa': 'Programa Test',
        }
        response = self.client.post(url, data=datos_invalidos)
        self.assertEqual(response.status_code, 200)  # Vuelve al formulario con errores
        self.assertTemplateUsed(response, 'aprendiz_form.html')  # <--- CORREGIDO
        self.assertFalse(
            Aprendiz.objects.filter(documento_identidad='INVALIDO').exists()
        )

    def test_editar_aprendiz_actualiza_datos(self):
        url = reverse('aprendices:editar_aprendiz', args=[self.aprendiz.id])
        datos_actualizados = {
            'documento_identidad': '1054282639',
            'nombre': 'Juan Carlos',
            'apellido': 'Pérez',
            'telefono': '3001234567',
            'correo': 'juan.perez@test.com',
            'fecha_nacimiento': '2000-01-15',
            'ciudad': 'Barranquilla',
            'programa': 'Análisis y Desarrollo de Software',
        }
        response = self.client.post(url, data=datos_actualizados)
        self.assertEqual(response.status_code, 302)  # Redirección después de editar
        self.aprendiz.refresh_from_db()
        self.assertEqual(self.aprendiz.nombre, 'Juan Carlos')
        self.assertEqual(self.aprendiz.ciudad, 'Barranquilla')
        self.assertEqual(self.aprendiz.correo, 'juan.perez@test.com')

    def test_eliminar_aprendiz_lo_borra_de_la_bd(self):
        aprendiz_id = self.aprendiz.id
        url = reverse('aprendices:eliminar_aprendiz', args=[aprendiz_id])
        
        # GET - muestra confirmación
        response_get = self.client.get(url)
        self.assertEqual(response_get.status_code, 200)
        self.assertTemplateUsed(response_get, 'aprendiz_confirm_delete.html')
        
        # POST - elimina
        response_post = self.client.post(url)
        self.assertEqual(response_post.status_code, 302)  # Redirección después de eliminar
        self.assertFalse(
            Aprendiz.objects.filter(id=aprendiz_id).exists()
        )


class AprendizURLTest(TestCase):
    def test_url_lista_aprendices_resuelve_correctamente(self):
        url = reverse('aprendices:lista_aprendices')
        self.assertEqual(url, '/aprendices/')

    def test_url_crear_aprendiz_resuelve_correctamente(self):
        url = reverse('aprendices:crear_aprendiz')
        self.assertEqual(url, '/aprendices/crear/')

    def test_url_detalle_aprendiz_resuelve_correctamente(self):
        url = reverse('aprendices:detalle_aprendiz', args=[1])
        self.assertEqual(url, '/aprendices/aprendiz/1/')

    def test_url_editar_aprendiz_resuelve_correctamente(self):
        url = reverse('aprendices:editar_aprendiz', args=[1])
        self.assertEqual(url, '/aprendices/1/editar/')

    def test_url_eliminar_aprendiz_resuelve_correctamente(self):
        url = reverse('aprendices:eliminar_aprendiz', args=[1])
        self.assertEqual(url, '/aprendices/1/eliminar/')