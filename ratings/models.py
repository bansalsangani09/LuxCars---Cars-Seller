from django.db import models
from django.conf import settings
from cars.models import Car

class Rating(models.Model):
    """
    Model to store car ratings and reviews
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='car_ratings', on_delete=models.CASCADE)
    car = models.ForeignKey(Car, related_name='ratings', on_delete=models.CASCADE, null=True)
    rating = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    review = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'car')  # One rating per car per user
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} rated {self.car.brand} {self.car.model}: {self.rating}★"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.car:  # Only update if car is set
            # Update car's average rating
            car_ratings = Rating.objects.filter(car=self.car)
            self.car.average_rating = car_ratings.aggregate(models.Avg('rating'))['rating__avg'] or 0.0
            self.car.total_ratings = car_ratings.count()
            self.car.save()
