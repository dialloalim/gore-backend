import re

from rest_framework import serializers
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework.serializers import ModelSerializer

from .models import Etudiant


class EtudiantSerializer(ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model = Etudiant
        fields = ['nom', 'telephone', 'citation', 'biographie', 'fonction', 'photo', 'password', 'id']

    def validate_nom(self, value):
        if len(value) < 4:
            raise ValidationError("Le nom doit contenir 4 caractère au minimum")
        return value

    def validate_telephone(self, value):
        if not re.fullmatch(r'^6[1265][0-9]{7}$', value):
            raise ValidationError("Le numéro de téléphone est invalide")
        return value

    def validate_password(self, value):
        if not re.fullmatch(r'^[a-zA-Z0-9]{6,}$', value):
            raise ValidationError("Le mot de passe doit avoir 6 caractères au minimum")
        return value

    def create(self, validated_data):
        user = super().create(validated_data)
        user.set_password(validated_data.get('password'))
        user.save()
        return user

class EditEtudiantSerializer(ModelSerializer):
    class Meta:
        model = Etudiant
        fields = ['nom', 'citation', 'biographie', 'fonction']

    def validate_nom(self, value):
        if len(value) < 4:
            raise ValidationError("Le nom doit contenir 4 caractère au minimum")
        return value

    def update(self, instance, validated_data):
        user = self.context.get('request').user
        if user.id != instance.id:
            raise PermissionDenied({"detail": "Vous n'avez pas la permission d'effectuer cette action"})

        return super().update(instance, validated_data)


class ChangerPhotoEtudiantSerializer(ModelSerializer):
    class Meta:
        model = Etudiant
        fields = ['photo']

    def update(self, instance, validated_data):
        user = self.context.get('request').user
        if user.id != instance.id:
            raise PermissionDenied({"detail": "Vous n'avez pas la permission d'effectuer cette action"})

        return super().update(instance, validated_data)


class ChangePasswordSerializer(serializers.Serializer):
    nouveau = serializers.CharField(max_length=50, min_length=6)
    ancien = serializers.CharField(max_length=50)
