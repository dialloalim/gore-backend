from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.utils import timezone


class EtudiantManager(BaseUserManager):

    def create_user(self, telephone, password, **extra_fields):
        if not telephone:
            raise ValueError("Vous devez fournir le numero de telephone de l'utilisateur")

        user = self.model(telephone=telephone, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, telephone, password, **extra_fields):
        user = self.create_user(telephone, password, **extra_fields)
        user.is_staff = True
        user.is_superuser = True
        user.save()
        return user


class Etudiant(AbstractBaseUser, PermissionsMixin):
    nom = models.CharField(max_length=255)
    telephone = models.CharField(unique=True, max_length=30)
    citation = models.CharField(max_length=255, default="")
    biographie = models.TextField(default='')
    fonction = models.CharField(max_length=255, default="")
    photo = models.ImageField(upload_to='etudiants', null=True, default=None)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)
    USERNAME_FIELD = 'telephone'
    REQUIRED_FIELDS = ['nom']
    objects = EtudiantManager()

    def __str__(self):
        return f"{self.nom} {self.telephone}"

    @property
    def has_photo(self):
        return True if self.photo else False
