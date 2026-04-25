from django.urls import path

from .views import (CreateAccountAPIView, ListAccountAPIView, MesAlbumsAPIView, EditAccountAPIView,
                    ChangerPhotoEtudiantAPIView, ChangePasswordAPIView, GetAccountAPIView, GetConnectedUserAPIView)

urlpatterns = [
    path('', CreateAccountAPIView.as_view()),
    path('connected-user/', GetConnectedUserAPIView.as_view()),
    path('<int:pk>/', GetAccountAPIView.as_view()),
    path('<int:pk>/editer/', EditAccountAPIView.as_view()),
    path('change-password/', ChangePasswordAPIView.as_view()),
    path('<int:pk>/changer-photo/', ChangerPhotoEtudiantAPIView.as_view()),
    path('list/', ListAccountAPIView.as_view()),
    path('mes-album/', MesAlbumsAPIView.as_view()),
]