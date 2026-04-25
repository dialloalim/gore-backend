from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework.generics import CreateAPIView, ListAPIView, DestroyAPIView

from actualite.serializers import CreateActualiteSerializer, ListActualiteSerializer, CreateCommentaireSerializer, CommentaireSerializer
from actualite.models import Actualite, Commentaire
from rest_framework.response import Response
from rest_framework.views import APIView

from utils.constants import key_success, key_message


class AddActualiteAPIView(CreateAPIView):
    queryset = Actualite.objects.all()
    serializer_class = CreateActualiteSerializer


class ListActualiteAPIView(ListAPIView):
    queryset = Actualite.objects.all()
    serializer_class = ListActualiteSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        albums = [etudiant_album.album for etudiant_album in user.etudiantalbum_set.all()]

        return queryset.filter(albums__in=albums).order_by('-date_post').distinct()


class SupprimerActualiteAPIView(APIView):
    def post(self, request, pk):
        actualite = get_object_or_404(Actualite, pk=pk)
        user = request.user

        if actualite.etudiant == user:
            actualite.delete()
            return Response({key_success: True, key_message: "Le post a été supprimé avec succès"})

        albums = [album for album in actualite.albums.all() if album.is_admin(user)]
        for album in albums:
            actualite.albums.remove(album)

        if len(albums):
            if actualite.albums.all().count() < 1:
                actualite.delete()
            return Response({key_success: True, key_message: "Le post a été supprimé avec succès"})
        else:
            raise PermissionDenied({"detail": "Vous n'avez pas la permission d'effectuer cette action"})


class AddCommentaireAPIView(CreateAPIView):
    queryset = Commentaire.objects.all()
    serializer_class = CreateCommentaireSerializer


class ListCommentaireAPIView(ListAPIView):
    queryset = Commentaire.objects.all()
    serializer_class = CommentaireSerializer

    def get_queryset(self):
        pk = self.kwargs.get('pk')
        actualite = get_object_or_404(Actualite, pk=pk)
        user = self.request.user
        is_membre = [album.is_membre(user) for album in actualite.albums.all()]

        if not any(is_membre):
            raise ValidationError({"detail": "Vous n'avez accès aux commentaires de ce poste"})

        queryset = super().get_queryset()
        return queryset.filter(actualite=pk).order_by('-date_post')


class SupprimerCommentaireAPIView(DestroyAPIView):
    queryset = Commentaire.objects.all()
    serializer_class = CommentaireSerializer

    def perform_destroy(self, instance):
        user = self.request.user
        if instance.etudiant.id == user.id:
            super().perform_destroy(instance)
        else:
            raise PermissionDenied({"detail": "Vous n'avez la permission d'effectuer cette action"})
