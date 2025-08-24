from django.contrib.auth.models import User
from django.contrib.auth.models import AbstractUser
from django.db import models


class CulturalSite(models.Model):
    osm_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    wheelchair_access = models.CharField(max_length=100, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    street = models.CharField(max_length=255, blank=True, null=True)
    housenumber = models.CharField(max_length=50, blank=True, null=True)
    postcode = models.CharField(max_length=20, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    suburb = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.name or self.osm_id
    
class CustomUser(AbstractUser):
    is_deleted = models.BooleanField(default=False)

    def delete(self, *args, **kwargs):
        self.is_deleted = True
        self.save() 

class UserProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)  
    current_location_lat = models.FloatField(blank=True, null=True)
    current_location_lon = models.FloatField(blank=True, null=True)    

    def __str__(self):
        return self.user.username
    
    

class Favorite(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    cultural_site = models.ForeignKey(CulturalSite, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'cultural_site')


class Review(models.Model):
    site = models.ForeignKey('CulturalSite', on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(default=0)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('site', 'user')
        ordering = ['-created_at']      


class VisitedSite(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    cultural_site = models.ForeignKey(CulturalSite, on_delete=models.CASCADE)
    visited_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'cultural_site')

    def __str__(self):
        return f"{self.user.username} visited {self.cultural_site.name}"
