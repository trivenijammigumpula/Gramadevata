from django.db import models
import uuid
from ..models import Goshala,Register
from django.utils import timezone
from ..enums import *





class AddGoshalaDetails(models.Model):
    _id = models.CharField(db_column='_id', primary_key=True, max_length=45 ,default=uuid.uuid1, unique=True ,editable=False) 
    image_location = models.JSONField(db_column='image_location', blank=True, null=True,default=list)
    desc = models.TextField(db_column='desc', blank=True, null=True)
    map_location = models.URLField(db_column='map_location', blank=True, null=True)
    goshala_id = models.ForeignKey(Goshala, db_column='goshala_id',  on_delete=models.CASCADE, null=True, blank=True)
    user_id = models.ForeignKey(Register, db_column='user_id', on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(db_column='created_at', auto_now_add=True)
    # start_time = models.TimeField(db_column='start_time', null=True, blank=True)
    # end_time = models.TimeField(db_column='end_time', null=True, blank=True)
    video = models.JSONField(db_column='video', null=True, blank=True, default=list) 
    
    status = models.CharField(db_column='status', max_length=50 ,choices=[(e.name, e.value) for e in EntityStatus], default=EntityStatus.INACTIVE.value)




    


    class Meta:
        managed = True
        db_table = 'add_goshala_details'

    