from django.urls import path

from .views import (CreateAlbumAPIView, ChangerImageAlbumAPIView, ListAlbumAPIView, InviterEtudiantAPIView,
                    RefuserInvitationAPIView, AccepterInvitationAPIView, ChangerPermissionEtudiantAPIView,
                    MembresAlbumAPIView, SupprimerEtudiantAPIView, ChangerImageEtudiantAlbumAPIView, DetailsAlbumAPIView)

urlpatterns = [
    path('', CreateAlbumAPIView.as_view()),
    path('list/', ListAlbumAPIView.as_view()),
    path('<int:pk>/', DetailsAlbumAPIView.as_view()),
    path('<int:pk>/changer-image-album/', ChangerImageAlbumAPIView.as_view()),
    path('<int:pk>/membres/', MembresAlbumAPIView.as_view()),
    path('<int:pk>/inviter/', InviterEtudiantAPIView.as_view()),
    path('<int:pk>/supprimer/', SupprimerEtudiantAPIView.as_view()),
    path('<int:pk>/refuser/', RefuserInvitationAPIView.as_view()),
    path('<int:pk>/accepter/', AccepterInvitationAPIView.as_view()),
    path('<int:pk>/changer-permission-etudiant/', ChangerPermissionEtudiantAPIView.as_view()),
    path('<int:pk>/changer-image-etudiant/', ChangerImageEtudiantAlbumAPIView.as_view()),
]