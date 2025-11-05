
import uuid
from django.db import models
from ..models import *
# from .goshala import Goshala
from django.contrib.contenttypes.fields import GenericRelation
from ..enums import EntityStatus
from .register import Register
# from .temple import Temple
from django.dispatch import receiver
from ..enums import GeographicLocation
from ..utils import *
from .block import Block

class Village(models.Model):
    _id = models.CharField(db_column='_id', primary_key=True, max_length=45 ,default=uuid.uuid1, unique=True ,editable=False)
    name = models.CharField(db_column='name', max_length=45) 
    desc = models.TextField(db_column='desc', blank=True, null=True, default=None)
    mapUrl = models.URLField(db_column='map_url', max_length=255, null=True, blank=True)  
    status = models.CharField(db_column='status', max_length=50 ,choices=[(e.value, e.name) for e in EntityStatus], default=EntityStatus.INACTIVE.value)
    pin_code = models.CharField(db_column='pin_code', max_length=15) 
    block = models.ForeignKey(Block, on_delete=models.CASCADE, related_name='villages')
    created_at = models.DateTimeField(auto_now_add=True)    
    image_location= models.JSONField(max_length=500, null=True, blank=True,default=list)
    user = models.ForeignKey(Register, on_delete=models.SET_NULL, related_name='villages',null=True)   
    type=models.CharField(db_column='type', max_length=30, choices=[('VILLAGE','VILLAGE'),('AREA','AREA')],default='VILLAGE',blank=True)    
    old_village_code = models.CharField(db_column='old_village_code', max_length=45, null=True)
    village_video = models.JSONField(db_column='village_video', blank=True, null=True,default=list)

    # ancient_name = models.CharField(db_column='ancient_name', max_length=45,blank=True, null=True)
    # other_name = models.CharField(db_column='other_name', max_length=45,blank=True, null=True)
    # geographic_location = models.CharField(db_column='geographic_location',max_length=50,choices=[(e.value, e.name) for e in GeographicLocation],blank=True,null=True) 
    # language = models.CharField(db_column='language', max_length=45,blank=True, null=True)
    # population = models.CharField(db_column='population', max_length=45,blank=True, null=True)
    # male_population = models.CharField(db_column='male_population', max_length=45,blank=True, null=True)
    # female_population = models.CharField(db_column='female_population', max_length=45,blank=True, null=True)
    # others_population = models.CharField(db_column='others_population', max_length=45,blank=True, null=True)




    class Meta:
        managed = True
        db_table = 'village'

