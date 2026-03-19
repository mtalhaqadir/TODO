import math
import graphene
from graphene_django.types import DjangoObjectType
from .models import Task

# ============================================
# STEP 1: TASK TYPE (Like Serializer)
# ============================================
class TaskType(DjangoObjectType):
    class Meta:
        model = Task
        fields = "__all__"

# ============================================
# STEP 2: PAGINATION TYPE
# ============================================
class TaskPaginationType(graphene.ObjectType):
    tasks = graphene.List(TaskType)
    total_pages = graphene.Int()
    current_page = graphene.Int()

# ============================================
# STEP 3: QUERIES (READ OPERATIONS)
# ============================================
class Query(graphene.ObjectType):
    # Get all tasks with pagination
    all_tasks = graphene.Field(
        TaskPaginationType,
        page=graphene.Int(default_value=1),
        page_size=graphene.Int(default_value=5),
        status=graphene.String(),
        search=graphene.String()
    )
    
    # Get single task by ID
    task_by_id = graphene.Field(TaskType, id=graphene.ID(required=True))
    
    # Search tasks by title
    search_tasks = graphene.List(TaskType, title=graphene.String(required=True))

    # Resolvers
    def resolve_all_tasks(self, info, page=1, page_size=5, status=None, search=None):
        qs = Task.objects.all()
        
        if status:
            qs = qs.filter(status=status)
        if search:
            qs = qs.filter(title__icontains=search)
        
        total = qs.count()
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        
        start = (page - 1) * page_size
        end = start + page_size
        
        return TaskPaginationType(
            tasks=qs[start:end],
            total_pages=total_pages,
            current_page=page
        )
    
    def resolve_task_by_id(self, info, id):
        try:
            return Task.objects.get(id=id)
        except Task.DoesNotExist:
            return None
    
    def resolve_search_tasks(self, info, title):
        return Task.objects.filter(title__icontains=title)

# ============================================
# STEP 4: MUTATIONS (CREATE, UPDATE, DELETE)
# ============================================

# CREATE TASK
class CreateTask(graphene.Mutation):
    class Arguments:
        title = graphene.String(required=True)
        description = graphene.String()
        status = graphene.String(required=True)
    
    task = graphene.Field(TaskType)
    
    def mutate(self, info, title, status, description=None):
        task = Task.objects.create(
            title=title,
            description=description,
            status=status
        )
        return CreateTask(task=task)

# UPDATE TASK
class UpdateTask(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        title = graphene.String()
        description = graphene.String()
        status = graphene.String()
    
    task = graphene.Field(TaskType)
    
    def mutate(self, info, id, title=None, description=None, status=None):
        try:
            task = Task.objects.get(id=id)
            
            if title:
                task.title = title
            if description:
                task.description = description
            if status:
                task.status = status
                
            task.save()
            return UpdateTask(task=task)
        except Task.DoesNotExist:
            return None

# DELETE TASK
class DeleteTask(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
    
    success = graphene.Boolean()
    
    def mutate(self, info, id):
        try:
            task = Task.objects.get(id=id)
            task.delete()
            return DeleteTask(success=True)
        except Task.DoesNotExist:
            return DeleteTask(success=False)

# ============================================
# STEP 5: ROOT MUTATION
# ============================================
class Mutation(graphene.ObjectType):
    create_task = CreateTask.Field()
    update_task = UpdateTask.Field()
    delete_task = DeleteTask.Field()