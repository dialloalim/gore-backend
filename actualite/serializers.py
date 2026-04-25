from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework.serializers import ModelSerializer

from actualite.models import Actualite
from album.models import Album
from actualite.models import Commentaire
from etudiant.models import Etudiant


class AlbumSerializer(ModelSerializer):
    class Meta:
        model = Album
        fields = ['promotion', 'department', 'universite']

class EtudiantSerializer(ModelSerializer):
    class Meta:
        model = Etudiant
        fields = ['nom', 'telephone', 'photo', 'id']


class ListActualiteSerializer(ModelSerializer):
    albums = serializers.ListSerializer(child=AlbumSerializer())
    etudiant = EtudiantSerializer()

    class Meta:
        model = Actualite
        fields = ['id', 'date', 'contenu', 'image', 'albums', 'nombre_commentaire', 'etudiant']


class CreateActualiteSerializer(ModelSerializer):
    albums = serializers.PrimaryKeyRelatedField(
        queryset=Album.objects.all(),
        many=True
    )

    class Meta:
        model = Actualite
        fields = ['contenu', 'image', 'albums']

    def validate_albums(self, value):
        user = self.context.get('request').user
        if len(value) < 1:
            raise ValidationError("Vous devez selectionner au moins un album")

        is_membre = [album.is_membre(user) for album in value]
        if not any(is_membre):
            raise ValidationError("Vous ne pouvez pas poster sur ces albums")

        return [album.id for album in value]

    def create(self, validated_data):
        validated_data['etudiant'] = self.context.get('request').user
        actualite = super().create(validated_data)
        return actualite

class CreateCommentaireSerializer(ModelSerializer):
    actualite = serializers.PrimaryKeyRelatedField(
        queryset=Actualite.objects.all()
    )
    etudiant = EtudiantSerializer(read_only=True)
    
    class Meta:
        model = Commentaire
        fields = ['id', 'contenu', 'actualite', 'date', 'etudiant']

    def validate_contenu(self, value):
        if len(value) < 1:
            raise ValidationError("Le commentaire ne peut pas être vide")

        return value

    def validate_actualite(self, value):
        user = self.context.get('request').user
        is_membre = [album.is_membre(user) for album in value.albums.all()]
        if not any(is_membre):
            raise ValidationError("Vous ne pouvez pas poster un commentaire sur ce post")

        return value

    def create(self, validated_data):
        validated_data['etudiant'] = self.context.get('request').user
        return super().create(validated_data)


class CommentaireSerializer(ModelSerializer):
    etudiant = EtudiantSerializer()

    class Meta:
        model = Commentaire
        fields = ['id', 'contenu', 'date', 'etudiant']