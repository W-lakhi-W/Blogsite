from pathlib import Path
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from myapp.models import BlogPost, Profile


class RegistrationMessageFlowTests(TestCase):
    def test_registration_success_message_is_consumed_before_logout(self):
        registration_response = self.client.post(
            reverse('sign_up'),
            {
                'first_name': 'Test',
                'last_name': 'User',
                'username': 'testuser',
                'email': 'test@example.com',
                'password1': 'SecurePass123!',
                'password2': 'SecurePass123!',
            },
        )

        self.assertEqual(registration_response.status_code, 302)
        self.assertEqual(registration_response.url, reverse('home_view'))

        home_response = self.client.get(reverse('home_view'))
        self.assertContains(home_response, 'User created successfully')

        logout_response = self.client.get(reverse('logout'))
        self.assertEqual(logout_response.status_code, 302)
        self.assertEqual(logout_response.url, reverse('login_view'))

        login_response = self.client.get(reverse('login_view'))
        self.assertNotContains(login_response, 'User created successfully')


class ProfilePhotoTests(TestCase):
    def test_owner_can_upload_photo_inline_and_default_photo_is_shown(self):
        user = get_user_model().objects.create_user(
            email='profile@example.com',
            password='SecurePass123!',
            username='profileuser',
        )
        Profile.objects.create(user=user, name='profileuser')
        self.client.force_login(user)

        profile_response = self.client.get(reverse('profile', args=[user.pk]))
        self.assertContains(profile_response, '/static/user.png')
        self.assertContains(profile_response, 'data-profile-photo-form')
        self.assertContains(profile_response, 'Upload photo')
        self.assertNotContains(profile_response, 'href="/change_photo"')

        photo_page_response = self.client.get(reverse('change_photo'))
        self.assertEqual(photo_page_response.status_code, 302)
        self.assertEqual(photo_page_response.url, reverse('profile', args=[user.pk]))

        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                image_path = Path(__file__).parent / 'static' / 'user.png'
                with image_path.open('rb') as image:
                    upload = SimpleUploadedFile(
                        'profile.png',
                        image.read(),
                        content_type='image/png',
                    )
                upload_response = self.client.post(
                    reverse('change_photo'),
                    {'photo_user': upload},
                )

                self.assertEqual(upload_response.status_code, 302)
                self.assertEqual(
                    upload_response.url,
                    reverse('profile', args=[user.pk]),
                )
                profile = Profile.objects.get(user=user)
                self.assertTrue(profile.profile_pic.name.startswith('profile_photos/'))

                updated_profile_response = self.client.get(
                    reverse('profile', args=[user.pk])
                )
                self.assertContains(updated_profile_response, 'Profile photo updated.')


class ActionNotificationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email='notify@example.com',
            password='SecurePass123!',
            username='notifyuser',
        )
        self.profile = Profile.objects.create(user=self.user, name='notifyuser')

    def test_login_and_logout_show_notifications(self):
        login_response = self.client.post(
            reverse('login_view'),
            {'email': 'notify@example.com', 'password': 'SecurePass123!'},
        )
        self.assertEqual(login_response.status_code, 302)

        home_response = self.client.get(reverse('home_view'))
        self.assertContains(home_response, 'Welcome back!')
        self.assertContains(home_response, 'data-notification-region')

        self.client.get(reverse('logout'))
        logged_out_response = self.client.get(reverse('login_view'))
        self.assertContains(logged_out_response, 'You have been signed out.')

    def test_like_and_unlike_return_notification_messages(self):
        post = BlogPost.objects.create(
            user=self.user,
            profile=self.profile,
            image='posts/story.png',
            blog_heading='A story worth reading',
            blog_content='A short story for the notification test.',
        )
        self.client.force_login(self.user)

        like_response = self.client.post(
            reverse('like', args=[post.pk]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(like_response.json()['message'], 'You liked this story.')
        self.assertTrue(like_response.json()['liked'])

        unlike_response = self.client.post(
            reverse('like', args=[post.pk]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(
            unlike_response.json()['message'],
            'You removed your like from this story.',
        )
        self.assertFalse(unlike_response.json()['liked'])

    def test_follow_and_unfollow_return_notification_messages(self):
        followed_user = get_user_model().objects.create_user(
            email='followed@example.com',
            password='SecurePass123!',
            username='followeduser',
        )
        Profile.objects.create(user=followed_user, name='followeduser')
        self.client.force_login(self.user)

        follow_response = self.client.post(
            reverse('follow', args=[followed_user.pk]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(
            follow_response.json()['message'],
            'You are now following followeduser.',
        )
        self.assertTrue(follow_response.json()['following'])

        unfollow_response = self.client.post(
            reverse('follow', args=[followed_user.pk]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(
            unfollow_response.json()['message'],
            'You unfollowed followeduser.',
        )
        self.assertFalse(unfollow_response.json()['following'])

    def test_story_page_can_follow_and_unfollow_the_author(self):
        story = BlogPost.objects.create(
            user=self.user,
            profile=self.profile,
            image='posts/follow-story.png',
            blog_heading='A story with a follow action',
            blog_content='A short story for the follow action test.',
        )
        reader = get_user_model().objects.create_user(
            email='storyreader@example.com',
            password='SecurePass123!',
            username='storyreader',
        )
        Profile.objects.create(user=reader, name='storyreader')
        self.client.force_login(reader)

        story_response = self.client.get(reverse('show_blog', args=[story.pk]))
        self.assertContains(story_response, 'data-follow-form')
        self.assertContains(story_response, 'Follow')
        self.assertContains(
            story_response,
            reverse('follow', args=[self.user.pk]),
        )

        follow_response = self.client.post(
            reverse('follow', args=[self.user.pk]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertTrue(follow_response.json()['following'])

        followed_story_response = self.client.get(
            reverse('show_blog', args=[story.pk])
        )
        self.assertContains(followed_story_response, 'Following')

        unfollow_response = self.client.post(
            reverse('follow', args=[self.user.pk]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertFalse(unfollow_response.json()['following'])

    def test_discover_cards_offer_follow_for_other_authors_only(self):
        followed_user = get_user_model().objects.create_user(
            email='discover-author@example.com',
            password='SecurePass123!',
            username='discoverauthor',
        )
        followed_profile = Profile.objects.create(
            user=followed_user,
            name='discoverauthor',
        )
        BlogPost.objects.create(
            user=self.user,
            profile=self.profile,
            image='posts/own-discover-story.png',
            blog_heading='A story by the current reader',
            blog_content='The current reader should not have a follow button.',
        )
        BlogPost.objects.create(
            user=followed_user,
            profile=followed_profile,
            image='posts/other-discover-story.png',
            blog_heading='A story by another reader',
            blog_content='Another reader should have a follow button.',
        )
        self.client.force_login(self.user)

        response = self.client.get(reverse('home_view'))

        self.assertContains(response, 'data-follow-form', count=1)
        self.assertContains(
            response,
            f'data-follow-user="{followed_user.pk}"',
        )
        self.assertContains(response, 'Follow')

    def test_profile_counts_open_followers_and_following_lists(self):
        related_user = get_user_model().objects.create_user(
            email='connection@example.com',
            password='SecurePass123!',
            username='connectionuser',
        )
        related_profile = Profile.objects.create(
            user=related_user,
            name='connectionuser',
        )
        self.profile.followers.add(related_user)
        self.profile.following.add(related_user)
        related_profile.followers.add(self.user)
        related_profile.following.add(self.user)
        self.client.force_login(self.user)

        profile_response = self.client.get(
            reverse('profile', args=[self.user.pk])
        )
        self.assertContains(
            profile_response,
            reverse('profile_followers', args=[self.user.pk]),
        )
        self.assertContains(
            profile_response,
            reverse('profile_following', args=[self.user.pk]),
        )

        followers_response = self.client.get(
            reverse('profile_followers', args=[self.user.pk])
        )
        following_response = self.client.get(
            reverse('profile_following', args=[self.user.pk])
        )
        self.assertContains(followers_response, 'connectionuser')
        self.assertContains(following_response, 'connectionuser')

    def test_publishing_story_shows_notification(self):
        self.client.force_login(self.user)

        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                image_path = Path(__file__).parent / 'static' / 'user.png'
                with image_path.open('rb') as image:
                    upload = SimpleUploadedFile(
                        'story.png',
                        image.read(),
                        content_type='image/png',
                    )
                publish_response = self.client.post(
                    reverse('blog_post_view'),
                    {
                        'blog_heading': 'A story shared with the community',
                        'blog_content': 'This story is used to verify notifications.',
                        'blog_pic': upload,
                    },
                )

                self.assertEqual(publish_response.status_code, 302)
                self.assertEqual(publish_response.url, reverse('blog_post_view'))

                form_response = self.client.get(reverse('blog_post_view'))
                self.assertContains(
                    form_response,
                    'Your story has been published.',
                )


class BlogManagementTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email='author@example.com',
            password='SecurePass123!',
            username='author',
        )
        self.profile = Profile.objects.create(user=self.user, name='author')
        self.post = BlogPost.objects.create(
            user=self.user,
            profile=self.profile,
            image='posts/cover.png',
            blog_heading='An original story title',
            blog_content='A' * 600,
        )
        self.client.force_login(self.user)

    def test_owner_can_edit_story_and_keep_existing_cover(self):
        edit_url = reverse('edit_blog', args=[self.post.pk])
        edit_page = self.client.get(edit_url)
        self.assertContains(edit_page, 'Edit your story')
        self.assertContains(edit_page, 'Current cover')

        profile_page = self.client.get(reverse('profile', args=[self.user.pk]))
        self.assertContains(profile_page, 'Edit')
        self.assertContains(profile_page, 'Delete')

        response = self.client.post(
            edit_url,
            {
                'blog_heading': 'An updated story title',
                'blog_content': 'B' * 650,
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('show_blog', args=[self.post.pk]))
        self.post.refresh_from_db()
        self.assertEqual(self.post.blog_heading, 'An updated story title')
        self.assertEqual(self.post.blog_content, 'B' * 650)
        self.assertEqual(self.post.image.name, 'posts/cover.png')

        story_page = self.client.get(reverse('show_blog', args=[self.post.pk]))
        self.assertContains(story_page, 'Story updated successfully.')
        self.assertContains(story_page, 'Edit')
        self.assertNotContains(story_page, 'data-follow-form')

    def test_owner_can_replace_cover_image(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                image_path = Path(__file__).parent / 'static' / 'user.png'
                with image_path.open('rb') as image:
                    replacement = SimpleUploadedFile(
                        'replacement.png',
                        image.read(),
                        content_type='image/png',
                    )

                response = self.client.post(
                    reverse('edit_blog', args=[self.post.pk]),
                    {
                        'blog_heading': self.post.blog_heading,
                        'blog_content': self.post.blog_content,
                        'image': replacement,
                    },
                )

                self.assertEqual(response.status_code, 302)
                self.post.refresh_from_db()
                self.assertTrue(self.post.image.name.startswith('posts/'))
                self.assertTrue(
                    (Path(media_root) / self.post.image.name).exists()
                )

    def test_duplicate_story_title_returns_form_error(self):
        BlogPost.objects.create(
            user=self.user,
            profile=self.profile,
            image='posts/another-cover.png',
            blog_heading='Another original story',
            blog_content='C' * 600,
        )

        response = self.client.post(
            reverse('edit_blog', args=[self.post.pk]),
            {
                'blog_heading': 'Another original story',
                'blog_content': 'D' * 650,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already exists')
        self.post.refresh_from_db()
        self.assertEqual(self.post.blog_heading, 'An original story title')

    def test_other_users_cannot_edit_or_delete_story(self):
        other_user = get_user_model().objects.create_user(
            email='reader@example.com',
            password='SecurePass123!',
            username='reader',
        )
        Profile.objects.create(user=other_user, name='reader')
        self.client.force_login(other_user)

        edit_response = self.client.get(reverse('edit_blog', args=[self.post.pk]))
        delete_response = self.client.post(reverse('delete_blog', args=[self.post.pk]))

        self.assertEqual(edit_response.status_code, 404)
        self.assertEqual(delete_response.status_code, 404)
        self.assertTrue(BlogPost.objects.filter(pk=self.post.pk).exists())

    def test_owner_deletes_story_with_post_request(self):
        delete_url = reverse('delete_blog', args=[self.post.pk])
        self.assertEqual(self.client.get(delete_url).status_code, 405)

        response = self.client.post(delete_url)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('profile', args=[self.user.pk]))
        self.assertFalse(BlogPost.objects.filter(pk=self.post.pk).exists())

        profile_response = self.client.get(reverse('profile', args=[self.user.pk]))
        self.assertContains(profile_response, 'Story deleted successfully.')
