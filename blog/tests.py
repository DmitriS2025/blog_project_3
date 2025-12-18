from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Post, Comment, Profile
from .forms import PostForm, CommentForm, UserRegisterForm

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            email='test@example.com'
        )
        self.profile = Profile.objects.create(
            user=self.user,
            bio='Test bio',
            website='https://example.com'
        )
    
    def test_post_creation(self):
        post = Post.objects.create(
            title='Test Post',
            content='Test content for post',
            author=self.user,
            is_published=True
        )
        self.assertEqual(post.title, 'Test Post')
        self.assertEqual(post.author.username, 'testuser')
        self.assertTrue(post.is_published)
        self.assertEqual(str(post), 'Test Post')
    
    def test_comment_creation(self):
        post = Post.objects.create(
            title='Test Post',
            content='Test content',
            author=self.user
        )
        comment = Comment.objects.create(
            post=post,
            author=self.user,
            text='Test comment text'
        )
        self.assertEqual(comment.post.title, 'Test Post')
        self.assertEqual(comment.author.username, 'testuser')
        self.assertIn('Комментарий от', str(comment))
    
    def test_profile_creation(self):
        self.assertEqual(self.profile.user.username, 'testuser')
        self.assertEqual(self.profile.bio, 'Test bio')
        self.assertEqual(str(self.profile), 'testuser')

class ViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        # ВАЖНО: создаем профиль для пользователя
        Profile.objects.create(user=self.user)
        
        self.post = Post.objects.create(
            title='Test Post',
            content='Test content',
            author=self.user,
            is_published=True
        )
    
    def test_home_view(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/home.html')
        self.assertContains(response, 'Последние записи')
    
    def test_post_detail_view(self):
        response = self.client.get(reverse('post_detail', args=[self.post.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/post_detail.html')
        self.assertContains(response, 'Test Post')
    
    def test_login_required_views(self):
        # Проверка доступа к защищенным страницам без авторизации
        urls = [
            reverse('post_create'),
            reverse('profile'),
        ]
        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)  # Редирект на логин
        
        # Логинимся
        self.client.login(username='testuser', password='testpass123')
        
        # Теперь должен быть доступ
        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
    
    def test_registration_view(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'complexpassword123',
            'password2': 'complexpassword123'
        })
        self.assertEqual(response.status_code, 302)  # Редирект после успешной регистрации
        self.assertTrue(User.objects.filter(username='newuser').exists())

class FormTests(TestCase):
    def test_post_form_valid(self):
        form_data = {
            'title': 'Test Post Title',
            'content': 'Test content for the post',
            'is_published': True
        }
        form = PostForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_comment_form_valid(self):
        form_data = {'text': 'This is a test comment'}
        form = CommentForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_user_register_form_valid(self):
        form_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'TestPassword123',
            'password2': 'TestPassword123'
        }
        form = UserRegisterForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_user_register_form_invalid(self):
        form_data = {
            'username': 'newuser',
            'email': 'invalid-email',
            'password1': '123',
            'password2': '456'  # Пароли не совпадают
        }
        form = UserRegisterForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
        self.assertIn('password2', form.errors)

class AuthenticationTests(TestCase):
    def test_login_logout(self):
        # Создаем пользователя
        user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        # Создаем профиль для пользователя
        Profile.objects.create(user=user)
        
        # Тест логина (POST запрос)
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, 302)  # Редирект после успешного логина
        
        # Тест логаута - ВАЖНО: используем POST запрос
        response = self.client.post(reverse('logout'))
        self.assertEqual(response.status_code, 302)  # Редирект после логаута