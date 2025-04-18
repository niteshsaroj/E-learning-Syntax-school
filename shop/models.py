from django.db import models
from django.contrib.auth.models import User

class ShopItem(models.Model):
    name = models.CharField(max_length=100)
    preview_image = models.ImageField(upload_to='shop_previews/')
    zip_file = models.FileField(upload_to='shop_zips/')
    price = models.PositiveIntegerField()  # coins required
    description = models.TextField(blank=True)


    def __str__(self):
        return self.name

class InventoryItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    item = models.ForeignKey(ShopItem, on_delete=models.CASCADE)
    acquired_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.item.name}"

    # Add method to get the zip file URL for download
    def get_zip_file_url(self):
        return self.item.zip_file.url