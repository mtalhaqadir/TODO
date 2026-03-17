from django.urls import path
from .views import index

from .views import create_task,list_tasks,update_task,delete_task

app = "Task"

urlpatterns = [
    path("create/",create_task,name ="create_task"),
    path("list/",list_tasks,name ="list_task"),
    path("update/<int:task_id>",update_task,name ="update_task"),
    path("delete/<int:task_id>",delete_task,name ="delete_task"),




]
