from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.generics import CreateAPIView, ListAPIView, DestroyAPIView, UpdateAPIView, RetrieveAPIView

from album.models import Album
from album.serializers import AlbumSerializer
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from album.models import EtudiantAlbum
from etudiant.models import Etudiant
from utils.constants import key_success, key_message
from album.serializers import (MesAlbumsSerializer, ChangePermissionEtudiantSerializer, MembreAlbumSerializer,
                               InvitationSerializer, SupprimerEtudiantSerializer, ChangerImageEtudiantAlbumSerializer,
                               ChangerImageAlbumSerializer)


class CreateAlbumAPIView(CreateAPIView):
    queryset = Album.objects.all()
    serializer_class = AlbumSerializer

class ListAlbumAPIView(ListAPIView):
    queryset = Album.objects.all()
    serializer_class = AlbumSerializer

class DetailsAlbumAPIView(RetrieveAPIView):
    queryset = Album.objects.all()
    serializer_class = AlbumSerializer

class ChangerImageAlbumAPIView(UpdateAPIView):
    queryset = Album.objects.all()
    serializer_class = ChangerImageAlbumSerializer

class MembresAlbumAPIView(APIView):
    queryset = EtudiantAlbum.objects.all()
    serializer_class = MembreAlbumSerializer

    def get(self, request, pk):
        album = get_object_or_404(Album, pk=pk)
        if not album.is_membre(request.user):
            raise PermissionDenied({"detail": "Vous n'avez pas accès à cet album"})

        membres = album.etudiantalbum_set.filter(has_accepte=True).order_by('etudiant__nom')
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(membres, request)
        serializer = MembreAlbumSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)


class InviterEtudiantAPIView(APIView):
    serializer_class = InvitationSerializer

    def post(self, request, pk):
        album = get_object_or_404(Album, pk=pk)

        if not album.etudiantalbum_set.filter(etudiant=request.user, is_admin=True).exists():
            raise PermissionDenied({"detail": "Vous n'avez pas la permission d'ajouter un étudiant à cet album"})

        data = request.data
        serializer = InvitationSerializer(data=data)
        if serializer.is_valid(raise_exception=True):
            etudiants_ids = request.data.get('etudiants')

            etudiants_membres = album.etudiantalbum_set.values_list("etudiant", flat=True)
            etudiants_ids = set(etudiants_ids)
            etudiants_membres = set(etudiants_membres)
            nouveaux = etudiants_ids.difference(etudiants_membres)
            if len(nouveaux) < 1:
                raise ValidationError({"detail": "Ces étudiants sont déjà ajoutés à cet album"})

            etudiants = Etudiant.objects.filter(id__in=nouveaux)
            for etudiant in etudiants:
                EtudiantAlbum.objects.create(
                    album=album,
                    etudiant=etudiant,
                    image=etudiant.photo
                )

            return Response({key_success: True, key_message: f"Vous avez ajouté {len(nouveaux)} étudiant(s) à l'album"})


class SupprimerEtudiantAPIView(APIView):
    serializer_class = SupprimerEtudiantSerializer

    def post(self, request, pk):
        album = get_object_or_404(Album, pk=pk)

        if not album.etudiantalbum_set.filter(etudiant=request.user, is_admin=True).exists():
            raise PermissionDenied({"detail": "Vous n'avez pas la permission d'ajouter un étudiant à cet album"})

        data = request.data
        serializer = SupprimerEtudiantSerializer(data=data, context={'album': album})
        if serializer.is_valid(raise_exception=True):
            etudiant = get_object_or_404(Etudiant, pk=data.get('etudiant'))
            nom = etudiant.nom
            album.etudiantalbum_set.filter(etudiant=etudiant).delete()

            return Response({key_success: True, key_message: f"Vous avez supprimé {nom} de l'album"})

class RefuserInvitationAPIView(DestroyAPIView):
    queryset = EtudiantAlbum.objects.all()
    serializer_class = MesAlbumsSerializer

    def perform_destroy(self, instance):
        etudiant = self.request.user
        if instance.etudiant.id == etudiant.id:
            super().perform_destroy(instance)
        else:
            raise PermissionDenied({"detail": "Vous n'avez la permission d'effectuer cette action"})


class AccepterInvitationAPIView(APIView):
    def post(self, request, pk):
        etudiant = request.user
        etudiant_album = etudiant.etudiantalbum_set.filter(album__id=pk).first()

        if not etudiant_album or etudiant_album.etudiant.id != etudiant.id:
            raise PermissionDenied({"detail": "Vous n'avez la permission d'effectuer cette action"})

        data = request.data
        if data.get('accepter') == "oui":
            etudiant_album.has_accepte = True
            etudiant_album.save()
        else:
            etudiant_album.delete()
        return Response({key_success: True, key_message: "Vous êtes maintenant membre de cette promotion"})


class ChangerPermissionEtudiantAPIView(APIView):
    serializer_class = ChangePermissionEtudiantSerializer
    def post(self, request, pk):
        user = request.user
        album = get_object_or_404(Album, pk=pk)
        if not album.is_admin(user):
            raise PermissionDenied({"detail": "Vous n'avez la permission d'effectuer cette action"})

        data = request.data
        serializer = ChangePermissionEtudiantSerializer(data=data, context={'album': album})

        if serializer.is_valid(raise_exception=True):
            etudiant = get_object_or_404(Etudiant, pk=data.get('etudiant'))
            album.etudiantalbum_set.filter(etudiant=etudiant).update(is_admin=data.get('is_admin'))
            return Response({key_success: True, key_message: "La permission de l'étudiant a été modifié"})


class ChangerImageEtudiantAlbumAPIView(UpdateAPIView):
    queryset = EtudiantAlbum.objects.all()
    serializer_class = ChangerImageEtudiantAlbumSerializer
