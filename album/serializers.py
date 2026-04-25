import re

from rest_framework import serializers
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework.serializers import ModelSerializer

from .models import Album, EtudiantAlbum

from etudiant.models import Etudiant
from etudiant.serializers import EtudiantSerializer


class EtudiantAlbumSerializer(ModelSerializer):
    class Meta:
        model = Etudiant
        fields = ['nom', 'telephone', 'photo', 'id']

class AlbumSerializer(ModelSerializer):
    created_by = EtudiantAlbumSerializer(read_only=True)
    class Meta:
        model = Album
        fields = ['id', 'promotion', 'department', 'universite', 'image', "created_by", 'nombre_etudiant']

    def validate_department(self, value):
        if len(value) < 1:
            raise ValidationError("Le nom du département est obligatoire")
        return value

    def validate_universite(self, value):
        if len(value) < 1:
            raise ValidationError("Le nom de l'université est obligatoire")
        return value

    def validate_promotion(self, value):
        if not re.fullmatch(r'^[0-9]{4}$', value):
            raise ValidationError("La promotion est invalide")
        return value

    def create(self, validated_data):
        album = super().create(validated_data)
        request = self.context.get('request')
        album.created_by = request.user
        album.save()

        EtudiantAlbum.objects.create(
            album=album,
            etudiant=request.user,
            is_admin=True,
            has_accepte=True,
            image=request.user.photo
        )
        return album


class MesAlbumsSerializer(ModelSerializer):
    album = AlbumSerializer()
    etudiant = EtudiantAlbumSerializer()

    class Meta:
        model = EtudiantAlbum
        fields = ['id', 'is_admin', 'has_accepte', 'etudiant', 'album']


class ChangerImageAlbumSerializer(ModelSerializer):
    class Meta:
        model = Album
        fields = ['image']

    def update(self, instance, validated_data):
        user = self.context.get('request').user
        if not instance.is_admin(user):
            raise PermissionDenied({"detail": "Vous n'avez pas la permission d'effectuer cette action"})

        return super().update(instance, validated_data)

class ChangePermissionEtudiantSerializer(serializers.Serializer):
    etudiant = serializers.PrimaryKeyRelatedField(
        queryset=Etudiant.objects.all()
    )
    is_admin = serializers.BooleanField()

    def validate_etudiant(self, value):
        album = self.context.get('album')
        if not album.is_membre(value):
            raise ValidationError("Cet étudiant n'est pas membre de cet album")

        return value


class MembreAlbumSerializer(ModelSerializer):
    etudiant = EtudiantSerializer(read_only=True)
    class Meta:
        model = EtudiantAlbum
        fields = ['id', 'is_admin', 'etudiant', 'adhesion', 'image']

class InvitationSerializer(serializers.Serializer):
    etudiants = serializers.PrimaryKeyRelatedField(
        queryset=Etudiant.objects.all(),
        many=True
    )

    def validate_etudiants(self, value):
        if len(value) < 1:
            raise ValidationError("Vous devez sélectionner au moins un étudiant")

        return value

class SupprimerEtudiantSerializer(serializers.Serializer):
    etudiant = serializers.PrimaryKeyRelatedField(
        queryset=Etudiant.objects.all()
    )

    def validate_etudiant(self, value):
        album = self.context.get('album')
        if not album.is_membre(value):
            raise ValidationError("Cet étudiant n'est pas membre de cet album")

        return value


class ChangerImageEtudiantAlbumSerializer(ModelSerializer):
    class Meta:
        model = EtudiantAlbum
        fields = ['image']

    def update(self, instance, validated_data):
        user = self.context.get('request').user
        if user.id != instance.etudiant.id:
            raise PermissionDenied({"detail": "Vous n'avez pas la permission d'effectuer cette action"})

        return super().update(instance, validated_data)
