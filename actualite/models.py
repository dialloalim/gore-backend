from django.db import models
from django.utils import timezone
from django.utils.formats import date_format

from etudiant.models import Etudiant

from album.models import Album


class Actualite(models.Model):
    etudiant = models.ForeignKey(Etudiant, default=None, on_delete=models.CASCADE)
    contenu = models.TextField(default='')
    image = models.ImageField(upload_to="actualites", null=True, default=None)
    albums = models.ManyToManyField(Album)
    date_post = models.DateTimeField(default=timezone.now)

    @property
    def date(self):
        return date_format(self.date_post, 'd M Y H:i')

    @property
    def nombre_commentaire(self):
        return self.commentaire_set.all().count()


class Commentaire(models.Model):
    etudiant = models.ForeignKey(Etudiant, default=None, on_delete=models.CASCADE)
    actualite = models.ForeignKey(Actualite, on_delete=models.CASCADE)
    contenu = models.TextField(default='')
    date_post = models.DateTimeField(default=timezone.now)

    @property
    def date(self):
        return date_format(self.date_post, 'd M Y H:i')

