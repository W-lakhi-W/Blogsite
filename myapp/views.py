from django.shortcuts import render,redirect,get_object_or_404
from myapp.models import User,Profile,BlogPost
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login ,logout ,authenticate
from django.forms import ImageField
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_POST
from django.db.models import Count
from django.http import JsonResponse
from myapp.forms import BlogPostEditForm
# Create your views here.

@cache_control(no_cache=True,must_revalidate=True,no_store=True)
def landing_view(request):
    if request.user.is_authenticated:
        return redirect('home_view')

    latest_posts = list(
        BlogPost.objects.select_related('user', 'profile')
        .order_by('-uploaded_on', '-blog_id')[:3]
    )
    return render(request, 'landing.html', {
        'recent_posts': latest_posts,
        'story_count': BlogPost.objects.count(),
        'member_count': User.objects.count(),
    })


@cache_control(no_cache=True,must_revalidate=True,no_store=True)
def sign_up_view(request):
    if request.user.is_authenticated:
        return redirect('home_view')
    if request.method == 'POST':
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        username = request.POST['username']
        email = request.POST['email']
        password1 = request.POST['password1']
        password2 = request.POST['password2']
        if password1 == password2:
            if User.objects.filter(username=username).exists():
                messages.info(request,'Username already taken')
                return redirect('sign_up')
            elif User.objects.filter(email=email).exists():
                messages.info(request,'Email already taken')
                return redirect('sign_up')
            else:
                profile1 = User.objects.create_user(first_name=first_name,last_name=last_name,username=username,password=password1,email=email)
                profile1.save()
                messages.success(request,'User created successfully')

                profile2 = Profile.objects.create(user=profile1,name=username)
                profile2.save()

                user = authenticate(email=email,password=password1)

                if user is not None:
                    login(request,user)
                    return redirect('home_view')
                
                return redirect('login')
        else:
            messages.info(request,'Passwords are not matched')
            return render(request,'user_register.html')
    else:
        return render(request,'user_register.html')

@cache_control(no_cache=True,must_revalidate=True,no_store=True)
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home_view')
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
            
        user = authenticate(email=email,password=password)

        if user is not None:
            login(request,user)
            messages.success(request, 'Welcome back!')
            return redirect('home_view')
        else:
            messages.error(request,'Invalid password/email')
            return redirect('login_view')
    else:
        return render(request,'user_login.html')

@cache_control(no_cache=True,must_revalidate=True,no_store=True)
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been signed out.')
    return redirect('login_view')


@cache_control(no_cache=True,must_revalidate=True,no_store=True)    
@login_required(login_url='login_view')
def home_view(request):
    data = BlogPost.objects.all()
    current_user = Profile.objects.get_or_create(user=request.user)
    return render(request,'home.html',{'data':data,'current_user':current_user})

@cache_control(no_cache=True,must_revalidate=True,no_store=True)
@login_required(login_url='login_view')
def profile(request,id):
    if request.user.id == id:
        user_profile = get_object_or_404(Profile, user=request.user)
        total_posts = BlogPost.objects.filter(user=request.user.id)
        return render(request,'profile.html',{'profile':user_profile,'total_posts':total_posts.count(),'all_posts':total_posts})

    else:
        user_profile = get_object_or_404(Profile, user_id=id)
        total_posts = BlogPost.objects.filter(user=id)
        return render(request,'profile.html',{'profile':user_profile,'total_posts':total_posts.count(),'all_posts':total_posts})


@cache_control(no_cache=True,must_revalidate=True,no_store=True)
@login_required(login_url='login_view')
def profile_connections(request, id, relationship):
    user_profile = get_object_or_404(Profile, user_id=id)
    if relationship == 'followers':
        related_users = user_profile.followers.all()
    else:
        related_users = user_profile.following.all()

    connection_profiles = (
        Profile.objects.filter(user__in=related_users)
        .select_related('user')
        .order_by('name')
    )
    return render(request, 'profile_connections.html', {
        'profile': user_profile,
        'connection_profiles': connection_profiles,
        'connection_type': relationship,
    })


@cache_control(no_cache=True,must_revalidate=True,no_store=True)
@login_required(login_url='login_view')
def like_view(request,id):
    if request.method != 'POST':
        return JsonResponse({'message': 'A POST request is required.'}, status=405)

    blog_post = get_object_or_404(BlogPost, blog_id=id)
    is_liked = blog_post.likes.filter(pk=request.user.pk).exists()
    if is_liked:
        blog_post.likes.remove(request.user)
        message = 'You removed your like from this story.'
    else:
        blog_post.likes.add(request.user)
        message = 'You liked this story.'

    is_liked = not is_liked
    data = {
        'value': 'Like' if is_liked else 'Unlike',
        'liked': is_liked,
        'total_likes': blog_post.likes.count(),
        'message': message,
    }
    return JsonResponse(data)

@cache_control(no_cache=True,must_revalidate=True,no_store=True)
@login_required(login_url='login_view')
def follow_view(request,id):
    if request.user.id == id:
        return redirect('home_view')
    if request.method == 'POST':
        login_profile = get_object_or_404(Profile, user=request.user)
        follow_profile = get_object_or_404(Profile, user_id=id)
        is_following = follow_profile.followers.filter(pk=request.user.pk).exists()
        if is_following:
            follow_profile.followers.remove(request.user)
            login_profile.following.remove(follow_profile.user)
            message = f'You unfollowed {follow_profile.name}.'
        else:
            login_profile.following.add(follow_profile.user)
            follow_profile.followers.add(request.user)
            message = f'You are now following {follow_profile.name}.'

        is_following = not is_following
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'following': is_following,
                'followers_count': follow_profile.followers.count(),
                'message': message,
            })

        messages.success(request, message)
    return redirect('home_view')

@cache_control(no_cache=True,must_revalidate=True,no_store=True)
@login_required(login_url='login_view')
def post_view(request):
    if request.method == 'POST':
        blog_heading = request.POST['blog_heading']
        blog_image = request.FILES['blog_pic']
        blog_content = request.POST['blog_content']
        prof = Profile.objects.get(user=request.user)
        data = BlogPost.objects.create(user = request.user,image=blog_image,blog_heading=blog_heading,blog_content=blog_content,profile=prof)
        data.save()
        messages.success(request, 'Your story has been published.')
        return redirect('blog_post_view')
    else:
        return render(request,'upload_blog.html')



@cache_control(no_cache=True,must_revalidate=True,no_store=True)
@login_required(login_url='login_view')
def search_view(request):
    search_word = request.GET.get('search', '').strip()
    if not search_word:
        return redirect('home_view')
    search_result = BlogPost.objects.filter(blog_heading__startswith=search_word)
    return render(request,'search.html',{'search_result':search_result})


@cache_control(no_cache=True,must_revalidate=True,no_store=True)
@login_required(login_url='login_view')
def show_blog(request,id):
    blog = BlogPost.objects.filter(blog_id = id)
    return render(request,'blog_view.html',{'blog':blog})


@cache_control(no_cache=True,must_revalidate=True,no_store=True)
@login_required(login_url='login_view')
def edit_blog_view(request, id):
    blog = get_object_or_404(BlogPost, blog_id=id, user=request.user)
    if request.method == 'POST':
        form = BlogPostEditForm(request.POST, request.FILES, instance=blog)
        if form.is_valid():
            old_image_name = blog.image.name
            image_storage = blog.image.storage
            updated_blog = form.save()
            if (
                old_image_name
                and old_image_name != updated_blog.image.name
                and not BlogPost.objects.filter(image=old_image_name)
                .exclude(pk=updated_blog.pk)
                .exists()
            ):
                image_storage.delete(old_image_name)
            messages.success(request, 'Story updated successfully.')
            return redirect('show_blog', id=updated_blog.blog_id)
    else:
        form = BlogPostEditForm(instance=blog)

    return render(request, 'edit_blog.html', {'form': form, 'blog': blog})


@cache_control(no_cache=True,must_revalidate=True,no_store=True)
@login_required(login_url='login_view')
@require_POST
def delete_blog_view(request, id):
    blog = get_object_or_404(BlogPost, blog_id=id, user=request.user)
    image_name = blog.image.name
    image_storage = blog.image.storage
    blog.delete()
    if image_name and not BlogPost.objects.filter(image=image_name).exists():
        image_storage.delete(image_name)
    messages.success(request, 'Story deleted successfully.')
    return redirect('profile', id=request.user.id)


@cache_control(no_cache=True,must_revalidate=True,no_store=True)
@login_required(login_url='login_view')
def change_photo_view(request):
    if request.method != 'POST':
        return redirect('profile', id=request.user.id)

    photo = request.FILES.get('photo_user')
    if not photo:
        messages.error(request, 'Choose a photo to upload.')
        return redirect('profile', id=request.user.id)

    try:
        photo = ImageField().clean(photo)
    except ValidationError:
        messages.error(request, 'Upload a valid image file.')
        return redirect('profile', id=request.user.id)

    user_profile = get_object_or_404(Profile, user=request.user)
    old_photo_name = user_profile.profile_pic.name
    user_profile.profile_pic = photo
    user_profile.save(update_fields=['profile_pic'])

    if (
        old_photo_name
        and old_photo_name != 'user.png'
        and old_photo_name != user_profile.profile_pic.name
    ):
        user_profile.profile_pic.storage.delete(old_photo_name)

    messages.success(request, 'Profile photo updated.')
    return redirect('profile', id=request.user.id)