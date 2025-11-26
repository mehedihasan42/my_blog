from django.conf import settings
from django.conf.urls.static import static
from django.urls import path,include
from .views import post_list,create_post,sign_up,post_details,edit_post

urlpatterns = [
   path('',post_list,name='post_list'),
   path('create/',create_post,name='create_post'),
   path('details/<str:id>/',post_details,name='post_details'),
   path('edit/<str:id>/',edit_post,name='edit_post'),
   path('signup/',sign_up,name='sign_up'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)