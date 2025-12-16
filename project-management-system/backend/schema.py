import graphene
from graphene_django import DjangoObjectType

from organizations.models import Organization
from projects.models import Project
from tasks.models import Task
from comments.models import TaskComment
from django.db.models import Count


# ======================
# TYPES
# ======================

class OrganizationType(DjangoObjectType):
    class Meta:
        model = Organization


class ProjectType(DjangoObjectType):
    total_tasks = graphene.Int()
    completed_tasks = graphene.Int()
    completion_rate = graphene.Float()

    class Meta:
        model = Project

    def resolve_total_tasks(self, info):
        return self.task_set.count()

    def resolve_completed_tasks(self, info):
        return self.task_set.filter(status="DONE").count()

    def resolve_completion_rate(self, info):
        total = self.task_set.count()
        if total == 0:
            return 0.0
        done = self.task_set.filter(status="DONE").count()
        return round((done / total) * 100, 2)



class TaskType(DjangoObjectType):
    class Meta:
        model = Task


class TaskCommentType(DjangoObjectType):
    class Meta:
        model = TaskComment


# ======================
# QUERIES
# ======================

class Query(graphene.ObjectType):
    organizations = graphene.List(OrganizationType)
    projects = graphene.List(
        ProjectType,
        organization_slug=graphene.String(required=True)
    )

    def resolve_organizations(self, info):
        return Organization.objects.all()

    def resolve_projects(self, info, organization_slug):
        return Project.objects.filter(
            organization__slug=organization_slug
        )


# ======================
# MUTATIONS
# ======================

class CreateOrganization(graphene.Mutation):
    organization = graphene.Field(OrganizationType)

    class Arguments:
        name = graphene.String(required=True)
        slug = graphene.String(required=True)
        contact_email = graphene.String(required=True)

    def mutate(self, info, name, slug, contact_email):
        org = Organization.objects.create(
            name=name,
            slug=slug,
            contact_email=contact_email
        )
        return CreateOrganization(organization=org)


class CreateProject(graphene.Mutation):
    project = graphene.Field(ProjectType)

    class Arguments:
        organization_slug = graphene.String(required=True)
        name = graphene.String(required=True)
        status = graphene.String(required=True)
        description = graphene.String()

    def mutate(self, info, organization_slug, name, status, description=None):
        org = Organization.objects.get(slug=organization_slug)
        project = Project.objects.create(
            organization=org,
            name=name,
            status=status,
            description=description or ""
        )
        return CreateProject(project=project)
class CreateTask(graphene.Mutation):
    task = graphene.Field(TaskType)

    class Arguments:
        project_id = graphene.ID(required=True)
        title = graphene.String(required=True)
        description = graphene.String()
        status = graphene.String(required=True)
        assignee_email = graphene.String()

    def mutate(self, info, project_id, title, status, description=None, assignee_email=None):
        project = Project.objects.get(id=project_id)

        task = Task.objects.create(
            project=project,
            title=title,
            description=description or "",
            status=status,
            assignee_email=assignee_email or ""
        )
        return CreateTask(task=task)
class UpdateTaskStatus(graphene.Mutation):
    task = graphene.Field(TaskType)

    class Arguments:
        task_id = graphene.ID(required=True)
        status = graphene.String(required=True)

    def mutate(self, info, task_id, status):
        task = Task.objects.get(id=task_id)
        task.status = status
        task.save()
        return UpdateTaskStatus(task=task)
class CreateTaskComment(graphene.Mutation):
    comment = graphene.Field(TaskCommentType)

    class Arguments:
        task_id = graphene.ID(required=True)
        content = graphene.String(required=True)
        author_email = graphene.String(required=True)

    def mutate(self, info, task_id, content, author_email):
        task = Task.objects.get(id=task_id)

        comment = TaskComment.objects.create(
            task=task,
            content=content,
            author_email=author_email
        )
        return CreateTaskComment(comment=comment)



class Mutation(graphene.ObjectType):
    create_organization = CreateOrganization.Field()
    create_project = CreateProject.Field()
    create_task = CreateTask.Field()
    update_task_status = UpdateTaskStatus.Field()
    create_task_comment = CreateTaskComment.Field()





schema = graphene.Schema(query=Query, mutation=Mutation)
