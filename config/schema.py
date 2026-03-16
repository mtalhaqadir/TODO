import graphene
from tasks.schema import Query as TaskQuery
from tasks.schema import Mutation as TaskMutation

class Query (TaskQuery,graphene.ObjectType):
    pass

class Mutation(TaskMutation,graphene.ObjectType):
    pass

schema = graphene.Schema(query=Query,mutation=Mutation)