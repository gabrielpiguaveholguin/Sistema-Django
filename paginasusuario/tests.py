from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import Tarea


class TareaTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('student', password='Test-pass-1948!')
        self.other = User.objects.create_user('other', password='Other-pass-1948!')

    def test_protected_routes(self):
        response = self.client.get(reverse('creartarea'))
        self.assertRedirects(response, '/sesion/?next=/tareas/crear/')

    def test_signup_and_logout(self):
        response = self.client.post(reverse('paginaregistrar'), {
            'username': 'newstudent', 'password1': 'Strong-demo-1948!',
            'password2': 'Strong-demo-1948!',
        })
        self.assertRedirects(response, reverse('paginatareas'))
        self.assertTrue(User.objects.filter(username='newstudent').exists())
        self.assertRedirects(self.client.post(reverse('cerrarsesion')), reverse('paginainicial'))

    def test_signin(self):
        response = self.client.post(reverse('paginasesion'), {
            'username': 'student', 'password': 'Test-pass-1948!',
        })
        self.assertRedirects(response, reverse('paginatareas'))

    def test_task_crud(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('creartarea'), {
            'titulo': 'Homework', 'descripcion': 'Django', 'importante': 'on',
        })
        self.assertRedirects(response, reverse('paginatareas'))
        tarea = Tarea.objects.get(user=self.user)
        self.assertTrue(tarea.importante)
        self.assertContains(self.client.get(reverse('paginatareas')), 'Homework')
        detail = reverse('detalletarea', args=[tarea.pk])
        self.assertContains(self.client.get(detail), 'Homework')
        self.client.post(detail, {'titulo': 'Updated homework', 'descripcion': 'Django'})
        tarea.refresh_from_db()
        self.assertEqual(tarea.titulo, 'Updated homework')
        self.client.post(reverse('completartarea', args=[tarea.pk]))
        tarea.refresh_from_db()
        self.assertIsNotNone(tarea.fecha_completada)
        self.assertNotContains(self.client.get(reverse('paginatareas')), 'Updated homework')
        self.assertContains(self.client.get(reverse('tareascompletadas')), 'Updated homework')
        self.client.post(reverse('eliminartarea', args=[tarea.pk]))
        self.assertFalse(Tarea.objects.filter(pk=tarea.pk).exists())

    def test_other_users_tasks_are_private(self):
        tarea = Tarea.objects.create(titulo='Private tarea', user=self.other)
        self.client.force_login(self.user)
        self.assertNotContains(self.client.get(reverse('paginatareas')), 'Private tarea')
        detail = reverse('detalletarea', args=[tarea.pk])
        self.assertEqual(self.client.get(detail).status_code, 404)
        self.assertEqual(self.client.post(detail, {'titulo': 'Changed'}).status_code, 404)
        for name in ('completartarea', 'eliminartarea'):
            self.assertEqual(self.client.post(reverse(name, args=[tarea.pk])).status_code, 404)
        self.assertTrue(Tarea.objects.filter(pk=tarea.pk, titulo='Private tarea', fecha_completada__isnull=True).exists())

    def test_mutating_routes_require_post(self):
        self.client.force_login(self.user)
        tarea = Tarea.objects.create(titulo='Homework', user=self.user)
        self.assertEqual(self.client.get(reverse('eliminartarea', args=[tarea.pk])).status_code, 405)
        self.assertEqual(self.client.get(reverse('completartarea', args=[tarea.pk])).status_code, 405)
        self.assertEqual(self.client.get(reverse('cerrarsesion')).status_code, 405)

    def test_invalid_signup(self):
        response = self.client.post(reverse('paginaregistrar'), {
            'username': 'invalidstudent', 'password1': 'Strong-demo-1948!',
            'password2': 'Different-demo-1948!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertFalse(User.objects.filter(username='invalidstudent').exists())

    def test_invalid_signin(self):
        response = self.client.post(reverse('paginasesion'), {
            'username': 'student', 'password': 'incorrect',
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_home_and_create_form(self):
        self.assertContains(self.client.get(reverse('paginainicial')), 'Bienvenido a mi sitio')
        self.client.force_login(self.user)
        self.assertContains(self.client.get(reverse('creartarea')), 'Crear tarea')
        response = self.client.post(reverse('creartarea'), {'titulo': ''})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertFalse(Tarea.objects.filter(user=self.user).exists())
