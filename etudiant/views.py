from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
from rest_framework.generics import CreateAPIView, ListAPIView, UpdateAPIView, RetrieveAPIView

from etudiant.models import Etudiant
from rest_framework.permissions import AllowAny

from etudiant.serializers import EtudiantSerializer, EditEtudiantSerializer, ChangerPhotoEtudiantSerializer, ChangePasswordSerializer

from album.models import EtudiantAlbum, Album
from album.serializers import MesAlbumsSerializer
from rest_framework.response import Response
from rest_framework.views import APIView
from utils.constants import key_success, key_message


class GetConnectedUserAPIView(APIView):
    def get(self, request):
        user = request.user
        user = EtudiantSerializer(user).data
        return Response(user)


class CreateAccountAPIView(CreateAPIView):
    queryset = Etudiant.objects.all()
    serializer_class = EtudiantSerializer
    permission_classes = [AllowAny]
    authentication_classes = []


class GetAccountAPIView(RetrieveAPIView):
    queryset = Etudiant.objects.all()
    serializer_class = EtudiantSerializer


class ListAccountAPIView(ListAPIView):
    queryset = Etudiant.objects.all()
    serializer_class = EtudiantSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        q = self.request.GET.get('q')
        album_id = self.request.GET.get('album_id')

        if q:
            queryset = queryset.filter(telephone__icontains=q)
        if album_id:
            album = get_object_or_404(Album, pk=album_id)
            etudiants_membres = album.etudiantalbum_set.values_list("etudiant", flat=True)
            queryset = queryset.exclude(id__in=etudiants_membres)
        return queryset.order_by('nom')


class EditAccountAPIView(UpdateAPIView):
    queryset = Etudiant.objects.all()
    serializer_class = EditEtudiantSerializer


class ChangerPhotoEtudiantAPIView(UpdateAPIView):
    queryset = Etudiant.objects.all()
    serializer_class = ChangerPhotoEtudiantSerializer


class ChangePasswordAPIView(APIView):
    serializer_class = ChangePasswordSerializer
    def post(self, request):
        user = request.user
        data = request.data
        serializer = ChangePasswordSerializer(data=data)
        if serializer.is_valid(raise_exception=True):
            if not user.check_password(data.get('ancien', '')):
                raise ValidationError({"detail": "Le mot de passe n'est pas correct"})

            user.set_password(data.get('nouveau', ''))
            user.save()
            return Response({key_success: True, key_message: "Votre mot de passe a été modifié avec succès"})


class MesAlbumsAPIView(ListAPIView):
    queryset = EtudiantAlbum.objects.all()
    serializer_class = MesAlbumsSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        queryset = queryset.filter(etudiant=self.request.user)
        if self.request.GET.get('invitation'):
            queryset = queryset.filter(has_accepte=False)
        return queryset.order_by('-date_adhesion')