from django.urls import path

from actualite.views import (AddActualiteAPIView, ListActualiteAPIView, AddCommentaireAPIView, ListCommentaireAPIView,
                             SupprimerCommentaireAPIView, SupprimerActualiteAPIView)

urlpatterns = [
    path("", ListActualiteAPIView.as_view()),
    path("add/", AddActualiteAPIView.as_view()),
    path("<int:pk>/supprimer/", SupprimerActualiteAPIView.as_view()),
    path("<int:pk>/commentaires/", ListCommentaireAPIView.as_view()),
    path("commentaires/add/", AddCommentaireAPIView.as_view()),
    path("commentaires/<int:pk>/supprimer/", SupprimerCommentaireAPIView.as_view()),
]