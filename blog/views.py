from django.shortcuts import render
from .models import Post,Category,Tag
from django.db.models import Q
from django.core.paginator import Paginator
from .forms import PostForm,CommentForm
from django.shortcuts import redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.shortcuts import get_object_or_404

# Create your views here.

def post_list(request):
    categoryQ = request.GET.get('categoryQ','')
    tagQ = request.GET.get('tagQ','')
    searchQ = request.GET.get('search','')

    posts = Post.objects.all()

    if categoryQ:
        posts = posts.filter(category__name = categoryQ)

    if tagQ:
        posts = posts.filter(tag__name = tagQ)    

    if searchQ:
        posts = posts.filter(
            Q(title__icontains = searchQ ) |
            Q(content__icontains = searchQ) |
            Q(category__name__icontains = searchQ) |
            Q(tag__name__icontains = searchQ)
        ).distinct()

    paginator = Paginator(posts,2)
    page_number = request.GET.get('page')    
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj':page_obj,
        'categories':Category.objects.all(),
        'tags':Tag.objects.all(),
        'category_query':categoryQ,
        'tag_query':tagQ,
        'search_query':searchQ
    }

    return render(request,'post_list.html',context)


def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
           post = form.save(commit=False)
           post.user = request.user
           post.save()
           return redirect('post_list')
    else:
        form = PostForm()

    return render(request,'create.html',{'form':form})   


def post_details(request,id):
    post = get_object_or_404(Post,id=id)

    if request.method == 'POST':
         form = CommentForm(request.POST)
         comment = form.save(commit=False)
         comment.user = request.user
         comment.post = post
         comment.save()
         return redirect('post_list') 
    else:
        form = CommentForm()

    comments = post.comment_set.all()
    is_liked = post.liked_user.filter(id=request.user.id).exists()
    like_count = post.liked_user.count()    

    context = {
        'post':post,
        'categories':Category.objects.all(),
        'tags':Tag.objects.all(),
        'comments':comments,
        'is_liked':is_liked,
        'like_count':like_count,
        'comment_form':form
    }
    
    post.view_count += 1
    post.save()

    return render(request,'details.html',context)


def edit_post(request,id):
    post = get_object_or_404(Post,id=id)

    if request.method == 'POST':
        form = PostForm(request.POST,request.FILES,instance=post) 
        if form.is_valid():
            form.save()
            return redirect('post_list')
    else:
        form = PostForm(instance=post)
    return render(request,'create.html',{'form':form})      


def delete_post(request,id):
    post = get_object_or_404(Post,id=id)

    post.delete()
    return redirect('post_list')

def like_post(request,id):
    post = get_object_or_404(Post,id=id)

    if post.liked_user.filter(id=request.user.id):
        post.liked_user.remove(request.user)
    else:
        post.liked_user.add(request.user)   
    return redirect('post_list')     


def sign_up(request):
    form = UserCreationForm(request.POST)

    if form.is_valid():
        user = form.save()
        login(request,user)
        return redirect('post_list')
    else:
        form = UserCreationForm()
    return render(request,'create.html',{'form':form})    


