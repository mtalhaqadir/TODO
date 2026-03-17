# Create your views here.
from django.shortcuts import render


from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, filters
from .models import Task
from .serializers import TaskSerializer
from rest_framework.pagination import PageNumberPagination
from drf_yasg import openapi
from django.shortcuts import render





# Create Task 

@swagger_auto_schema(method='post',
    request_body=TaskSerializer,
    operation_summary="create new Task.",
    tags=["Tasks"]
    )
@api_view(['POST'])
def create_task(request):
    try:
        serializer = TaskSerializer(data = request.data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data,status=status.HTTP_201_CREATED)
        return Response(serializer.error,status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response(
            {"error":str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# List task 
# List task 
@swagger_auto_schema(method='get',
    operation_summary="Get All Tasks.",
    tags=["Tasks"],
    manual_parameters=[
        openapi.Parameter('page', openapi.IN_QUERY, description='Page Number', type=openapi.TYPE_INTEGER),
        openapi.Parameter('status', openapi.IN_QUERY, description='filter by status', type=openapi.TYPE_STRING),
        openapi.Parameter('search', openapi.IN_QUERY, description='search Title or Description', type=openapi.TYPE_STRING),
        openapi.Parameter('ordering', openapi.IN_QUERY, description="Sort field (Title, Created_at, Status)", type=openapi.TYPE_STRING),
        openapi.Parameter("direction", openapi.IN_QUERY, description="Sort Direction (asc or desc)", type=openapi.TYPE_STRING, enum=["asc", "desc"]),
        openapi.Parameter('id', openapi.IN_QUERY, description='Get Single Task by ID', type=openapi.TYPE_INTEGER),
        openapi.Parameter('get_all', openapi.IN_QUERY, description='Get all tasks without pagination.', type=openapi.TYPE_BOOLEAN),
    ]
)
@api_view(["GET"])
def list_tasks(request):
    try:
        # Start with all tasks
        tasks = Task.objects.all()
        
        # Check for single task by ID
        task_id = request.query_params.get("id", None)
        if task_id:
            try:
                task = Task.objects.get(id=task_id)
                serializer = TaskSerializer(task)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except Task.DoesNotExist:
                return Response(
                    {"error": f"Task with id {task_id} not found"},
                    status=status.HTTP_404_NOT_FOUND
                )

        # Filter by status
        status_filter = request.query_params.get("status", None)
        if status_filter:
            tasks = tasks.filter(status=status_filter)

        # Search in title/description
        search = request.query_params.get("search", None)
        if search:
            # FIXED: icontains (was icontain)
            tasks = tasks.filter(
                title__icontains=search
            ) | tasks.filter(description__icontains=search)

        # Sorting and ordering
        ordering = request.query_params.get("ordering", "created_at")
        direction = request.query_params.get("direction", "asc")

        if direction == "desc" and not ordering.startswith("-"):
            ordering = f'-{ordering}'

        tasks = tasks.order_by(ordering)
        
        # FIXED: Check for get_all parameter correctly
        get_all = request.query_params.get("get_all", "").lower() == "true"
        if get_all:
            serializer = TaskSerializer(tasks, many=True)
            return Response({
                "count": tasks.count(),
                "results": serializer.data
            }, status=status.HTTP_200_OK)

        # Pagination (default behavior)
        paginator = PageNumberPagination()
        paginator.page_size_query_param = "page_size"
        paginated_tasks = paginator.paginate_queryset(tasks, request)
        serializer = TaskSerializer(paginated_tasks, many=True)

        return paginator.get_paginated_response(serializer.data)
        
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

# update Task 

@swagger_auto_schema(method='put',
    request_body=TaskSerializer,
    operation_summary="Update Tasks by ID",
    tags=["Tasks"]
    )
@api_view(["PUT"])
def update_task(request,task_id):
    try:
        task = Task.objects.get(id =task_id)
        serializer = TaskSerializer(task,data = request.data)
        
        if serializer.is_valid():
            
            serializer.save()
            
            return Response(serializer.data,status=status.HTTP_200_OK)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    except Task.DoesNotExist:
        return Response(
            {"error": "Task not Found "},
            status=status.HTTP_404_NOT_FOUND
        )
        
    except Exception as e:
        return Response(
            {"error":str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        

#   Delete Task

@swagger_auto_schema(method='delete',
    operation_summary="Delete Tasks.",
    tags=["Tasks"]
    )
@api_view(["DELETE"])
def delete_task(request,task_id):
    try:
        task = Task.objects.get(id = task_id)
        task.delete()
        
        return Response(
            {"message": "Task Deleted Successfully."},
            status=status.HTTP_204_NO_CONTENT
        )
    except Task.DoesNotExist:
        return Response(
            {"message":"Task not Found"},
            status=status.HTTP_404_NOT_FOUND
            
            )
    except Exception as e:
        return Response(
            {"error":str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
