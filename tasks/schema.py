import math
import graphene
from graphene_django.types import DjangoObjectType
from .models import Task


# STEP 1 — Create GraphQL Type (like Serializer)

class TaskType(DjangoObjectType):
    class Meta:
        model = Task
        fields = "__all__"
        
# pagination in Graphql get APi 

class TaskPaginationType(graphene.ObjectType):
    tasks = graphene.List(TaskType)
    total_pages = graphene.Int()
    current_page = graphene.Int()    

# STEP 2 — List all task API

# ⭐ Queries
class Query(graphene.ObjectType):

    all_tasks = graphene.Field(
        TaskPaginationType,
        page=graphene.Int(),
        page_size=graphene.Int(),
        status = graphene.String()
    )

    search_titles = graphene.List(
        graphene.String,
        title=graphene.String(required=True)
    )


    def resolve_search_titles(root, info, title):
        qs = Task.objects.filter(title__icontains=title)
        return [task.title for task in qs]

    def resolve_all_tasks(root, info, page=1, page_size=5,status = None):
        qs = Task.objects.all()
        
        if status:
            qs = qs.filter(status=status)
        
        
        total = qs.count()

        if total == 0:
            return TaskPaginationType(
                tasks=[],
                total_pages=0,
                current_page=page
            )

        total_pages = math.ceil(total / page_size)

        start = (page - 1) * page_size
        end = start + page_size

        return TaskPaginationType(
            tasks=list(qs[start:end]),
            total_pages=total_pages,
            current_page=page
        )



#STEP 3 — Create Mutation (Create Task)

class CreateTask(graphene.Mutation):

    class Arguments:
        title = graphene.String(required=True)
        description = graphene.String()
        status = graphene.String(required=True)

    task = graphene.Field(TaskType)

    def mutate(self, info, title,  status,description=None):
        task = Task.objects.create(
            title=title,
            description=description,
            status=status
        )
        return CreateTask(task=task)



class UpdateTask(graphene.Mutation):

    class Arguments:
        id = graphene.ID(required=True)
        title = graphene.String()
        description = graphene.String()
        status = graphene.String()

    task = graphene.Field(TaskType)

    def mutate(self, info, id, title=None, description=None, status=None):
        try:
            task = Task.objects.get(pk=id)
        except Task.DoesNotExist:
            raise Exception("Task Not Found")

        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if status is not None:
            task.status = status

        task.save()

        return UpdateTask(task=task)
    
    
class DeleteTask(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()

    def mutate(self, info, id):  # ← inside the class, named 'mutate'
        try:
            task = Task.objects.get(pk=id)
            task.delete()
            return DeleteTask(success=True)
        except Task.DoesNotExist:
            return DeleteTask(success=False)
        
    
    # ⭐ Root Mutation
class Mutation(graphene.ObjectType):
    create_task = CreateTask.Field()
    update_task = UpdateTask.Field()
    delete_task = DeleteTask.Field()