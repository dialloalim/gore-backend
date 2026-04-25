from django.db import models
from django.utils import timezone
from django.utils.formats import date_format

from etudiant.models import Etudiant


class Album(models.Model):
    promotion = models.CharField(max_length=5)
    department = models.CharField(max_length=255)
    universite = models.CharField(max_length=255)
    image = models.ImageField(upload_to='albums', null=True, default=None)
    created_by = models.ForeignKey(Etudiant, null=True, default=None, on_delete=models.CASCADE)
    created_at = models.DateField(default=timezone.now)

    def __str__(self):
        return f"{self.promotion} {self.department} - {self.universite}"

    @property
    def has_image(self):
        return True if self.image else False

    def is_admin(self, etudiant):
        return self.etudiantalbum_set.filter(etudiant=etudiant, is_admin=True).exists()

    def is_membre(self, etudiant):
        return self.etudiantalbum_set.filter(etudiant=etudiant).exists()

    @property
    def nombre_etudiant(self):
        return self.etudiantalbum_set.filter(has_accepte=True).count()


class EtudiantAlbum(models.Model):
    album = models.ForeignKey(Album, on_delete=models.CASCADE)
    etudiant = models.ForeignKey(Etudiant, on_delete=models.CASCADE)
    is_admin = models.BooleanField(default=False)
    date_adhesion = models.DateField(auto_now_add=True)
    has_accepte = models.BooleanField(default=False)
    has_paid = models.BooleanField(default=False)
    image = models.ImageField(upload_to='etudiant_album', null=True, default=None, blank=True)

    def __str__(self):
        return f"{self.etudiant} {self.album}"

    @property
    def adhesion(self):
        return date_format(self.date_adhesion, 'd  Y')





